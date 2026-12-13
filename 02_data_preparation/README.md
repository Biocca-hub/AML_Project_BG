## Data Preparation
**Objective:** reduce redundancy in the datasets, generate the benchmarking set and the 5 cross-validation folds, and collect all the information needed by the following steps in a single table.

### a. Input
The positive and negative datasets produced in step 01:

| Dataset | No. entries | Files |
| :---: | :---: | :---: |
| Positive | 2,953 | [pos.fasta](../01_data_collection/output/pos.fasta) <br> [eukarya_SP_pos.tsv](../01_data_collection/output/eukarya_SP_pos.tsv) |
| Negative | 20,974 | [neg.fasta](../01_data_collection/output/neg.fasta) <br> [eukarya_SP_neg.tsv](../01_data_collection/output/eukarya_SP_neg.tsv) |

### b. Clustering
Positive and negative sequences were clustered separately with [MMseqs2](https://github.com/soedinglab/MMseqs2) to remove redundancy, which could bias the classification methods. One representative sequence per cluster was retained.

Parameters:
- Minimum sequence identity: 30% (`--min-seq-id 0.3`)
- Coverage: 40% (`-c 0.4`)
- Coverage mode: 0 (`--cov-mode 0`)
- Cluster mode: 1, connected component (`--cluster-mode 1`)

Commands:
```bash
mmseqs easy-cluster ../01_data_collection/output/pos.fasta cluster-results-pos tmp --min-seq-id 0.3 -c 0.4 --cov-mode 0 --cluster-mode 1
mmseqs easy-cluster ../01_data_collection/output/neg.fasta cluster-results-neg tmp --min-seq-id 0.3 -c 0.4 --cov-mode 0 --cluster-mode 1
```

| Dataset | Input sequences | No. of clusters | Files |
| :---: | :---: | :---: | :---: |
| Positive | 2,953 | 1,100 | [cluster-results-pos_rep_seq.fasta](output/clustering/cluster-results-pos_rep_seq.fasta) <br> [cluster-results-pos_cluster.tsv](output/clustering/cluster-results-pos_cluster.tsv) |
| Negative | 20,974 | 9,082 | [cluster-results-neg_rep_seq.fasta](output/clustering/cluster-results-neg_rep_seq.fasta) <br> [cluster-results-neg_cluster.tsv](output/clustering/cluster-results-neg_cluster.tsv) |

`*_rep_seq.fasta` contains the representative sequences; `*_cluster.tsv` maps each sequence (second column) to the representative of its cluster (first column).

### c. Data Splitting and Cross-Validation
The representative sequences were randomly split with a fixed seed (`SEED = 42`), separately for positives and negatives, so that the positive/negative ratio is preserved in every subset:
- **20%** → benchmarking set (label `0`), used only for the final evaluation
- **80%** → training set, distributed into **5 folds** (labels `1`–`5`) for cross-validation

| Set / Fold | Negative | Positive | Total |
| :---: | :---: | :---: | :---: |
| Benchmarking | 1,816 | 220 | 2,036 |
| Fold 1 | 1,454 | 176 | 1,630 |
| Fold 2 | 1,453 | 176 | 1,629 |
| Fold 3 | 1,453 | 176 | 1,629 |
| Fold 4 | 1,453 | 176 | 1,629 |
| Fold 5 | 1,453 | 176 | 1,629 |
| **Total** | **9,082** | **1,100** | **10,182** |

### d. Output
All the information about the representative sequences was merged by UniProt ID into a single tab-separated file, [dataset.tsv](output/dataset.tsv), used as input by all the following steps. The split counts are saved in [split_summary.tsv](output/split_summary.tsv).

| Column | Description |
| :--- | :--- |
| `UniProt_ID` | UniProtKB accession |
| `Class` | 1 = positive (signal peptide), 0 = negative |
| `Fold` | 0 = benchmarking set, 1–5 = cross-validation fold |
| `Species` | Organism scientific name |
| `Kingdom` | Taxonomic group (second level of the UniProt lineage) |
| `Seq_Length` | Sequence length (residues) |
| `Cleavage` | Signal peptide end position (= SP length); 0 for negatives |
| `TM_Helix_90` | True if a helical transmembrane segment starts within the first 90 residues (negatives only; empty for positives) |
| `Sequence` | Full amino acid sequence |
| `Frag_90` | First 90 residues of the sequence (whole sequence if shorter); input for all classifiers |
| `SP_15` | 15-residue window around the cleavage site (13 residues upstream, 2 downstream); positives only, empty for negatives |

Notes on the data:
- 326 sequences are shorter than 90 residues (minimum length is 40); for these, the N-terminal 90-residue fragment used in the following steps corresponds to the whole sequence.
- 12 sequences contain non-standard amino acid symbols (e.g. `X`, `U`); these are handled explicitly in the following steps.

### e. Reproducibility
Clustering: run the MMseqs2 commands in section b.
Splitting and dataset creation: run the notebook [01_split_dataset.ipynb](scripts/01_split_dataset.ipynb) (Python 3, `pandas`).