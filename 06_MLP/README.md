## MLP on protein language model embeddings
**Objective:** classify proteins as signal peptide (SP)-carrying or not with a multilayer perceptron (MLP) trained on embeddings from the protein language model ESM Cambrian.

### a. Input
[dataset.tsv](../02_data_preparation/output/dataset.tsv): `Frag_90` (first 90 residues), `Class` and `Fold` of all 10,182 sequences.

### b. Embeddings
Per-residue embeddings of `Frag_90` were computed with **ESM Cambrian 300M** (`biohub/ESMC-300M`, Hugging Face `transformers`; last hidden layer, BOS/EOS tokens removed; Apple MPS backend) and saved as one `.pt` file per protein (90 × 960, fp16; not uploaded to GitHub, 1.7 GB). Each protein was then represented by the **mean over its residues** (mean pooling), giving a 960-dimensional vector.

Notebook: [05_ESMC_300_extraction.ipynb](scripts/05_ESMC_300_extraction.ipynb) → [esmc_mean_frag90.npy](output/esmc_mean_frag90.npy) (rows in the same order as [esmc_ids.tsv](output/esmc_ids.tsv) and `dataset.tsv`).

### c. Model
PyTorch Lightning MLP ([mlp_model.py](scripts/mlp_model.py)): fully connected hidden layers with activation and dropout, one output logit, `BCEWithLogitsLoss` with `pos_weight` = negatives/positives of the training set, AdamW (learning rate 1e-3, weight decay 1e-4), batch size 64. Training is monitored with the validation MCC (threshold 0.5): early stopping with a 10-epoch warmup and a patience of 20 epochs (maximum 300 epochs), and the weights of the best epoch are restored at the end of training.

### d. Grid search and cross-validation
Same 5-fold scheme as von Heijne and SVM: in round *r*, training = three folds, validation = fold *r* (early stopping and model selection), test = fold *r*+1. 48 configurations were evaluated in each round:

| Hyperparameter | Values |
| :--- | :--- |
| Input | raw embeddings; normalized (z-score per dimension, fitted on the training folds) |
| Hidden layers | [128], [256], [256, 64], [512, 128] |
| Activation | ReLU, sigmoid |
| Dropout | 0.1, 0.3, 0.5 |

The selected configuration (highest mean validation MCC over the 5 rounds) is **normalized input, one hidden layer of 128 units, sigmoid, dropout 0.5**.

| Metric (5 test folds, mean ± SD) | Value |
| :--- | :---: |
| Accuracy | 0.991 ± 0.002 |
| Precision | 0.948 ± 0.013 |
| Recall | 0.973 ± 0.007 |
| F1 score | 0.960 ± 0.009 |
| MCC | 0.955 ± 0.010 |

All 48 configurations reached a mean test MCC between 0.93 and 0.96: performance depends mainly on the representation rather than on the network hyperparameters. Normalization gave a small but consistent improvement (best configuration: MCC 0.955 normalized vs 0.949 raw).

![Raw vs normalized](output/mlp_raw_vs_normalized.png)

### e. Benchmarking
The selected configuration was trained on folds 1–4 with early stopping on fold 5 (normalization fitted on folds 1–4), with three random seeds, and evaluated on the benchmarking set (fold 0). The predictions used for the error analysis are the mean probability of the three runs (ensemble).

| Run | TP / FP / FN / TN | Precision | Recall | F1 | MCC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Seeds 42, 43, 44 (mean ± SD) | – | 0.955 ± 0.007 | 0.973 ± 0.000 | 0.964 ± 0.004 | **0.960 ± 0.004** |
| Ensemble (mean probability) | 214 / 10 / 6 / 1,806 | 0.955 | 0.973 | 0.964 | 0.960 |

![Training curves](output/mlp_training_curves.png)

### f. Output files
| Description | File |
| :--- | :--- |
| Mean-pooled embeddings and IDs | [esmc_mean_frag90.npy](output/esmc_mean_frag90.npy) <br> [esmc_ids.tsv](output/esmc_ids.tsv) |
| All CV runs (48 configurations × 5 rounds) | [mlp_cv_results.tsv](output/mlp_cv_results.tsv) |
| Mean validation/test MCC per configuration | [mlp_cv_summary.tsv](output/mlp_cv_summary.tsv) |
| Best raw and best normalized configuration | [mlp_raw_vs_normalized.tsv](output/mlp_raw_vs_normalized.tsv) |
| CV metrics of the selected configuration | [mlp_cv_selected.tsv](output/mlp_cv_selected.tsv) |
| Benchmarking results (3 seeds, mean, SD, ensemble) | [mlp_benchmark_results.tsv](output/mlp_benchmark_results.tsv) |
| Benchmarking predictions (ensemble) | [predictions_benchmark.tsv](output/predictions_benchmark.tsv) |
| Figures | [mlp_raw_vs_normalized.png](output/mlp_raw_vs_normalized.png) <br> [mlp_training_curves.png](output/mlp_training_curves.png) <br> [mlp_cm_benchmark.png](output/mlp_cm_benchmark.png) |
| Training log | [mlp_log.txt](output/mlp_log.txt) |

### g. Reproducibility
1. Embeddings: run [05_ESMC_300_extraction.ipynb](scripts/05_ESMC_300_extraction.ipynb).
2. Training: `python 06_train_mlp.py` from `06_MLP/scripts` (about 25 minutes on an Apple M1 Pro; see the main README for running it with `screen` and `caffeinate`).