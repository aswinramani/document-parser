"""Leave-one-state-out check: does a model trained on some states work on an unseen one?

For each state, train on the other states (patients never shared) and score two sets:
  * "seen states": a random 20% of the training states' patients, held back from training;
  * "held-out state": every admission of the state the model never saw.
A large drop from the first to the second means the model learned something specific
to the places it was trained on. Threshold-free metrics only (ROC-AUC, PR-AUC).

Hyperparameters come from best_params.json of the current run (tuned on all states,
so they carry a small optimism; the model weights themselves never see the held-out state).
"""

import importlib
import json

import numpy as np
import polars as pl
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score

import common
import config

train = importlib.import_module("03_train_models")
SEED = config.SEED


def fit_models(X, y, patients, tr_mask, params, feature_names):
    """Fit Logistic Regression, Random Forest and the ANN on the training rows."""
    models = {}
    lr = LogisticRegression(class_weight="balanced", max_iter=2000, random_state=SEED)
    models["logistic_regression"] = lr.fit(X[tr_mask], y[tr_mask]).predict_proba

    rf = RandomForestClassifier(
        class_weight="balanced_subsample", n_jobs=-1, random_state=SEED, **params["random_forest"]
    )
    models["random_forest"] = rf.fit(X[tr_mask], y[tr_mask]).predict_proba

    # ANN: keep 15% of the training patients aside for early stopping.
    rng = np.random.default_rng(SEED)
    train_patients = np.unique(patients[tr_mask])
    inner = np.isin(patients, rng.choice(train_patients, size=int(0.15 * len(train_patients)), replace=False))
    sub = common.Dataset(
        X={"train": X[tr_mask & ~inner], "val": X[tr_mask & inner]},
        y={"train": y[tr_mask & ~inner], "val": y[tr_mask & inner]},
        patients={},
        feature_names=feature_names,
    )
    ann, _ = train.train_ann(sub, params["ann_pytorch"])
    models["ann_pytorch"] = lambda Z: np.column_stack([1 - train.ann_scores(ann, Z), train.ann_scores(ann, Z)])
    return models


def main() -> None:
    config.ensure_dirs()
    df = common.load_admissions()
    params = json.loads((config.RESULTS_DIR / "best_params.json").read_text())
    y = df[common.LABEL].to_numpy()
    patients = df["PATIENT"].to_numpy()
    states = df["state"].to_numpy()

    rows = []
    for held in sorted(set(states)):
        fit_mask = states != held
        X, names = common.feature_matrix(df, fit_mask)

        rng = np.random.default_rng(SEED)
        fit_patients = np.unique(patients[fit_mask])
        seen_patients = rng.choice(fit_patients, size=int(0.2 * len(fit_patients)), replace=False)
        seen_mask = fit_mask & np.isin(patients, seen_patients)
        tr_mask = fit_mask & ~seen_mask
        held_mask = ~fit_mask

        models = fit_models(X, y, patients, tr_mask, params, names)
        for model_name, predict in models.items():
            for label, mask in [("seen states (20% of patients)", seen_mask), ("held-out state", held_mask)]:
                score = predict(X[mask])[:, 1]
                rows.append(
                    {
                        "held_out_state": held,
                        "model": model_name,
                        "evaluated_on": label,
                        "admissions": int(mask.sum()),
                        "readmissions": int(y[mask].sum()),
                        "roc_auc": round(float(roc_auc_score(y[mask], score)), 4),
                        "pr_auc": round(float(average_precision_score(y[mask], score)), 4),
                    }
                )
        print(f"  held out {held}: done")

    table = pl.DataFrame(rows)
    table.write_csv(config.RESULTS_DIR / "state_holdout.csv")
    pl.Config.set_tbl_rows(60)
    print(table)
    summary = (
        table.group_by("model", "evaluated_on")
        .agg(pl.col("roc_auc").mean().round(3), pl.col("pr_auc").mean().round(3))
        .sort("model", "evaluated_on")
    )
    print("\nAverage over the held-out states:")
    print(summary)


if __name__ == "__main__":
    main()
