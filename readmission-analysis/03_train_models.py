"""Tune and train five models on the same patient-level split.

Models: Logistic Regression (baseline), Decision Tree, Random Forest, RBF SVM
(scikit-learn) and an MLP (PyTorch). Optuna tunes each model on the validation
split only, maximising PR-AUC (average precision), which suits rare readmissions.
The decision threshold is then chosen on the validation set and applied to the
test set once.

Writes results/model_metrics.csv, results/efficiency.csv, results/best_params.json,
results/feature_importance_*.csv, data/test_scores.csv and models/.
"""

import json
import time

import joblib
import numpy as np
import optuna
import polars as pl
import torch
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

import common
import config

optuna.logging.set_verbosity(optuna.logging.WARNING)
SEED = config.SEED


def scores_of(model, X) -> np.ndarray:
    """Probability of readmission, or the SVM decision value (only the ranking matters)."""
    if hasattr(model, "predict_proba"):
        return model.predict_proba(X)[:, 1]
    return model.decision_function(X)


def tune(name: str, objective) -> dict:
    study = optuna.create_study(
        direction="maximize", sampler=optuna.samplers.TPESampler(seed=SEED)
    )
    study.optimize(objective, n_trials=config.trials(name))
    print(f"  {name}: best validation PR-AUC {study.best_value:.4f} after {len(study.trials)} trials")
    return study.best_params


def subsample(X, y, cap: int):
    """All positives plus a random sample of negatives, up to `cap` rows."""
    rng = np.random.default_rng(SEED)
    pos = np.flatnonzero(y == 1)
    neg = np.flatnonzero(y == 0)
    n_neg = min(max(cap - len(pos), 0), len(neg))
    keep = np.concatenate([pos, rng.choice(neg, size=n_neg, replace=False)])
    return X[keep], y[keep]


# ---- scikit-learn models -------------------------------------------------


def tree_params(trial) -> dict:
    return {
        "max_depth": trial.suggest_int("max_depth", 2, 12),
        "min_samples_leaf": trial.suggest_int("min_samples_leaf", 5, 100, log=True),
        "ccp_alpha": trial.suggest_float("ccp_alpha", 1e-6, 1e-2, log=True),  # pruning
    }


def forest_params(trial) -> dict:
    return {
        "n_estimators": trial.suggest_int("n_estimators", 100, 300, step=50),
        "max_depth": trial.suggest_int("max_depth", 3, 14),
        "min_samples_leaf": trial.suggest_int("min_samples_leaf", 3, 50, log=True),
        "max_features": trial.suggest_categorical("max_features", ["sqrt", "log2", 0.5]),
    }


def svm_params(trial) -> dict:
    return {
        "C": trial.suggest_float("C", 0.1, 100, log=True),
        "gamma": trial.suggest_float("gamma", 1e-4, 1e-1, log=True),
    }


def boosting_params(trial) -> dict:
    return {
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
        "max_iter": trial.suggest_int("max_iter", 100, 400, step=50),
        "max_depth": trial.suggest_int("max_depth", 2, 8),
        "max_leaf_nodes": trial.suggest_int("max_leaf_nodes", 8, 64),
        "min_samples_leaf": trial.suggest_int("min_samples_leaf", 20, 200, log=True),
        "l2_regularization": trial.suggest_float("l2_regularization", 1e-3, 10.0, log=True),
    }


SKLEARN_MODELS = {
    "decision_tree": (
        tree_params,
        lambda p: DecisionTreeClassifier(class_weight="balanced", random_state=SEED, **p),
    ),
    "random_forest": (
        forest_params,
        lambda p: RandomForestClassifier(
            class_weight="balanced_subsample", n_jobs=-1, random_state=SEED, **p
        ),
    ),
    "svm_rbf": (
        svm_params,
        lambda p: SVC(kernel="rbf", class_weight="balanced", **p),
    ),
    # Named in the Annexure-5B problem statement (Logistic Regression, Random Forest, Gradient Boosting).
    "gradient_boosting": (
        boosting_params,
        lambda p: HistGradientBoostingClassifier(
            class_weight="balanced", early_stopping=False, random_state=SEED, **p
        ),
    ),
}


def run_sklearn(name: str, ds: common.Dataset):
    suggest, factory = SKLEARN_MODELS[name]
    X_fit, y_fit = ds.X["train"], ds.y["train"]
    if name == "svm_rbf":
        X_fit, y_fit = subsample(X_fit, y_fit, config.SVM_MAX_TRAIN_ROWS)

    def objective(trial):
        model = factory(suggest(trial)).fit(X_fit, y_fit)
        return average_precision_score(ds.y["val"], scores_of(model, ds.X["val"]))

    best = tune(name, objective)
    start = time.perf_counter()
    model = factory(best).fit(X_fit, y_fit)
    train_seconds = time.perf_counter() - start
    return model, best, train_seconds


# ---- PyTorch ANN ---------------------------------------------------------


class Mlp(torch.nn.Module):
    def __init__(self, n_in: int, hidden: list, dropout: float):
        super().__init__()
        layers, prev = [], n_in
        for width in hidden:
            layers += [torch.nn.Linear(prev, width), torch.nn.ReLU(), torch.nn.Dropout(dropout)]
            prev = width
        layers.append(torch.nn.Linear(prev, 1))
        self.net = torch.nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x).squeeze(1)


def ann_scores(model: Mlp, X: np.ndarray) -> np.ndarray:
    model.eval()
    with torch.no_grad():
        return torch.sigmoid(model(torch.from_numpy(X))).numpy()


