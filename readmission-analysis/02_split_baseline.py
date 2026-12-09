"""Patient-level split and the Logistic Regression baseline.

Writes results/split_summary.csv and results/baseline_metrics.csv.
"""

import polars as pl
from sklearn.linear_model import LogisticRegression

import common
import config


def main() -> None:
    config.ensure_dirs()
    ds = common.build_dataset()

    summary = common.split_summary(ds)
    summary.write_csv(config.RESULTS_DIR / "split_summary.csv")
    print(f"Features: {len(ds.feature_names)}")
    print(summary)

    model = LogisticRegression(class_weight="balanced", max_iter=2000, random_state=config.SEED)
    model.fit(ds.X["train"], ds.y["train"])

    val_scores = model.predict_proba(ds.X["val"])[:, 1]
    threshold = common.choose_threshold(ds.y["val"], val_scores)

    test_scores = model.predict_proba(ds.X["test"])[:, 1]
    metrics = {"model": "logistic_regression", **common.evaluate(ds.y["test"], test_scores, threshold)}
    pl.DataFrame([metrics]).write_csv(config.RESULTS_DIR / "baseline_metrics.csv")
    print("Baseline on the test set (threshold chosen on the validation set):")
    print(pl.DataFrame([metrics]))


if __name__ == "__main__":
    main()
