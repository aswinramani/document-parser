"""Diagnose the models: where do they fail, and what would improve them?

1. Learning curves (validation set): does more training data help, and which model most?
2. Feature-group ablation (validation set): where does the signal come from?
3. Error analysis (test set): missed readmissions vs caught ones; results by subgroup.
4. Risk deciles (test set): how many readmissions fall in the highest-risk patients.

Anything that guides a decision uses the validation set. The test set is only used
to describe the final models, never to choose between options.

Reads the outputs of 03_train_models.py. Writes tables and figures to results/.
"""

import importlib
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score

import common
import config

train = importlib.import_module("03_train_models")  # module names starting with a digit

MODELS = [
    ("logistic_regression", "Logistic Regression", "#257de0", "-"),
    ("decision_tree", "Decision Tree", "#f47230", "--"),
    ("random_forest", "Random Forest", "#00b894", "-."),
    ("svm_rbf", "SVM (RBF)", "#f2a600", ":"),
    ("gradient_boosting", "Gradient Boosting", "#008a17", (0, (5, 1, 1, 1))),
    ("ann_pytorch", "ANN (PyTorch)", "#6a4ce2", "-"),
]
INK, INK_SOFT, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update(
    {
        "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK, "axes.titlecolor": INK,
        "xtick.color": INK_SOFT, "ytick.color": INK_SOFT, "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "figure.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white",
    }
)

OUT = config.RESULTS_DIR


# ---- 1. learning curves ---------------------------------------------------


def make_models(params: dict):
    """The three models of the learning curve, with the hyperparameters found in 03."""
    return {
        "logistic_regression": lambda ds: _fit_sklearn(
            LogisticRegression(class_weight="balanced", max_iter=2000, random_state=config.SEED), ds
        ),
        "random_forest": lambda ds: _fit_sklearn(
            RandomForestClassifier(
                class_weight="balanced_subsample", n_jobs=-1, random_state=config.SEED,
                **params["random_forest"],
            ),
            ds,
        ),
        "ann_pytorch": lambda ds: _fit_ann(ds, params["ann_pytorch"]),
    }


def _fit_sklearn(model, ds):
    model.fit(ds.X["train"], ds.y["train"])
    return lambda X: model.predict_proba(X)[:, 1]


def _fit_ann(ds, ann_params):
    model, _ = train.train_ann(ds, ann_params)
    return lambda X: train.ann_scores(model, X)


def subsample_train(ds: common.Dataset, fraction: float, seed: int) -> common.Dataset:
    """Keep a random share of the training PATIENTS (never split a patient)."""
    rng = np.random.default_rng(seed)
    patients = np.unique(ds.patients["train"])
    keep = rng.choice(patients, size=max(1, int(len(patients) * fraction)), replace=False)
    mask = np.isin(ds.patients["train"], keep)
    return common.Dataset(
        X={**ds.X, "train": ds.X["train"][mask]},
        y={**ds.y, "train": ds.y["train"][mask]},
        patients={**ds.patients, "train": ds.patients["train"][mask]},
        feature_names=ds.feature_names,
    )


def learning_curves(ds: common.Dataset, params: dict) -> pl.DataFrame:
    fractions = [0.1, 0.25, 0.5, 0.75, 1.0]
    rows = []
    for key, fit in make_models(params).items():
        for fraction in fractions:
            roc, ap, positives, patients = [], [], [], []
            for repeat in range(3):
                sub = subsample_train(ds, fraction, seed=config.SEED + repeat)
                score = fit(sub)(sub.X["val"])
                roc.append(roc_auc_score(sub.y["val"], score))
                ap.append(average_precision_score(sub.y["val"], score))
                positives.append(int(sub.y["train"].sum()))
                patients.append(len(np.unique(sub.patients["train"])))
            rows.append(
                {
                    "model": key, "fraction": fraction,
                    "train_patients": int(np.mean(patients)), "train_positives": int(np.mean(positives)),
                    "val_roc_auc": round(float(np.mean(roc)), 4), "val_roc_auc_sd": round(float(np.std(roc)), 4),
                    "val_pr_auc": round(float(np.mean(ap)), 4), "val_pr_auc_sd": round(float(np.std(ap)), 4),
                }
            )
            print(f"  learning curve {key} {fraction:.2f}: val PR-AUC {rows[-1]['val_pr_auc']:.4f}")
    return pl.DataFrame(rows)


