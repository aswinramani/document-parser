"""Calibration: are the model scores meaningful probabilities?

The models use class weights, so their raw scores are not probabilities. This script
measures that, then recalibrates with Platt scaling and with isotonic regression.

Method (no model is retrained):
  * Reads the saved test scores (one score per model per test admission).
  * Calibrators are fitted and applied in 5 folds that split by PATIENT, so no patient is
    ever calibrated on their own outcome. Every test row gets an out-of-fold calibrated value.
  * The test set is used here only to MEASURE calibration. It does not choose or tune a model.

Writes calibration_metrics.csv, calibration_bins.csv and figure_calibration.png.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold

import config

MODELS = [
    ("logistic_regression", "Logistic Regression", "#257de0", "-"),
    ("decision_tree", "Decision Tree", "#f47230", "--"),
    ("random_forest", "Random Forest", "#00b894", "-."),
    ("svm_rbf", "SVM (RBF)", "#f2a600", ":"),
    ("gradient_boosting", "Gradient Boosting", "#008a17", (0, (5, 1, 1, 1))),
    ("ann_pytorch", "ANN (PyTorch)", "#6a4ce2", "-"),
]
INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
BINS = 10
FOLDS = 5


def to_feature(score: np.ndarray) -> np.ndarray:
    """Platt input: the log-odds of a probability-like score, or the raw SVM margin."""
    if score.min() >= 0 and score.max() <= 1:
        clipped = np.clip(score, 1e-6, 1 - 1e-6)
        return np.log(clipped / (1 - clipped))
    return score


def out_of_fold(score, y, groups, method: str) -> np.ndarray:
    """Calibrated value for every row, from calibrators fitted on other patients only."""
    result = np.zeros(len(y))
    splitter = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=config.SEED)
    x = to_feature(score)
    for fit_idx, apply_idx in splitter.split(x, y, groups):
        if method == "platt":
            model = LogisticRegression(C=1e6, max_iter=1000).fit(x[fit_idx].reshape(-1, 1), y[fit_idx])
            result[apply_idx] = model.predict_proba(x[apply_idx].reshape(-1, 1))[:, 1]
        else:
            model = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(score[fit_idx], y[fit_idx])
            result[apply_idx] = model.predict(score[apply_idx])
    return result


def reliability(pred: np.ndarray, y: np.ndarray, bins: int = BINS):
    """Equal-count bins by predicted value: (mean predicted, observed rate, count) for each bin."""
    order = np.argsort(pred, kind="stable")
    rows = []
    for chunk in np.array_split(order, bins):
        rows.append((float(pred[chunk].mean()), float(y[chunk].mean()), len(chunk)))
    return rows


def ece(rows) -> float:
    total = sum(n for _, _, n in rows)
    return sum(abs(p - o) * n for p, o, n in rows) / total


def main() -> None:
    config.ensure_dirs()
    scores = pl.read_csv(config.SCORES_PATH)
    models = [m for m in MODELS if m[0] in scores.columns]
    y = scores["y_true"].to_numpy()
    groups = scores["patient"].to_numpy()
    prevalence = float(y.mean())
    brier_reference = float(np.mean((prevalence - y) ** 2))  # predicting the average for everyone

    metric_rows, bin_rows = [], []
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.4))
    for key, label, color, style in models:
        score = scores[key].to_numpy().astype(float)
        versions = {"raw score": None, "Platt": "platt", "isotonic": "isotonic"}
        for name, method in versions.items():
            if method is None:
                # Raw scores are only comparable with probabilities when they lie in [0, 1].
                pred = score if (score.min() >= 0 and score.max() <= 1) else None
            else:
                pred = out_of_fold(score, y, groups, method)
            if pred is None:
                metric_rows.append({"model": key, "version": name, "brier": None, "brier_skill": None, "ece": None})
                continue
            rows = reliability(pred, y)
            brier = float(np.mean((pred - y) ** 2))
            metric_rows.append(
                {
                    "model": key,
                    "version": name,
                    "brier": round(brier, 5),
                    "brier_skill": round(1 - brier / brier_reference, 4),
                    "ece": round(ece(rows), 4),
                }
            )
            for i, (p, o, n) in enumerate(rows, start=1):
                bin_rows.append({"model": key, "version": name, "bin": i, "mean_predicted": round(p, 5),
                                 "observed_rate": round(o, 5), "n": n})
            if name == "raw score":
                axes[0].plot([r[0] for r in rows], [r[1] for r in rows], color=color, linestyle=style,
                             linewidth=2, marker="o", markersize=3, label=label)
            if name == "Platt":
                axes[1].plot([r[0] for r in rows], [r[1] for r in rows], color=color, linestyle=style,
                             linewidth=2, marker="o", markersize=3, label=label)

    top = 0.12
    for ax, title in zip(axes, ["Raw scores", "After Platt scaling (out of fold, by patient)"]):
        ax.plot([0, 1], [0, 1], color=SOFT, linewidth=1, linestyle=(0, (1, 3)))
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Mean predicted value in the bin")
        ax.set_ylabel("Observed readmission rate in the bin")
        ax.grid(True, color=GRID, linewidth=0.8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_xlim(0, 1)
    axes[0].set_ylim(0, top)
    axes[1].set_xlim(0, top)
    axes[1].set_ylim(0, top)
    axes[1].legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(config.RESULTS_DIR / "figure_calibration.png", dpi=150, facecolor="white")
    plt.close(fig)

    table = pl.DataFrame(metric_rows)
    table.write_csv(config.RESULTS_DIR / "calibration_metrics.csv")
    pl.DataFrame(bin_rows).write_csv(config.RESULTS_DIR / "calibration_bins.csv")
    pl.Config.set_tbl_rows(60)
    print(f"Test set: {len(y)} admissions, prevalence {prevalence:.4f}, Brier of the constant-rate reference {brier_reference:.5f}")
    print(table)


if __name__ == "__main__":
    main()
