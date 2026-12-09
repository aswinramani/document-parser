"""Figures and tables for the report (section 4).

Reads results/model_metrics.csv, results/feature_importance_*.csv and
data/test_scores.csv (written by 03_train_models.py). Writes PNG figures and
results/model_comparison.md into results/.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from matplotlib.colors import LinearSegmentedColormap
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)

import config

# Fixed order, one colour per model, never re-assigned (validated categorical palette, light mode).
# Line style is a second cue so the chart does not rely on colour alone.
MODELS = [
    ("logistic_regression", "Logistic Regression", "#257de0", "-"),
    ("decision_tree", "Decision Tree", "#f47230", "--"),
    ("random_forest", "Random Forest", "#00b894", "-."),
    ("svm_rbf", "SVM (RBF)", "#f2a600", ":"),
    ("gradient_boosting", "Gradient Boosting", "#008a17", (0, (5, 1, 1, 1))),
    ("ann_pytorch", "ANN (PyTorch)", "#6a4ce2", "-"),
]
INK = "#191919"
INK_SOFT = "#666666"
GRID = "#e6e6e6"

plt.rcParams.update(
    {
        "font.size": 10,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK,
        "axes.titlecolor": INK,
        "xtick.color": INK_SOFT,
        "ytick.color": INK_SOFT,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "figure.dpi": 150,
        "savefig.bbox": "tight",
        "savefig.facecolor": "white",
    }
)


def curve_figure(scores: pl.DataFrame, metrics: pl.DataFrame, kind: str) -> None:
    y = scores["y_true"].to_numpy()
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    for key, label, color, style in MODELS:
        s = scores[key].to_numpy()
        if kind == "roc":
            x_vals, y_vals, _ = roc_curve(y, s)
            value = metrics.filter(pl.col("model") == key)["roc_auc"][0]
            tag = "AUC"
        else:
            y_vals, x_vals, _ = precision_recall_curve(y, s)
            value = metrics.filter(pl.col("model") == key)["pr_auc"][0]
            tag = "AP"
        ax.plot(x_vals, y_vals, color=color, linestyle=style, linewidth=2, label=f"{label} ({tag} {value:.3f})")
    if kind == "roc":
        ax.plot([0, 1], [0, 1], color=INK_SOFT, linewidth=1, linestyle=(0, (1, 3)), label="Chance")
        ax.set_xlabel("False positive rate")
        ax.set_ylabel("True positive rate (recall)")
    else:
        ax.axhline(y.mean(), color=INK_SOFT, linewidth=1, linestyle=(0, (1, 3)), label=f"Chance (rate {y.mean():.3f})")
        ax.set_xlabel("Recall")
        ax.set_ylabel("Precision")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.legend(frameon=False, fontsize=8, loc="lower right" if kind == "roc" else "upper right")
    fig.savefig(config.RESULTS_DIR / f"figure_{kind}_curves.png")
    plt.close(fig)


def confusion_figure(scores: pl.DataFrame, metrics: pl.DataFrame) -> None:
    y = scores["y_true"].to_numpy()
    cmap = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#257de0"])
    columns = 3
    rows = -(-len(MODELS) // columns)  # ceiling division
    fig, grid = plt.subplots(rows, columns, figsize=(3.2 * columns, 3.3 * rows))
    axes = list(grid.flat)
    for extra in axes[len(MODELS):]:
        extra.axis("off")
    for ax, (key, label, _, _) in zip(axes, MODELS):
        threshold = metrics.filter(pl.col("model") == key)["threshold"][0]
        predicted = (scores[key].to_numpy() >= threshold).astype(int)
        matrix = confusion_matrix(y, predicted, labels=[0, 1])
        # Colour by share of each true class so the rare positive row stays readable.
        share = matrix / matrix.sum(axis=1, keepdims=True)
        ax.imshow(share, cmap=cmap, vmin=0, vmax=1)
        for i in range(2):
            for j in range(2):
                ax.text(j, i, f"{matrix[i, j]}", ha="center", va="center",
                        color="white" if share[i, j] > 0.6 else INK, fontsize=11)
        ax.set_xticks([0, 1], ["No", "Yes"])
        ax.set_yticks([0, 1], ["No", "Yes"])
        ax.set_xlabel("Predicted readmission")
        ax.set_title(label, fontsize=10)
        ax.grid(False)
    for row_start in range(0, len(MODELS), columns):
        axes[row_start].set_ylabel("Actual readmission")
    fig.tight_layout(h_pad=2.5)
    fig.savefig(config.RESULTS_DIR / "figure_confusion_matrices.png")
    plt.close(fig)


def importance_figure() -> None:
    panels = [("random_forest", "Random Forest"), ("decision_tree", "Decision Tree")]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    for ax, (key, label) in zip(axes, panels):
        top = pl.read_csv(config.RESULTS_DIR / f"feature_importance_{key}.csv").head(12).reverse()
        ax.barh(top["feature"].to_list(), top["importance"].to_numpy(), color="#257de0", height=0.62)
        ax.set_title(label, fontsize=10)
        ax.set_xlabel("Importance")
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    fig.savefig(config.RESULTS_DIR / "figure_feature_importance.png")
    plt.close(fig)


def bootstrap_ci(scores: pl.DataFrame, n_boot: int = 500) -> pl.DataFrame:
    """95% bootstrap intervals for ROC-AUC and PR-AUC, resampling whole patients.

    A patient's admissions are correlated, so patients (not rows) are resampled.
    The same resamples are used for every model, so the models are compared fairly.
    """
    rng = np.random.default_rng(config.SEED)
    patients = scores["patient"].to_numpy()
    y = scores["y_true"].to_numpy()
    order = np.argsort(patients, kind="stable")
    unique, starts = np.unique(patients[order], return_index=True)
    groups = np.split(order, starts[1:])  # row indices for each patient

    draws = []
    while len(draws) < n_boot:
        picked = rng.integers(0, len(unique), size=len(unique))
        rows = np.concatenate([groups[i] for i in picked])
        if 0 < y[rows].sum() < len(rows):
            draws.append(rows)

    out = []
    for key, _, _, _ in MODELS:
        s = scores[key].to_numpy()
        roc = [roc_auc_score(y[r], s[r]) for r in draws]
        pr = [average_precision_score(y[r], s[r]) for r in draws]
        out.append(
            {
                "model": key,
                "roc_auc_lo": float(np.percentile(roc, 2.5)),
                "roc_auc_hi": float(np.percentile(roc, 97.5)),
                "pr_auc_lo": float(np.percentile(pr, 2.5)),
                "pr_auc_hi": float(np.percentile(pr, 97.5)),
            }
        )
    return pl.DataFrame(out)


def comparison_table(metrics: pl.DataFrame, ci: pl.DataFrame, efficiency: pl.DataFrame) -> str:
    names = {key: label for key, label, _, _ in MODELS}
    bounds = {row["model"]: row for row in ci.iter_rows(named=True)}
    lines = [
        "| Model | Precision | Recall | F1 | ROC-AUC (95% CI) | PR-AUC (95% CI) |",
        "|---|---|---|---|---|---|",
    ]
    for row in metrics.iter_rows(named=True):
        b = bounds[row["model"]]
        lines.append(
            f"| {names[row['model']]} | {row['precision']:.3f} | {row['recall']:.3f} | "
            f"{row['f1']:.3f} | {row['roc_auc']:.3f} ({b['roc_auc_lo']:.3f}-{b['roc_auc_hi']:.3f}) | "
            f"{row['pr_auc']:.3f} ({b['pr_auc_lo']:.3f}-{b['pr_auc_hi']:.3f}) |"
        )
    lines += ["", "| Model | Training time (s) | Inference (ms per 1,000 rows) | Model size (KB) |", "|---|---|---|---|"]
    for row in efficiency.iter_rows(named=True):
        lines.append(
            f"| {names[row['model']]} | {row['training_seconds']:.2f} | "
            f"{row['inference_ms_per_1000_rows']:.2f} | {row['model_size_kb']:.1f} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    config.ensure_dirs()
    metrics = pl.read_csv(config.RESULTS_DIR / "model_metrics.csv")
    efficiency = pl.read_csv(config.RESULTS_DIR / "efficiency.csv")
    scores = pl.read_csv(config.SCORES_PATH)
    MODELS[:] = [m for m in MODELS if m[0] in scores.columns]  # older iterations have fewer models

    curve_figure(scores, metrics, "roc")
    curve_figure(scores, metrics, "pr")
    confusion_figure(scores, metrics)
    importance_figure()

    ci = bootstrap_ci(scores)
    ci.write_csv(config.RESULTS_DIR / "metrics_ci.csv")
    table = comparison_table(metrics, ci, efficiency)
    (config.RESULTS_DIR / "model_comparison.md").write_text(table)
    n = len(scores)
    positives = int(np.sum(scores["y_true"].to_numpy()))
    print(f"Test set: {n} admissions, {positives} readmissions")
    print(table)
    print(f"Figures written to {config.RESULTS_DIR}")


if __name__ == "__main__":
    main()