def learning_curve_figure(curve: pl.DataFrame) -> None:
    names = {k: (label, color, style) for k, label, color, style in MODELS}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, (metric, title) in zip(axes, [("val_pr_auc", "PR-AUC"), ("val_roc_auc", "ROC-AUC")]):
        for key in curve["model"].unique(maintain_order=True):
            label, color, style = names[key]
            part = curve.filter(pl.col("model") == key)
            x = part["train_positives"].to_numpy()
            y = part[metric].to_numpy()
            sd = part[f"{metric}_sd"].to_numpy()
            ax.plot(x, y, color=color, linestyle=style, linewidth=2, marker="o", markersize=4, label=label)
            ax.fill_between(x, y - sd, y + sd, color=color, alpha=0.12, linewidth=0)
        ax.set_xlabel("Readmissions in the training data")
        ax.set_ylabel(f"Validation {title}")
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "figure_learning_curves.png")
    plt.close(fig)


# ---- 2. feature-group ablation -------------------------------------------


def feature_group(name: str) -> str:
    if name in ("age_at_admission",) or name.startswith(("GENDER_", "RACE_", "ETHNICITY_")):
        return "demographics"
    if name in ("prior_admissions_log", "days_since_last_discharge", "first_admission", "ed_visits_prior_180d"):
        return "history"
    if name == "length_of_stay_days":
        return "stay"
    return "conditions"  # active_condition_count and cond_* flags


def ablation(ds: common.Dataset, params: dict) -> pl.DataFrame:
    groups = np.array([feature_group(n) for n in ds.feature_names])
    fitters = {
        "logistic_regression": lambda cols: _score_columns(
            LogisticRegression(class_weight="balanced", max_iter=2000, random_state=config.SEED), ds, cols
        ),
        "random_forest": lambda cols: _score_columns(
            RandomForestClassifier(
                class_weight="balanced_subsample", n_jobs=-1, random_state=config.SEED,
                **params["random_forest"],
            ),
            ds,
            cols,
        ),
    }
    rows = []
    settings = [("all features", np.ones(len(groups), dtype=bool))]
    for g in ["demographics", "history", "stay", "conditions"]:
        settings.append((f"without {g}", groups != g))
        settings.append((f"only {g}", groups == g))
    for key, fit in fitters.items():
        for label, cols in settings:
            roc, ap = fit(cols)
            rows.append({"model": key, "features": label, "n_features": int(cols.sum()),
                         "val_roc_auc": round(roc, 4), "val_pr_auc": round(ap, 4)})
    return pl.DataFrame(rows)


def _score_columns(model, ds, cols):
    model.fit(ds.X["train"][:, cols], ds.y["train"])
    score = model.predict_proba(ds.X["val"][:, cols])[:, 1]
    return roc_auc_score(ds.y["val"], score), average_precision_score(ds.y["val"], score)


# ---- 3 and 4. error analysis and risk deciles (test set) ------------------


def age_band(age: np.ndarray) -> np.ndarray:
    labels = np.array(["0-17", "18-34", "35-49", "50-64", "65-79", "80+"])
    return labels[np.digitize(age, [18, 35, 50, 65, 80])]