def ann_params(trial) -> dict:
    return {
        "n_layers": trial.suggest_int("n_layers", 1, 3),
        "units": trial.suggest_categorical("units", [16, 32, 64, 128]),
        "dropout": trial.suggest_float("dropout", 0.0, 0.5),
        "lr": trial.suggest_float("lr", 1e-4, 1e-2, log=True),
        "weight_decay": trial.suggest_float("weight_decay", 1e-6, 1e-2, log=True),
    }


def train_ann(ds: common.Dataset, params: dict) -> tuple:
    """Train with a weighted loss, cosine learning-rate schedule and early stopping on val PR-AUC."""
    torch.manual_seed(SEED)
    X = torch.from_numpy(ds.X["train"])
    y = torch.from_numpy(ds.y["train"]).float()
    model = Mlp(X.shape[1], [params["units"]] * params["n_layers"], params["dropout"])
    pos_weight = (y == 0).sum() / y.sum().clamp(min=1)
    loss_fn = torch.nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=params["lr"], weight_decay=params["weight_decay"]
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=config.ANN_MAX_EPOCHS)

    best_score, best_state, stale = -1.0, None, 0
    generator = torch.Generator().manual_seed(SEED)
    for _ in range(config.ANN_MAX_EPOCHS):
        model.train()
        order = torch.randperm(len(X), generator=generator)
        for start in range(0, len(X), config.ANN_BATCH_SIZE):
            batch = order[start : start + config.ANN_BATCH_SIZE]
            optimizer.zero_grad()
            loss_fn(model(X[batch]), y[batch]).backward()
            optimizer.step()
        scheduler.step()

        score = average_precision_score(ds.y["val"], ann_scores(model, ds.X["val"]))
        if score > best_score:
            best_score, stale = score, 0
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
        else:
            stale += 1
            if stale >= config.ANN_PATIENCE:
                break
    model.load_state_dict(best_state)
    return model, best_score


def run_ann(ds: common.Dataset):
    best = tune("ann_pytorch", lambda trial: train_ann(ds, ann_params(trial))[1])
    start = time.perf_counter()
    model, _ = train_ann(ds, best)
    return model, best, time.perf_counter() - start


# ---- main ----------------------------------------------------------------


def main() -> None:
    config.ensure_dirs()
    ds = common.build_dataset()
    print(common.split_summary(ds))

    results, efficiency, best_params = [], [], {}
    test_scores = {"patient": ds.patients["test"], "y_true": ds.y["test"]}

    def record(name, val_scores, test_sc, train_seconds, infer_seconds, size_bytes):
        threshold = common.choose_threshold(ds.y["val"], val_scores)
        results.append({"model": name, **common.evaluate(ds.y["test"], test_sc, threshold)})
        efficiency.append(
            {
                "model": name,
                "training_seconds": round(train_seconds, 2),
                "inference_ms_per_1000_rows": round(1000 * infer_seconds / len(ds.y["test"]) * 1000, 3),
                "model_size_kb": round(size_bytes / 1024, 1),
            }
        )
        test_scores[name] = test_sc

    def timed_scores(score_fn, X):
        start = time.perf_counter()
        out = score_fn(X)
        return out, time.perf_counter() - start

    # Baseline: Logistic Regression with class weights (no tuning).
    start = time.perf_counter()
    baseline = LogisticRegression(class_weight="balanced", max_iter=2000, random_state=SEED)
    baseline.fit(ds.X["train"], ds.y["train"])
    train_seconds = time.perf_counter() - start
    test_sc, infer = timed_scores(lambda X: scores_of(baseline, X), ds.X["test"])
    joblib.dump(baseline, config.MODELS_DIR / "logistic_regression.joblib")
    record(
        "logistic_regression",
        scores_of(baseline, ds.X["val"]),
        test_sc,
        train_seconds,
        infer,
        (config.MODELS_DIR / "logistic_regression.joblib").stat().st_size,
    )

    print("Tuning with Optuna (validation split only):")
    for name in SKLEARN_MODELS:
        model, best, train_seconds = run_sklearn(name, ds)
        best_params[name] = best
        path = config.MODELS_DIR / f"{name}.joblib"
        joblib.dump(model, path)
        test_sc, infer = timed_scores(lambda X, m=model: scores_of(m, X), ds.X["test"])
        record(name, scores_of(model, ds.X["val"]), test_sc, train_seconds, infer, path.stat().st_size)
        if hasattr(model, "feature_importances_"):
            importance = pl.DataFrame(
                {"feature": ds.feature_names, "importance": model.feature_importances_}
            ).sort("importance", descending=True)
            importance.write_csv(config.RESULTS_DIR / f"feature_importance_{name}.csv")

    model, best, train_seconds = run_ann(ds)
    best_params["ann_pytorch"] = best
    path = config.MODELS_DIR / "ann_pytorch.pt"
    torch.save(model.state_dict(), path)
    test_sc, infer = timed_scores(lambda X: ann_scores(model, X), ds.X["test"])
    record("ann_pytorch", ann_scores(model, ds.X["val"]), test_sc, train_seconds, infer, path.stat().st_size)

    metrics = pl.DataFrame(results)
    metrics.write_csv(config.RESULTS_DIR / "model_metrics.csv")
    pl.DataFrame(efficiency).write_csv(config.RESULTS_DIR / "efficiency.csv")
    pl.DataFrame(test_scores).write_csv(config.SCORES_PATH)
    (config.RESULTS_DIR / "best_params.json").write_text(json.dumps(best_params, indent=2))

    print("\nTest-set metrics (threshold chosen on the validation set):")
    print(metrics)
    print("\nEfficiency:")
    print(pl.DataFrame(efficiency))


if __name__ == "__main__":
    main()
