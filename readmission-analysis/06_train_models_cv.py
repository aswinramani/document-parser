"""Iteration 2 training: tuning by patient-grouped cross-validation.

Differences from 03_train_models.py (Iteration 0 and 1), chosen after the diagnosis in 05:
  * Optuna maximises the mean PR-AUC over 5 folds that never split a patient, using
    train + validation patients together (about 5x more positives than one validation set).
  * The ANN search space is smaller (1-2 layers, 16-64 units, stronger weight decay).
    Early stopping uses a separate inner slice of each training fold, so the held-out
    fold never chooses the number of epochs.
  * The decision threshold comes from pooled out-of-fold predictions.
  * The test set is only scored once, at the end, with the final models.

Writes the same files as 03 (model_metrics.csv, efficiency.csv, best_params.json,
feature_importance_*.csv, the test scores) plus cv_summary.csv.
"""

import importlib
import json
import time

import joblib
import numpy as np
import optuna
import polars as pl
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedGroupKFold

import common
import config

train = importlib.import_module("03_train_models")  # reuse the model definitions
optuna.logging.set_verbosity(optuna.logging.WARNING)
SEED = config.SEED
FOLDS = 5
INNER_SHARE = 0.15  # share of a training fold's patients used for ANN early stopping


def ann_params_small(trial) -> dict:
    return {
        "n_layers": trial.suggest_int("n_layers", 1, 2),
        "units": trial.suggest_categorical("units", [16, 32, 64]),
        "dropout": trial.suggest_float("dropout", 0.1, 0.5),
        "lr": trial.suggest_float("lr", 1e-4, 1e-2, log=True),
        "weight_decay": trial.suggest_float("weight_decay", 1e-4, 1e-1, log=True),
    }


def development_set(ds: common.Dataset):
    """Train + validation patients together; the test set is not touched here."""
    X = np.vstack([ds.X["train"], ds.X["val"]])
    y = np.concatenate([ds.y["train"], ds.y["val"]])
    groups = np.concatenate([ds.patients["train"], ds.patients["val"]])
    splitter = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
    return X, y, groups, list(splitter.split(X, y, groups))


