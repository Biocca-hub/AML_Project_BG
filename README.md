# Prediction of Secretory Signal Peptides in Eukaryotic Proteins
### A comparison of a position-specific weight matrix, a feature-based SVM and an MLP on protein language model embeddings

Individual project for the course **Applied Machine Learning** (basic and advanced modules), MSc in Bioinformatics, Alma Mater Studiorum – University of Bologna.

**Author:** Bianca Gustini

---

## Abstract
Signal peptides (SPs) are short N-terminal sequences that direct proteins to the secretory pathway, and their *in silico* detection is an important step of protein functional annotation. This project builds a non-redundant dataset of eukaryotic proteins with experimentally validated SPs (positives) and of non-secretory proteins with experimentally determined subcellular localization (negatives) from UniProtKB, and compares three classifiers of increasing complexity on the same cross-validation folds and benchmarking set: (i) the statistical **von Heijne method**, based on a position-specific weight matrix of the cleavage-site region; (ii) a **Support Vector Machine** trained on hand-crafted physicochemical features; (iii) a **multilayer perceptron** trained on embeddings from the protein language model **ESM Cambrian**. The errors of the three methods are then analysed with respect to transmembrane helices, taxonomy and SP composition.

## Repository structure
Each folder contains a `README.md` describing methods and results, a `scripts/` folder and an `output/` folder.

| Folder | Content | Main script(s) |
| :--- | :--- | :--- |
| [00_Environment](00_Environment) | Python environment, package list and how to run long jobs | [requirements.txt](00_Environment/requirements.txt) |
| [01_data_collection](01_data_collection) | Retrieval of positive and negative datasets from UniProtKB (REST API) | [00_Dataset_collection.ipynb](01_data_collection/scripts/00_Dataset_collection.ipynb) |
| [02_data_preparation](02_data_preparation) | Redundancy reduction (MMseqs2), benchmarking set and 5 cross-validation folds, single dataset table (`dataset.tsv`) used by all the following steps | [01_split_dataset.ipynb](02_data_preparation/scripts/01_split_dataset.ipynb) |
| [03_exploratory_data_analysis](03_exploratory_data_analysis) | Taxonomy, sequence and SP length, amino acid composition, cleavage-site sequence logos | [02_Data_Analysis.ipynb](03_exploratory_data_analysis/scripts/02_Data_Analysis.ipynb) |
| [04_vonHeijne](04_vonHeijne) | von Heijne method: PSWM, threshold selection in cross-validation, benchmarking | [03_vonHeijne.ipynb](04_vonHeijne/scripts/03_vonHeijne.ipynb) |
| [05_SVM](05_SVM) | SVM on 39 hand-crafted features, Random Forest feature selection, cross-validation, benchmarking | [04_SVM.ipynb](05_SVM/scripts/04_SVM.ipynb) |
| [06_MLP](06_MLP) | ESM Cambrian 300M embeddings, MLP grid search (PyTorch Lightning), cross-validation, benchmarking | [05_ESMC_300_extraction.ipynb](06_MLP/scripts/05_ESMC_300_extraction.ipynb) <br> [06_train_mlp.py](06_MLP/scripts/06_train_mlp.py) <br> [mlp_model.py](06_MLP/scripts/mlp_model.py) |
| [07_final_evaluation](07_final_evaluation) | Comparison of the three methods and analysis of false positives and false negatives | [07_Performance_Comparison.ipynb](07_final_evaluation/scripts/07_Performance_Comparison.ipynb) |

## Workflow
```
UniProtKB ──► 01 data collection ──► 02 clustering + split ──► dataset.tsv
                                                                   │
                      ┌──────────────────┬─────────────────────────┼──────────────────┐
                      ▼                  ▼                         ▼                  ▼
            03 exploratory      04 von Heijne (PSWM)     05 SVM (39 features)   06 MLP (ESM C)
               analysis                  │                         │                  │
                                         └─────────────┬───────────┴──────────────────┘
                                                       ▼
                                   07 comparison and error analysis
```
All the classifiers use the same input region (first 90 residues), the same cross-validation scheme (round *r*: validation = fold *r*, test = fold *r*+1, training = remaining three folds) and the same benchmarking set, which is never used for model selection.

## How to reproduce
1. **Environment:** create the virtual environment as described in [00_Environment](00_Environment):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r 00_Environment/requirements.txt
   ```
2. **01 – Data collection:** the datasets used in this project were retrieved on 28/09/2026 and are already in `01_data_collection/output/`. To download them again, set `RUN_QUERY = True` in the notebook (later UniProtKB releases may give slightly different numbers).
3. **02 – Data preparation:** run the MMseqs2 commands in the [folder README](02_data_preparation/README.md), then the notebook.
4. **03 – Exploratory analysis:** run the notebook; sequence logos are generated with WebLogo 3 from the FASTA files in `output/`.
5. **04 – von Heijne** and **05 – SVM:** run the notebooks.
6. **06 – MLP:** run the embedding notebook (the per-residue embeddings, 1.7 GB, are not stored on GitHub and are regenerated here), then `python 06_train_mlp.py` from `06_MLP/scripts`.
7. **07 – Final evaluation:** run the notebook.

Notebooks are meant to be run from their own `scripts/` folder (paths are relative).