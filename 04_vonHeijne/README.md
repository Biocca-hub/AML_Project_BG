## von Heijne Method for Signal Peptide Detection
**Objective:** classify proteins as signal peptide (SP)-carrying or not with a position-specific weight matrix (PSWM) describing the cleavage-site region (von Heijne, 1986).

### a. Input
[dataset.tsv](../02_data_preparation/output/dataset.tsv): `SP_15` windows (13 residues upstream and 2 downstream of the cleavage site) of the positive sequences to build the PSWM; `Frag_90` (first 90 residues) of all sequences to score them.

### b. PSWM
For each residue *k* and window position *j*, the probability was computed with a pseudocount of 1 and converted into a log-odds score against the UniProtKB/Swiss-Prot amino acid composition (ExPASy ProtScale):

M(k,j) = (1 + count(k,j)) / (N + 20)  W(k,j) = log₂( M(k,j) / b(k) )

where N is the number of training windows and b(k) the background frequency. Non-standard residues are not counted.

### c. Scoring
Each `Frag_90` is scanned with a 15-residue sliding window; the sequence score is the maximum window score. Non-standard residues contribute 0.

### d. Cross-validation
Five rounds; in round *r* the PSWM is built on three training folds, the threshold is the value that maximises the F1 score on the precision–recall curve of the validation fold (*r*), and performance is measured on the test fold (*r*+1; fold 1 after fold 5).

| Round | Validation fold | Test fold | Threshold | MCC |
| :---: | :---: | :---: | :---: | :---: |
| 1 | 1 | 2 | 8.921 | 0.721 |
| 2 | 2 | 3 | 9.363 | 0.652 |
| 3 | 3 | 4 | 10.159 | 0.594 |
| 4 | 4 | 5 | 8.663 | 0.684 |
| 5 | 5 | 1 | 8.247 | 0.667 |

| Metric | Mean ± SD |
| :--- | :---: |
| Accuracy | 0.933 ± 0.007 |
| Precision | 0.681 ± 0.036 |
| Recall | 0.724 ± 0.076 |
| F1 score | 0.699 ± 0.039 |
| MCC | 0.664 ± 0.042 |
| Threshold | 9.071 ± 0.654 |

### e. Benchmarking
Final PSWM built on all the training positives (folds 1–5); threshold = mean cross-validation threshold (9.071); evaluation on the benchmarking set (fold 0).

| Metric | Value |
| :--- | :---: |
| Accuracy | 0.935 |
| Precision | 0.685 |
| Recall | 0.741 |
| F1 score | 0.712 |
| MCC | 0.676 |
| TP / FP / FN / TN | 163 / 75 / 57 / 1,741 |

![PSWM](output/pswm_final.png)

### f. Output files
| Description | File |
| :--- | :--- |
| Per-round cross-validation results (threshold, confusion matrix, metrics) | [cv_results.tsv](output/cv_results.tsv) |
| Cross-validation mean ± SD | [cv_summary.tsv](output/cv_summary.tsv) |
| Benchmarking results | [benchmark_results.tsv](output/benchmark_results.tsv) |
| Benchmarking predictions (ID, class, score, prediction) | [predictions_benchmark.tsv](output/predictions_benchmark.tsv) |
| Final PSWM (table and heatmap) | [pswm_final.tsv](output/pswm_final.tsv) <br> [pswm_final.png](output/pswm_final.png) |
| Average PSWM over the CV rounds | [pswm_cv_average.png](output/pswm_cv_average.png) |
| Precision–recall curves on the validation folds (F1 at the selected threshold) | [pr_curves_cv.png](output/pr_curves_cv.png) |
| Confusion matrices (CV, sum of the 5 test folds; benchmarking) | [cm_cv.png](output/cm_cv.png) <br> [cm_benchmark.png](output/cm_benchmark.png) |

### g. Reproducibility
Run the notebook [03_vonHeijne.ipynb](scripts/03_vonHeijne.ipynb) (Python 3, `numpy`, `pandas`, `scikit-learn`, `matplotlib`, `seaborn`).