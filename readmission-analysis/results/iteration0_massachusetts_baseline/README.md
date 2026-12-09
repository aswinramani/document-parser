# Iteration 0: Massachusetts baseline (frozen)

First complete, checked run of the pipeline. Kept unchanged as the reference point for later iterations; do not overwrite.

- **Data:** Synthea v4.0.0, Massachusetts only, 30,000 patients requested, 34,486 written (`capstone-data/output-v6`), seed 12345, reference date 2026-11-29.
- **Cohort:** 27,324 index admissions, 16,308 patients, 368 unplanned 30-day readmissions (1.3%). Planned stays (cancer-treatment cycles) excluded.
- **Split (patient level, seed 12345):** train 10,436 patients / 17,478 admissions / 228 readmissions; validation 2,610 / 4,453 / 60; test 3,262 / 5,393 / 80.
- **Models:** Logistic Regression (baseline), Decision Tree, Random Forest, RBF SVM, PyTorch ANN. Optuna on the validation split (PR-AUC objective), 30 / 12 / 10 / 15 trials. Threshold chosen on the validation set (maximum F1).
- **Results:** see `model_comparison.md` (95% bootstrap intervals over patients) and `metrics_ci.csv`.

## Findings that led to Iteration 1

1. The 95% intervals of all five models overlap; no model is clearly best (80 test readmissions).
2. The ANN scored 0.11 PR-AUC on the validation set and 0.04 on test (overfitting a 60-positive validation set).
3. Positives are concentrated in patients aged 50 or over (83%).
4. The cohort is one state (82% white), so race subgroups are too small to evaluate.
5. Admissions per year roughly double from 2017: older history may be incomplete.

Raw inputs for this run: `data/iteration0/` (gitignored): `admissions.csv`, `test_scores.csv`, `full_run.log`.
