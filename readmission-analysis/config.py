"""Shared paths, seeds and split settings for the readmission analysis.

Raw Synthea data lives outside the repo (synthea-data/), so nothing large is
committed. Override the batch with the READMISSION_BATCHES environment variable,
for example READMISSION_BATCHES=output-v5.
"""

import os
from datetime import date
from pathlib import Path

# readmission-analysis/ -> document-parser/ -> learning/
HERE = Path(__file__).resolve().parent
SYNTHEA_DATA = Path(os.environ.get("SYNTHEA_DATA", HERE.parents[1] / "synthea-data"))

# Synthea batches to read, comma-separated. Default is Iteration 0 (Massachusetts only).
# Iteration 1 uses: READMISSION_BATCHES=output-v6,output-ca,output-tx,output-wa
BATCHES = os.environ.get("READMISSION_BATCHES", "output-v6").split(",")
STATE_OF_BATCH = {
    "output-v6": "Massachusetts",
    "output-ca": "California",
    "output-tx": "Texas",
    "output-wa": "Washington",
    "output-ga": "Georgia",
    "output-md": "Maryland",
    "output-ny": "New York",
    "output-fl": "Florida",
}


def csv_dir(batch: str) -> Path:
    return SYNTHEA_DATA / batch / "csv"

# Our own outputs.
# READMISSION_RUN names an iteration (for example "iteration1"). Empty means Iteration 0.
RUN = os.environ.get("READMISSION_RUN", "")
DATA_DIR = HERE / "data"  # admissions tables and test scores (not committed)
ADMISSIONS_PATH = DATA_DIR / (f"admissions_{RUN}.csv" if RUN else "admissions.csv")
SCORES_PATH = DATA_DIR / (f"test_scores_{RUN}.csv" if RUN else "test_scores.csv")
MODELS_DIR = HERE / "models" / RUN  # trained models (not committed)
RESULTS_DIR = HERE / "results" / RUN  # tables and figures used in the report (committed)

# Reproducibility: same value as the Synthea run (README in synthea-data).
SEED = 12345

# Label definition (report section 3.4).
READMISSION_WINDOW_DAYS = 30

# Planned stays (report section 3.4). In the 4,000-patient trial batch about 94% of
# 30-day "readmissions" were scheduled lung-cancer treatment cycles roughly every
# 28 days. These are treated as planned: not index admissions, and not counted as
# readmissions. Matched case-insensitively on the encounter's REASONDESCRIPTION.
PLANNED_REASON_PATTERN = r"(?i)carcinoma|malignant neoplasm|cancer"

# Synthea reference date (-r 20261129). Data ends here, so a discharge within
# 30 days of it cannot be observed for readmission and is excluded.
DATA_END_DATE = date(2026, 11, 29)

# Feature settings (report section 3.5).
TOP_N_CONDITIONS = 20      # most frequent active diseases, one 0/1 flag each
EMERGENCY_LOOKBACK_DAYS = 180

# Patient-level split: test share of patients, then a validation share of the
# remaining training patients (used for tuning only, never the test set).
TEST_SIZE = 0.20
VALIDATION_SIZE = 0.20


# Optuna (report section 3.6). Tuning uses the validation split only. Set the
# TRIAL_SCALE environment variable (for example 0.2) for a quick test run.
TRIAL_SCALE = float(os.environ.get("TRIAL_SCALE", "1"))
OPTUNA_TRIALS = {
    "decision_tree": 30,
    "random_forest": 12,
    "svm_rbf": 10,
    "gradient_boosting": 20,
    "ann_pytorch": 15,
}
# RBF SVM training cost grows steeply with rows, so it trains on all positives
# plus a random sample of negatives, up to this many rows.
SVM_MAX_TRAIN_ROWS = 6000
ANN_MAX_EPOCHS = 60
ANN_PATIENCE = 8
ANN_BATCH_SIZE = 512


def trials(model: str) -> int:
    return max(2, round(OPTUNA_TRIALS[model] * TRIAL_SCALE))


def ensure_dirs() -> None:
    """Create the output folders if they do not exist."""
    for path in (DATA_DIR, MODELS_DIR, RESULTS_DIR):
        path.mkdir(parents=True, exist_ok=True)
