"""Compare the iterations side by side (report section 4: the journey).

Reads the saved results of each iteration and writes results/iteration_comparison.md
and results/iteration_comparison.csv. Iterations whose results are missing are skipped.
"""

import polars as pl

import config

RESULTS = config.HERE / "results"
DATA = config.DATA_DIR

# label, results folder, admissions table, test-score file, description
ITERATIONS = [
    ("Iteration 0", RESULTS / "iteration0_massachusetts_baseline", DATA / "iteration0" / "admissions.csv",
     DATA / "iteration0" / "test_scores.csv", "Massachusetts, tuned on one validation set"),
    ("Iteration 1", RESULTS / "iteration1", DATA / "admissions_iteration1.csv",
     DATA / "test_scores_iteration1.csv", "4 states, tuned on one validation set"),
    ("Iteration 2", RESULTS / "iteration2", DATA / "admissions_iteration2.csv",
     DATA / "test_scores_iteration2.csv", "4 states, 5-fold cross-validated tuning"),
    ("Iteration 3", RESULTS / "iteration3", DATA / "admissions_iteration3.csv",
     DATA / "test_scores_iteration3.csv", "8 states, 5-fold cross-validated tuning"),
]
NAMES = {
    "logistic_regression": "Logistic Regression",
    "decision_tree": "Decision Tree",
    "random_forest": "Random Forest",
    "svm_rbf": "SVM (RBF)",
    "gradient_boosting": "Gradient Boosting",
    "ann_pytorch": "ANN (PyTorch)",
}


def main() -> None:
    cohort_rows, metric_rows = [], []
    for label, folder, admissions_path, scores_path, description in ITERATIONS:
        if not (folder / "metrics_ci.csv").exists() or not admissions_path.exists():
            print(f"skipping {label}: results not found")
            continue
        adm = pl.read_csv(admissions_path)
        scores = pl.read_csv(scores_path)
        cohort_rows.append(
            {
                "iteration": label,
                "setup": description,
                "states": adm["state"].n_unique() if "state" in adm.columns else 1,
                "patients": adm["PATIENT"].n_unique(),
                "index_admissions": adm.height,
                "readmissions": int(adm["readmitted_30d"].sum()),
                "rate_percent": round(adm["readmitted_30d"].mean() * 100, 2),
                "test_admissions": scores.height,
                "test_readmissions": int(scores["y_true"].sum()),
            }
        )
        metrics = pl.read_csv(folder / "model_metrics.csv").join(
            pl.read_csv(folder / "metrics_ci.csv"), on="model"
        )
        for row in metrics.iter_rows(named=True):
            metric_rows.append({"iteration": label, **row})

    cohort = pl.DataFrame(cohort_rows)
    metrics = pl.DataFrame(metric_rows)
    metrics.write_csv(RESULTS / "iteration_comparison.csv")

    lines = [
        "| Iteration | Setup | States | Patients | Index admissions | Readmissions (rate) | Test admissions | Test readmissions |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in cohort.iter_rows(named=True):
        lines.append(
            f"| {r['iteration']} | {r['setup']} | {r['states']} | {r['patients']:,} | {r['index_admissions']:,} | "
            f"{r['readmissions']:,} ({r['rate_percent']}%) | {r['test_admissions']:,} | {r['test_readmissions']} |"
        )

    iterations = cohort["iteration"].to_list()
    for metric, title in [("roc_auc", "ROC-AUC"), ("pr_auc", "PR-AUC")]:
        lines += ["", f"**{title} on the test set (95% interval)**", "",
                  "| Model | " + " | ".join(iterations) + " |", "|---|" + "---|" * len(iterations)]
        for key, name in NAMES.items():
            cells = []
            for it in iterations:
                part = metrics.filter((pl.col("iteration") == it) & (pl.col("model") == key))
                if part.height:
                    r = part.row(0, named=True)
                    cells.append(f"{r[metric]:.3f} ({r[metric + '_lo']:.3f}-{r[metric + '_hi']:.3f})")
                else:
                    cells.append("")
            lines.append(f"| {name} | " + " | ".join(cells) + " |")

    text = "\n".join(lines) + "\n"
    (RESULTS / "iteration_comparison.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
