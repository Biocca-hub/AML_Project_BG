## Support Vector Machine (SVM)
**Objective:** classify proteins as signal peptide (SP)-carrying or not with an RBF-kernel SVM trained on sequence-derived physicochemical features.

### a. Input
[dataset.tsv](../02_data_preparation/output/dataset.tsv): `Frag_90` (first 90 residues), `Class` and `Fold` of all sequences.

### b. Features
39 features were extracted from the N-terminal region of each sequence (scales from [ExPASy ProtScale](https://web.expasy.org/protscale/)). Window profiles are computed with padding at both ends; for each profile the mean, the maximum and the position of the maximum are used.

| Features | Scale | Region | Window | n |
| :--- | :--- | :---: | :---: | :---: |
| Amino acid composition | – | 1–40 | – | 20 |
| Hydrophobicity | Kyte–Doolittle | 1–40 | 6 | 3 |
| Aliphatic index | Ikai | 1–40 | 6 | 3 |
| Transmembrane helix propensity (weighted window) | ProtScale TM tendency | 1–80 | 7 | 3 |
| α-helix propensity (weighted window) | Chou–Fasman | 1–40 | 9 | 3 |
| β-sheet propensity (weighted window) | Chou–Fasman | 1–40 | 9 | 3 |
| Charge (max, position of max, min, position of min) | K, R = +1; H = +0.5; D, E = −1 | 1–20 | 3 | 4 |

All features are standardised (`StandardScaler`, fitted on the training data only).

### c. Model selection and cross-validation
Same 5-fold scheme as the von Heijne method: in round *r*, validation = fold *r*, test = fold *r*+1 (fold 1 after fold 5), training = remaining three folds. Two models are built in each round:
- **All features:** grid search over C ∈ {0.1, 1, 10, 100} and γ ∈ {scale, 0.01, 0.1, 1} maximising the validation MCC.
- **Selected features:** features ranked by Gini importance of a Random Forest (400 trees, balanced class weights) trained on the training folds; the number *k* of top features maximising the validation MCC is selected (with the hyperparameters of the first model), followed by a second grid search on the selected features.

| Round | All features: C, γ | All: test MCC | Selected: n, C, γ | Selected: test MCC |
| :---: | :---: | :---: | :---: | :---: |
| 1 | 10, 0.01 | 0.831 | 38, 10, 0.01 | 0.820 |
| 2 | 10, 0.01 | 0.837 | 32, 10, scale | 0.842 |
| 3 | 1, scale | 0.849 | 24, 1, scale | 0.831 |
| 4 | 10, 0.01 | 0.813 | 26, 10, 0.01 | 0.842 |
| 5 | 1, scale | 0.823 | 36, 1, scale | 0.812 |

| Metric (mean ± SD) | All features | Selected features |
| :--- | :---: | :---: |
| Accuracy | 0.968 ± 0.002 | 0.968 ± 0.002 |
| Precision | 0.861 ± 0.012 | 0.870 ± 0.017 |
| Recall | 0.836 ± 0.030 | 0.825 ± 0.027 |
| F1 score | 0.848 ± 0.011 | 0.847 ± 0.011 |
| MCC | 0.831 ± 0.012 | 0.829 ± 0.012 |

The two models perform equivalently; the **all-features model** (highest mean CV MCC) was chosen as the final SVM.

### d. Benchmarking
Hyperparameters and feature subset were selected with training on folds 1–4 and validation on fold 5; the models were then retrained on all the training data (folds 1–5) and evaluated on the benchmarking set (fold 0).

| Model | n features | C, γ | TP / FP / FN / TN | Accuracy | Precision | Recall | F1 | MCC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **All features (final)** | 39 | 1, scale | 189 / 30 / 31 / 1,786 | 0.970 | 0.863 | 0.859 | 0.861 | **0.844** |
| Selected features | 30 | 1, scale | 191 / 32 / 29 / 1,784 | 0.970 | 0.857 | 0.868 | 0.862 | 0.846 |

The final model was fixed on the basis of cross-validation; the benchmarking set was not used for model selection.

![Gini importance](output/gini_top20_benchmark.png)

The most informative features are related to hydrophobicity (maximum and mean), aliphatic index and transmembrane propensity, reflecting the hydrophobic H-region of signal peptides. The validation MCC reaches a plateau at about 15–16 features.

### e. Output files
| Description | File |
| :--- | :--- |
| Feature matrix (ID, class, fold, 39 features) | [features.tsv](output/features.tsv) |
| Per-round CV results (both models) | [cv_results.tsv](output/cv_results.tsv) |
| CV mean ± SD | [cv_summary.tsv](output/cv_summary.tsv) |
| Random Forest feature ranking per CV round | `output/gini_ranking_round1-5.tsv` |
| Benchmarking results (both models) | [benchmark_results.tsv](output/benchmark_results.tsv) |
| Benchmarking predictions of the final model | [predictions_benchmark.tsv](output/predictions_benchmark.tsv) |
| Selected features (benchmarking run) | [selected_features_benchmark.tsv](output/selected_features_benchmark.tsv) |
| Gini importance (top 20) and validation MCC vs number of features | [gini_top20_benchmark.png](output/gini_top20_benchmark.png) <br> [mcc_vs_k_benchmark.png](output/mcc_vs_k_benchmark.png) |
| Confusion matrices (CV sum of the 5 test folds; benchmarking) | [cm_cv.png](output/cm_cv.png) <br> [cm_benchmark.png](output/cm_benchmark.png) |

### f. Reproducibility
Run the notebook [04_SVM.ipynb](scripts/04_SVM.ipynb) (Python 3, `numpy`, `pandas`, `scikit-learn`, `matplotlib`, `seaborn`).