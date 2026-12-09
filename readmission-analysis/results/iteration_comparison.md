| Iteration | Setup | States | Patients | Index admissions | Readmissions (rate) | Test admissions | Test readmissions |
|---|---|---|---|---|---|---|---|
| Iteration 0 | Massachusetts, tuned on one validation set | 1 | 16,308 | 27,324 | 368 (1.35%) | 5,393 | 80 |
| Iteration 1 | 4 states, tuned on one validation set | 4 | 46,061 | 78,028 | 971 (1.24%) | 15,669 | 191 |
| Iteration 2 | 4 states, 5-fold cross-validated tuning | 4 | 46,061 | 78,028 | 971 (1.24%) | 15,669 | 191 |
| Iteration 3 | 8 states, 5-fold cross-validated tuning | 8 | 89,027 | 152,855 | 1,936 (1.27%) | 30,644 | 388 |

**ROC-AUC on the test set (95% interval)**

| Model | Iteration 0 | Iteration 1 | Iteration 2 | Iteration 3 |
|---|---|---|---|---|
| Logistic Regression | 0.824 (0.777-0.867) | 0.816 (0.790-0.840) | 0.814 (0.788-0.839) | 0.809 (0.792-0.827) |
| Decision Tree | 0.757 (0.703-0.808) | 0.788 (0.748-0.824) | 0.766 (0.729-0.802) | 0.832 (0.810-0.852) |
| Random Forest | 0.829 (0.793-0.866) | 0.838 (0.814-0.861) | 0.835 (0.810-0.860) | 0.852 (0.837-0.869) |
| SVM (RBF) | 0.843 (0.801-0.885) | 0.834 (0.811-0.859) | 0.830 (0.805-0.859) | 0.828 (0.809-0.846) |
| Gradient Boosting |  |  |  | 0.857 (0.842-0.873) |
| ANN (PyTorch) | 0.782 (0.729-0.832) | 0.831 (0.809-0.854) | 0.818 (0.792-0.846) | 0.844 (0.828-0.860) |

**PR-AUC on the test set (95% interval)**

| Model | Iteration 0 | Iteration 1 | Iteration 2 | Iteration 3 |
|---|---|---|---|---|
| Logistic Regression | 0.060 (0.043-0.096) | 0.038 (0.032-0.047) | 0.037 (0.031-0.047) | 0.038 (0.033-0.047) |
| Decision Tree | 0.046 (0.032-0.067) | 0.052 (0.041-0.071) | 0.051 (0.039-0.070) | 0.057 (0.048-0.067) |
| Random Forest | 0.060 (0.042-0.095) | 0.049 (0.040-0.064) | 0.051 (0.041-0.066) | 0.065 (0.055-0.081) |
| SVM (RBF) | 0.067 (0.048-0.104) | 0.044 (0.036-0.057) | 0.045 (0.038-0.057) | 0.045 (0.039-0.052) |
| Gradient Boosting |  |  |  | 0.061 (0.052-0.074) |
| ANN (PyTorch) | 0.040 (0.030-0.058) | 0.042 (0.035-0.054) | 0.041 (0.033-0.052) | 0.057 (0.049-0.070) |
