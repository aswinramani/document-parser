# readmission-analysis

Python analysis for the Hospital Readmission Prediction capstone (Track 2, Annexure-5B).
Predicts whether a patient is readmitted to hospital within 30 days of discharge.

Data is **synthetic** (Synthea v4.0.0). No real patient data is used or stored here.
The raw Synthea files live outside this repo in `../../capstone-data/` (see the README there for the exact generation command, seeds and jar checksum).

This folder is not part of the Rust workspace.

## Setup

```
cd readmission-analysis
uv venv .venv
uv pip install --python .venv/bin/python -r requirements-ml.txt
.venv/bin/python -c "import polars, sklearn, torch, optuna"
```

## Scripts (run in order)

| Script | What it does | Output |
|---|---|---|
| `01_build_admissions.py` | Polars: index admissions, 30-day label, features known at discharge | `data/admissions.csv` |
| `02_split_baseline.py` | Patient-level split, one-hot encoding, Logistic Regression baseline | `results/baseline_metrics.csv` |
| `03_train_models.py` | Decision Tree, Random Forest, SVM, PyTorch ANN, Optuna on the validation split | `models/`, `results/` |
| `04_evaluate.py` | Comparison table with 95% intervals (patients resampled), confusion matrices, ROC and PR curves, feature importance | `results/` |
| `05_diagnose.py` | Learning curves, feature-group ablation, error analysis, subgroup results, risk deciles | `results/` |
| `06_train_models_cv.py` | Like `03`, but tuned by 5-fold cross-validation grouped by patient, with thresholds from out-of-fold predictions | `results/<run>/` |
| `07_state_holdout.py` | Leave-one-state-out check | `results/<run>/state_holdout.csv` |
| `08_compare_iterations.py` | Side-by-side tables of the iterations | `results/iteration_comparison.md` |
| `09_calibration.py` | Are the scores probabilities? Platt and isotonic recalibration, out of fold by patient | `results/<run>/calibration_*.csv`, figure |

Set `CAPSTONE_RUN` (for example `iteration3`) and `CAPSTONE_BATCHES` to run an iteration; see the report's Annexure C. `03` includes Gradient Boosting from Iteration 3 onward.

`config.py` holds the paths, the seed (12345) and the split sizes. Use `CAPSTONE_BATCH=output-v5` to point at a different Synthea batch.

## Label (report section 3.4)

- Admission: inpatient encounters of one patient that touch or overlap are merged into one admission (Synthea splits some stays into several encounters).
- Index admission: a finished, unplanned admission.
- Readmission: the next **unplanned** admission 1 to 30 days after the index discharge.
- Planned stays: admissions whose reason matches `PLANNED_REASON_PATTERN` in `config.py` (cancer diagnoses). In the 4,000-patient trial batch, about 94% of naive readmissions were scheduled lung-cancer treatment cycles roughly every 28 days, so they are not counted as readmissions and are not index admissions.
- Excluded index admissions: death during the stay; discharge within 30 days of the end of the data (outcome not observable). Transfers cannot be identified in Synthea.
- Features use only information dated on or before the index discharge. Diseases are counted only if tagged `(disorder)` and active on the discharge date.

## What is committed

Only the scripts and `results/` (small tables and figures). `data/`, `models/` and the virtual environment are ignored.

## Relation to the parser

The model data comes from Synthea's CSV tables. The C-CDA to FHIR pipeline (`../src/`) is not used for the models here. Feeding the models from parser output is future scope.
