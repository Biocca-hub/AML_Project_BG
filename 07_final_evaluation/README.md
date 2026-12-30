## Comparison of the three methods and error analysis
**Objective:** compare von Heijne (PSWM), SVM (hand-crafted features) and MLP (ESM Cambrian embeddings) on the same cross-validation folds and benchmarking set, and characterize their false positives (FP) and false negatives (FN).

### a. Input
The benchmarking predictions of the three methods, merged by UniProt accession into a single table:

| Method | File |
| :--- | :--- |
| von Heijne | [predictions_benchmark.tsv](../04_vonHeijne/output/predictions_benchmark.tsv) |
| SVM | [predictions_benchmark.tsv](../05_SVM/output/predictions_benchmark.tsv) |
| MLP | [predictions_benchmark.tsv](../06_MLP/output/predictions_benchmark.tsv) |

The merge is checked with assertions on the UniProt IDs and classes, and the resulting [benchmark_predictions_all.tsv](output/benchmark_predictions_all.tsv) (2,036 rows: ID, class, vH score and prediction, SVM prediction, MLP probability and prediction) is the input of every analysis below. Metadata (species, kingdom, sequence length, transmembrane helix, cleavage position) are taken from [dataset.tsv](../02_data_preparation/output/dataset.tsv).

### b. Performance comparison
Cross-validation (mean ± SD over the five rounds):

| | von Heijne | SVM | MLP (ESM C) |
| :--- | :---: | :---: | :---: |
| Accuracy | 0.933 ± 0.007 | 0.968 ± 0.002 | 0.991 ± 0.002 |
| Precision | 0.681 ± 0.036 | 0.861 ± 0.012 | 0.948 ± 0.013 |
| Recall | 0.724 ± 0.076 | 0.836 ± 0.030 | 0.973 ± 0.007 |
| F1 score | 0.699 ± 0.039 | 0.848 ± 0.011 | 0.960 ± 0.009 |
| MCC | 0.664 ± 0.042 | 0.831 ± 0.012 | **0.955 ± 0.010** |

Benchmarking set (1,816 negatives, 220 positives):

| | von Heijne | SVM | MLP (ESM C) |
| :--- | :---: | :---: | :---: |
| TP / FP / FN / TN | 163 / 75 / 57 / 1,741 | 189 / 30 / 31 / 1,786 | 214 / 10 / 6 / 1,806 |
| Accuracy | 0.935 | 0.970 | 0.992 |
| Precision | 0.685 | 0.863 | 0.955 |
| Recall | 0.741 | 0.859 | 0.973 |
| F1 score | 0.712 | 0.861 | 0.964 |
| MCC | 0.676 | 0.844 | **0.960** |

All three methods score slightly higher on the benchmarking set than in cross-validation, consistently with the larger training set used for the final models.

![Benchmarking comparison](output/comparison_benchmark.png)

### c. False positives and transmembrane helices
135 of the 1,816 negatives carry a helical transmembrane segment starting within the first 90 residues.

| FPR | All negatives | With TM helix | Ratio |
| :--- | :---: | :---: | :---: |
| von Heijne | 0.041 | 0.185 | 4.5 |
| SVM | 0.017 | 0.044 | 2.7 |
| MLP (ESM C) | 0.006 | 0.015 | 2.7 |

Transmembrane helices are the main source of false positives for all three methods, since they share the compositional signature of the hydrophobic core of an SP. vH is the most affected, as a hydrophobic window is its only discriminative signal.

### d. Errors by kingdom
The benchmarking set is dominated by Metazoa (954 negatives, 181 positives), followed by Fungi (506 / 24), Viridiplantae (321 / 13) and other kingdoms (35 / 2).

The SVM missed 9 of the 24 fungal SPs (FNR = 0.375) against 21 of 181 in Metazoa (FNR = 0.116), while the MLP missed one fungal sequence (FNR = 0.042). The hand-crafted features generalize less well outside the dominant taxonomic group, whereas vH has a uniform FNR across kingdoms (0.265, 0.250 and 0.154). The number of fungal positives is small, so the comparison is indicative.

![Errors by kingdom](output/errors_by_kingdom.png)

### e. False negatives: SP length and composition
SP length does not explain the false negatives: the median is 22 residues for the true positives of all three methods, and 21, 22 and 22.5 for the false negatives of vH, SVM and MLP.

Composition does, as the difference in percentage points between false negatives and true positives (computed over the full signal peptide) shows: for vH, alanine −7.8 and leucine −4.5 against isoleucine +5.6, i.e. the residues dominating the PSWM consensus are replaced by an equally hydrophobic but rarer one. The SVM shows the same direction with a smaller magnitude (leucine −4.0, valine −2.6, arginine +2.7). The six false negatives of the MLP are too few to interpret.

![SP composition](output/sp_composition_fn_minus_tp.png)

The 15-residue cleavage-site windows of the false negatives are exported as FASTA for sequence-logo analysis.

### f. Overlap of the errors between methods

| | False negatives | False positives |
| :--- | :---: | :---: |
| vH only | 42 | 65 |
| SVM only | 18 | 20 |
| MLP only | 0 | 4 |
| vH + SVM | 9 | 7 |
| vH + MLP | 2 | 3 |
| SVM + MLP | 0 | 3 |
| All three | 4 | 0 |

The MLP has no exclusive false negative: every positive it misses is missed by at least one other method, and four of its six by all three. Its false positives, in contrast, are mostly its own. The errors of the MLP are confident rather than borderline — all six false negatives have a probability below 0.03, and 6 of the 10 false positives above 0.88 — and are listed one by one in [mlp_errors.tsv](output/mlp_errors.tsv).

### g. Output files
| Description | File |
| :--- | :--- |
| Merged benchmarking predictions | [benchmark_predictions_all.tsv](output/benchmark_predictions_all.tsv) |
| Cross-validation comparison | [comparison_cv.tsv](output/comparison_cv.tsv) |
| Benchmarking comparison | [comparison_benchmark.tsv](output/comparison_benchmark.tsv) |
| False positive rates and transmembrane helices | [fpr_transmembrane.tsv](output/fpr_transmembrane.tsv) |
| Errors by kingdom | [errors_by_kingdom.tsv](output/errors_by_kingdom.tsv) |
| SP composition, FN minus TP | [sp_composition_fn_minus_tp.tsv](output/sp_composition_fn_minus_tp.tsv) |
| Overlap of the errors | [error_overlap.tsv](output/error_overlap.tsv) |
| MLP errors, one row per protein | [mlp_errors.tsv](output/mlp_errors.tsv) |
| Cleavage-site windows of the false negatives | [fn_windows_VH.fasta](output/fn_windows_VH.fasta) <br> [fn_windows_SVM.fasta](output/fn_windows_SVM.fasta) <br> [fn_windows_MLP.fasta](output/fn_windows_MLP.fasta) |
| Figures | [comparison_benchmark.png](output/comparison_benchmark.png) <br> [errors_by_kingdom.png](output/errors_by_kingdom.png) <br> [sp_composition_fn_minus_tp.png](output/sp_composition_fn_minus_tp.png) <br> [sp_length_tp_vs_fn.png](output/sp_length_tp_vs_fn.png) |

### h. Reproducibility
Run [07_Performance_Comparison.ipynb](scripts/07_Performance_Comparison.ipynb) after notebooks 04, 05 and 06, which produce the three prediction files used as input.