def inner_split(groups: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Boolean mask of rows kept aside (by patient) for early stopping."""
    rng = np.random.default_rng(SEED)
    positive_patients = np.unique(groups[y == 1])
    other_patients = np.setdiff1d(np.unique(groups), positive_patients)
    chosen = np.concatenate(
        [
            rng.choice(p, size=max(1, int(len(p) * INNER_SHARE)), replace=False)
            for p in (positive_patients, other_patients)
        ]
    )
    return np.isin(groups, chosen)


def fit_and_score(name: str, params: dict, X, y, groups, train_idx, score_idx, feature_names):
    """Fit one model on the training rows and return (model, scores for the other rows)."""
    X_tr, y_tr = X[train_idx], y[train_idx]
    if name == "ann_pytorch":
        inner = inner_split(groups[train_idx], y_tr)
        sub = common.Dataset(
            X={"train": X_tr[~inner], "val": X_tr[inner]},
            y={"train": y_tr[~inner], "val": y_tr[inner]},
            patients={},
            feature_names=feature_names,
        )
        model, _ = train.train_ann(sub, params)
        return model, train.ann_scores(model, X[score_idx])
    _, factory = train.SKLEARN_MODELS[name]
    if name == "svm_rbf":
        X_tr, y_tr = train.subsample(X_tr, y_tr, config.SVM_MAX_TRAIN_ROWS)
    model = factory(params).fit(X_tr, y_tr)
    return model, train.scores_of(model, X[score_idx])


def tune(name: str, X, y, groups, folds, feature_names) -> dict:
    suggest = ann_params_small if name == "ann_pytorch" else train.SKLEARN_MODELS[name][0]

    def objective(trial):
        params = suggest(trial)
        aps = []
        for tr, te in folds:
            _, score = fit_and_score(name, params, X, y, groups, tr, te, feature_names)
            aps.append(average_precision_score(y[te], score))
        return float(np.mean(aps))

    study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=SEED))
    study.optimize(objective, n_trials=config.trials(name))
    print(f"  {name}: best mean CV PR-AUC {study.best_value:.4f} after {len(study.trials)} trials")
    return study.best_params


def out_of_fold(name: str, params: dict, X, y, groups, folds, feature_names):
    """Out-of-fold scores for every development row, plus the per-fold PR-AUC."""
    oof = np.zeros(len(y))
    fold_ap = []
    for tr, te in folds:
        _, score = fit_and_score(name, params, X, y, groups, tr, te, feature_names)
        oof[te] = score
        fold_ap.append(average_precision_score(y[te], score))
    return oof, fold_ap


def main() -> None:
    config.ensure_dirs()
    ds = common.build_dataset()
    print(common.split_summary(ds))
    X, y, groups, folds = development_set(ds)
    print(f"Development set: {len(y)} admissions, {int(y.sum())} readmissions, {FOLDS} folds by patient")

    results, efficiency, cv_rows, best_params = [], [], [], {}
    test_scores = {"patient": ds.patients["test"], "y_true": ds.y["test"]}
    X_test = ds.X["test"]

    def record(name, oof, fold_ap, final_model, train_seconds, score_fn, path):
        threshold = common.choose_threshold(y, oof)
        start = time.perf_counter()
        test_sc = score_fn(final_model, X_test)
        infer = time.perf_counter() - start
        results.append({"model": name, **common.evaluate(ds.y["test"], test_sc, threshold)})
        efficiency.append(
            {
                "model": name,
                "training_seconds": round(train_seconds, 2),
                "inference_ms_per_1000_rows": round(infer / len(X_test) * 1e6, 3),
                "model_size_kb": round(path.stat().st_size / 1024, 1),
            }
        )
        cv_rows.append(
            {
                "model": name,
                "cv_pr_auc_mean": round(float(np.mean(fold_ap)), 4),
                "cv_pr_auc_sd": round(float(np.std(fold_ap)), 4),
                "oof_pr_auc_pooled": round(float(average_precision_score(y, oof)), 4),
                "threshold": round(threshold, 4),
            }
        )
        test_scores[name] = test_sc

    # Baseline: Logistic Regression with class weights, no tuning, same CV protocol.
    def lr_factory():
        return LogisticRegression(class_weight="balanced", max_iter=2000, random_state=SEED)

    oof = np.zeros(len(y))
    fold_ap = []
    for tr, te in folds:
        model = lr_factory().fit(X[tr], y[tr])
        oof[te] = model.predict_proba(X[te])[:, 1]
        fold_ap.append(average_precision_score(y[te], oof[te]))
    start = time.perf_counter()
    final = lr_factory().fit(X, y)
    seconds = time.perf_counter() - start
    path = config.MODELS_DIR / "logistic_regression.joblib"
    joblib.dump(final, path)
    record("logistic_regression", oof, fold_ap, final, seconds,
           lambda m, Z: m.predict_proba(Z)[:, 1], path)

    print("Tuning with Optuna (5-fold cross-validation over patients):")
    all_idx = np.arange(len(y))
    for name in ["decision_tree", "random_forest", "svm_rbf", "gradient_boosting", "ann_pytorch"]:
        best = tune(name, X, y, groups, folds, ds.feature_names)
        best_params[name] = best
        oof, fold_ap = out_of_fold(name, best, X, y, groups, folds, ds.feature_names)

        start = time.perf_counter()
        final, _ = fit_and_score(name, best, X, y, groups, all_idx, all_idx[:1], ds.feature_names)
        seconds = time.perf_counter() - start
        if name == "ann_pytorch":
            path = config.MODELS_DIR / "ann_pytorch.pt"
            torch.save(final.state_dict(), path)
            score_fn = train.ann_scores
        else:
            path = config.MODELS_DIR / f"{name}.joblib"
            joblib.dump(final, path)
            score_fn = train.scores_of
            if hasattr(final, "feature_importances_"):
                pl.DataFrame(
                    {"feature": ds.feature_names, "importance": final.feature_importances_}
                ).sort("importance", descending=True).write_csv(
                    config.RESULTS_DIR / f"feature_importance_{name}.csv"
                )
        record(name, oof, fold_ap, final, seconds, score_fn, path)

    metrics = pl.DataFrame(results)
    metrics.write_csv(config.RESULTS_DIR / "model_metrics.csv")
    pl.DataFrame(efficiency).write_csv(config.RESULTS_DIR / "efficiency.csv")
    pl.DataFrame(cv_rows).write_csv(config.RESULTS_DIR / "cv_summary.csv")
    pl.DataFrame(test_scores).write_csv(config.SCORES_PATH)
    (config.RESULTS_DIR / "best_params.json").write_text(json.dumps(best_params, indent=2))

    print("\nCross-validation summary (development patients):")
    print(pl.DataFrame(cv_rows))
    print("\nTest-set metrics (threshold from out-of-fold predictions):")
    print(metrics)


if __name__ == "__main__":
    main()
