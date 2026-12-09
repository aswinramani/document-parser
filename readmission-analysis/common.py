"""Shared by the modeling scripts: data loading, patient-level split, features, metrics.

All five models use exactly the same split, features and threshold rule, so the
comparison is fair.
"""

from dataclasses import dataclass

import numpy as np
import polars as pl
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

import config

# Continuous columns that get scaled (fitted on training patients only).
NUMERIC = [
    "age_at_admission",
    "length_of_stay_days",
    "prior_admissions_log",
    "days_since_last_discharge",
    "ed_visits_prior_180d",
    "active_condition_count",
]
CATEGORICAL = ["GENDER", "RACE", "ETHNICITY"]
LABEL = "readmitted_30d"


def load_admissions() -> pl.DataFrame:
    return pl.read_csv(config.ADMISSIONS_PATH, try_parse_dates=True)


def assign_splits(df: pl.DataFrame) -> pl.DataFrame:
    """Add a `split` column (train / val / test). Split is by patient, never by row.

    A patient's admissions all land in the same split. Patients are stratified on
    "has at least one readmission" so every split contains positives.
    """
    # Sorted so the same seed always gives the same split (group_by order is not fixed).
    patients = df.group_by("PATIENT").agg(pl.col(LABEL).max().alias("has_positive")).sort("PATIENT")
    ids = patients["PATIENT"].to_numpy()
    strat = patients["has_positive"].to_numpy()

    train_val_ids, test_ids = train_test_split(
        ids, test_size=config.TEST_SIZE, stratify=strat, random_state=config.SEED
    )
    strat_by_id = dict(zip(ids, strat))
    train_ids, val_ids = train_test_split(
        train_val_ids,
        test_size=config.VALIDATION_SIZE,
        stratify=[strat_by_id[i] for i in train_val_ids],
        random_state=config.SEED,
    )
    mapping = pl.DataFrame(
        {
            "PATIENT": np.concatenate([train_ids, val_ids, test_ids]),
            "split": ["train"] * len(train_ids) + ["val"] * len(val_ids) + ["test"] * len(test_ids),
        }
    )
    return df.join(mapping, on="PATIENT", how="left")


@dataclass
class Dataset:
    X: dict  # split name -> float32 feature matrix
    y: dict  # split name -> 0/1 labels
    patients: dict  # split name -> patient ids (for the leakage check)
    feature_names: list


def build_dataset() -> Dataset:
    """Load admissions, split by patient, build the numeric feature matrix."""
    df = assign_splits(load_admissions()).with_columns(
        prior_admissions_log=(pl.col("prior_admissions") + 1).log()
    )
    train_median = df.filter(pl.col("split") == "train")["days_since_last_discharge"].median()
    df = df.with_columns(
        first_admission=pl.col("days_since_last_discharge").is_null().cast(pl.Int8),
        days_since_last_discharge=pl.col("days_since_last_discharge").fill_null(train_median),
    )
    df = df.to_dummies(columns=CATEGORICAL)

    flags = [c for c in df.columns if c.startswith("cond_")]
    dummies = [c for c in df.columns if any(c.startswith(f"{k}_") for k in CATEGORICAL)]
    feature_names = NUMERIC + ["first_admission"] + flags + dummies

    matrix = df.select(feature_names).to_numpy().astype(np.float32)
    split = df["split"].to_numpy()
    y_all = df[LABEL].to_numpy()
    patient_all = df["PATIENT"].to_numpy()

    # Scale only the continuous columns, using training rows only.
    n_numeric = len(NUMERIC)
    scaler = StandardScaler().fit(matrix[split == "train", :n_numeric])
    matrix[:, :n_numeric] = scaler.transform(matrix[:, :n_numeric])

    names = ("train", "val", "test")
    return Dataset(
        X={s: matrix[split == s] for s in names},
        y={s: y_all[split == s] for s in names},
        patients={s: patient_all[split == s] for s in names},
        feature_names=feature_names,
    )


def feature_matrix(df: pl.DataFrame, fit_mask: np.ndarray):
    """Model inputs for any rows; the fill value and scaling are fitted on `fit_mask` rows only.

    Same transformations as build_dataset (log of prior admissions, a first-admission
    flag, one-hot categories, scaling of the continuous columns).
    """
    df = df.with_columns(prior_admissions_log=(pl.col("prior_admissions") + 1).log())
    median = df.filter(pl.Series(fit_mask))["days_since_last_discharge"].median()
    df = df.with_columns(
        first_admission=pl.col("days_since_last_discharge").is_null().cast(pl.Int8),
        days_since_last_discharge=pl.col("days_since_last_discharge").fill_null(median),
    ).to_dummies(columns=CATEGORICAL)
    flags = [c for c in df.columns if c.startswith("cond_")]
    dummies = [c for c in df.columns if any(c.startswith(f"{k}_") for k in CATEGORICAL)]
    feature_names = NUMERIC + ["first_admission"] + flags + dummies
    matrix = df.select(feature_names).to_numpy().astype(np.float32)
    n_numeric = len(NUMERIC)
    scaler = StandardScaler().fit(matrix[fit_mask, :n_numeric])
    matrix[:, :n_numeric] = scaler.transform(matrix[:, :n_numeric])
    return matrix, feature_names


def split_summary(ds: Dataset) -> pl.DataFrame:
    """Patients, admissions and positives per split (also checks the split is by patient)."""
    train, val, test = (set(ds.patients[s]) for s in ("train", "val", "test"))
    assert not (train & val) and not (train & test) and not (val & test), "patient in two splits"
    rows = []
    for s in ("train", "val", "test"):
        rows.append(
            {
                "split": s,
                "patients": len(set(ds.patients[s])),
                "admissions": len(ds.y[s]),
                "readmissions": int(ds.y[s].sum()),
                "rate": round(float(ds.y[s].mean()), 4),
            }
        )
    return pl.DataFrame(rows)


def choose_threshold(y_true, scores) -> float:
    """Decision threshold that maximises F1 on the validation set (never the test set)."""
    precision, recall, thresholds = precision_recall_curve(y_true, scores)
    f1 = 2 * precision * recall / np.clip(precision + recall, 1e-12, None)
    return float(thresholds[np.argmax(f1[:-1])])


def evaluate(y_true, scores, threshold: float) -> dict:
    """Metrics for one model. ROC-AUC and PR-AUC use the scores; the rest use the threshold."""
    predicted = (scores >= threshold).astype(int)
    return {
        "threshold": round(threshold, 4),
        "precision": round(precision_score(y_true, predicted, zero_division=0), 4),
        "recall": round(recall_score(y_true, predicted, zero_division=0), 4),
        "f1": round(f1_score(y_true, predicted, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_true, scores), 4),
        "pr_auc": round(average_precision_score(y_true, scores), 4),
    }