def error_analysis() -> None:
    scores = pl.read_csv(config.SCORES_PATH)
    MODELS[:] = [m for m in MODELS if m[0] in scores.columns]  # older iterations have fewer models
    thresholds = {r["model"]: r["threshold"] for r in pl.read_csv(OUT / "model_metrics.csv").iter_rows(named=True)}
    test = common.assign_splits(common.load_admissions()).filter(pl.col("split") == "test")
    assert (test["PATIENT"].to_numpy() == scores["patient"].to_numpy()).all(), "row order mismatch"

    race = test["RACE"].to_numpy()
    test = test.with_columns(
        pl.Series("age_band", age_band(test["age_at_admission"].to_numpy())),
        pl.Series("race_group", np.where(np.isin(race, ["white", "black", "asian"]), race, "other")),
    )
    y = scores["y_true"].to_numpy()

    profile_rows, subgroup_rows, decile_rows = [], [], []
    for key, label, _, _ in MODELS:
        s = scores[key].to_numpy()
        flagged = s >= thresholds[key]
        outcome = np.where(y == 1, np.where(flagged, "caught (TP)", "missed (FN)"),
                           np.where(flagged, "false alarm (FP)", "true negative (TN)"))
        # What do missed readmissions look like compared with caught ones?
        for name in ["caught (TP)", "missed (FN)", "false alarm (FP)", "true negative (TN)"]:
            part = test.filter(pl.Series(outcome == name))
            if part.height:
                profile_rows.append(
                    {"model": key, "group": name, "n": part.height,
                     "mean_age": round(part["age_at_admission"].mean(), 1),
                     "mean_active_conditions": round(part["active_condition_count"].mean(), 1),
                     "mean_prior_admissions": round(part["prior_admissions"].mean(), 2),
                     "mean_length_of_stay": round(part["length_of_stay_days"].mean(), 1)}
                )
        # Subgroup results at the model's own threshold.
        for column in ["age_band", "GENDER", "race_group", "ETHNICITY", "state"]:
            for value in sorted(test[column].unique().to_list()):
                mask = (test[column] == value).to_numpy()
                positives = int(y[mask].sum())
                subgroup_rows.append(
                    {"model": key, "attribute": column, "value": value, "n": int(mask.sum()),
                     "readmissions": positives,
                     "flagged_share": round(float(flagged[mask].mean()), 4),
                     "recall": round(float(flagged[mask & (y == 1)].sum() / positives), 4) if positives else None,
                     "precision": round(float((flagged & (y == 1))[mask].sum() / flagged[mask].sum()), 4)
                     if flagged[mask].sum() else None}
                )
        # Risk deciles: patients ranked by score, highest risk first.
        order = np.argsort(-s, kind="stable")
        bins = np.array_split(order, 10)
        captured = 0
        for i, rows in enumerate(bins, start=1):
            positives = int(y[rows].sum())
            captured += positives
            decile_rows.append(
                {"model": key, "decile": i, "n": len(rows), "readmissions": positives,
                 "rate": round(positives / len(rows), 4),
                 "cumulative_capture": round(captured / y.sum(), 4)}
            )

    pl.DataFrame(profile_rows).write_csv(OUT / "error_profile.csv")
    pl.DataFrame(subgroup_rows).write_csv(OUT / "subgroup_metrics.csv")
    deciles = pl.DataFrame(decile_rows)
    deciles.write_csv(OUT / "risk_deciles.csv")
    lift_figure(deciles)

    print("\nShare of all readmissions found in the top 10% / 20% of admissions by risk (test set):")
    for key, label, _, _ in MODELS:
        part = deciles.filter(pl.col("model") == key)
        top10 = part.filter(pl.col("decile") == 1)["cumulative_capture"][0]
        top20 = part.filter(pl.col("decile") == 2)["cumulative_capture"][0]
        print(f"  {label}: top 10% captures {top10:.0%}, top 20% captures {top20:.0%}")


def lift_figure(deciles: pl.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    for key, label, color, style in MODELS:
        part = deciles.filter(pl.col("model") == key)
        x = np.concatenate([[0], part["decile"].to_numpy() * 10])
        y = np.concatenate([[0], part["cumulative_capture"].to_numpy()])
        ax.plot(x, y, color=color, linestyle=style, linewidth=2, label=label)
    ax.plot([0, 100], [0, 1], color=INK_SOFT, linewidth=1, linestyle=(0, (1, 3)), label="Random order")
    ax.set_xlabel("Admissions screened, highest risk first (%)")
    ax.set_ylabel("Share of readmissions found")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.02)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.savefig(OUT / "figure_risk_capture.png")
    plt.close(fig)


def main() -> None:
    config.ensure_dirs()
    params = json.loads((OUT / "best_params.json").read_text())
    ds = common.build_dataset()

    print("1. Learning curves (validation set):")
    curve = learning_curves(ds, params)
    curve.write_csv(OUT / "learning_curves.csv")
    learning_curve_figure(curve)

    print("\n2. Feature-group ablation (validation set):")
    table = ablation(ds, params)
    table.write_csv(OUT / "ablation.csv")
    print(table)

    print("\n3-4. Error analysis and risk deciles (test set):")
    error_analysis()
    print(f"\nWritten to {OUT}")


if __name__ == "__main__":
    main()
