## Exploratory Data Analysis
**Objective:** characterise the positive and negative datasets and verify that the training/benchmarking split did not introduce biases.

### a. Input
[dataset.tsv](../02_data_preparation/output/dataset.tsv) from step 02 (10,182 representative sequences: 1,100 positives, 9,082 negatives; 8,146 training, 2,036 benchmarking).

### b. Analyses
- **Taxonomic distribution:** kingdom and species composition of training and benchmarking sets, for all sequences, positives and negatives. Minor kingdoms are grouped as *Other*; for species, the five most frequent are shown and the rest grouped as *Other*.
- **Sequence length:** positives vs negatives, and training vs benchmarking (all sequences, positives only, negatives only).
- **Signal peptide (SP) length:** training vs benchmarking positives.
- **Amino acid composition:** composition of the SPs in training and benchmarking sets compared with the UniProtKB/Swiss-Prot background (ExPASy ProtScale).
- **Sequence logos:** 15-residue windows around the cleavage site (13 residues upstream and 2 downstream),  generated with [WebLogo 3](https://weblogo.threeplusone.com/) (protein, units: bits, equiprobable background composition, colour scheme: chemistry). On the x-axis, positions −13 to −1 are the last 13 residues of the SP and positions 0 and 1 correspond to +1 and +2 (first two residues of the mature protein); cleavage occurs between −1 and 0.

Length distributions are shown as KDE, boxplot and histogram (probability) in a single figure.

### c. Main figures

**Sequence length: positives vs negatives**
![Sequence length](output/seq_length_pos_vs_neg.png)

**Signal peptide length: training vs benchmarking**
![SP length](output/sp_length_train_vs_bench.png)

**SP amino acid composition vs Swiss-Prot**
![Residue composition](output/residue_composition.png)

**Cleavage-site logo (training set)**
![Logo training](output/logo_training.png)

### d. All output files

| Description | Dataset | File(s) |
| :--- | :--- | :--- |
| Kingdom distribution (pie and bar) | Training / Benchmarking (all, positives, negatives) | [kingdom_training.png](output/kingdom_training.png) <br> [kingdom_positive_training.png](output/kingdom_positive_training.png) <br> [kingdom_negative_training.png](output/kingdom_negative_training.png) <br> [kingdom_benchmarking.png](output/kingdom_benchmarking.png) <br> [kingdom_positive_benchmarking.png](output/kingdom_positive_benchmarking.png) <br> [kingdom_negative_benchmarking.png](output/kingdom_negative_benchmarking.png) |
| Species distribution, top 5 + Other (pie and bar) | Training / Benchmarking (all, positives, negatives) | [species_training.png](output/species_training.png) <br> [species_positive_training.png](output/species_positive_training.png) <br> [species_negative_training.png](output/species_negative_training.png) <br> [species_benchmarking.png](output/species_benchmarking.png) <br> [species_positive_benchmarking.png](output/species_positive_benchmarking.png) <br> [species_negative_benchmarking.png](output/species_negative_benchmarking.png) |
| Sequence length (KDE, boxplot, histogram) | Positives vs negatives; training vs benchmarking (all, positives, negatives) | [seq_length_pos_vs_neg.png](output/seq_length_pos_vs_neg.png) <br> [seq_length_train_vs_bench.png](output/seq_length_train_vs_bench.png) <br> [seq_length_pos_train_vs_bench.png](output/seq_length_pos_train_vs_bench.png) <br> [seq_length_neg_train_vs_bench.png](output/seq_length_neg_train_vs_bench.png) |
| SP length (KDE, boxplot, histogram) | Positives, training vs benchmarking | [sp_length_train_vs_bench.png](output/sp_length_train_vs_bench.png) |
| Amino acid composition (bar) | SPs (training, benchmarking) vs Swiss-Prot | [residue_composition.png](output/residue_composition.png) |
| Cleavage-site windows (FASTA, WebLogo input) | Positives, training / benchmarking | [logo_windows_training.fasta](output/logo_windows_training.fasta) <br> [logo_windows_benchmarking.fasta](output/logo_windows_benchmarking.fasta) |
| Cleavage-site sequence logos | Positives, training / benchmarking | [logo_training.png](output/logo_training.png) <br> [logo_benchmarking.png](output/logo_benchmarking.png) |

### e. Major conclusions
- **Taxonomy:** Metazoa is the most represented kingdom (55%), followed by Fungi (26%) and Viridiplantae (17%), with almost identical proportions in the training and benchmarking sets. Positives are more Metazoa-rich than negatives (79% vs 53%), and *Homo sapiens* is the most frequent species in both classes.
- **Sequence length:** positive proteins tend to be shorter than negatives (median ≈ 270 vs ≈ 425 residues); training and benchmarking sets have overlapping distributions within each class, so the split introduced no length bias. Length alone cannot separate the two classes.
- **SP length:** median 22 residues in both training and benchmarking sets (range 14–83), consistent with canonical SPs.
- **Residue composition:** SPs are strongly enriched in hydrophobic residues, in particular Leu (≈ 22% vs 9.6% in Swiss-Prot, more than 2-fold) and Ala (≈ 14% vs 8.3%), and depleted in charged residues (Asp, Glu, Lys). Met is also enriched, mainly because the initiator methionine is part of every SP. Training and benchmarking compositions are nearly identical.
- **Cleavage site:** small residues dominate positions −1 (Ala 51%, Gly 20%, Ser 12%) and −3 (Ala 29%, Val 22%, Ser 13%), in agreement with the (−3, −1) rule and the A-X-A motif; the logos show the hydrophobic core upstream of the cleavage site, with no appreciable differences between training and benchmarking sets.

### f. Reproducibility
Run the notebook [02_Data_Analysis.ipynb](scripts/02_Data_Analysis.ipynb) (Python 3, `pandas`, `matplotlib`, `seaborn`). The sequence logos were generated by uploading the two FASTA files to WebLogo 3 with the settings listed in section b.