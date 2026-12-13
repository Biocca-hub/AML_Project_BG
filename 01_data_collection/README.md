## Data Collection 
**Objective:** retrieve positive and negative datasets of eukaryotic proteins from UniProtKB.

### a. Selection criteria

**Positive dataset (secreted proteins with experimental SP evidence):**
  1. No fragments: Fragment: No (fragment:false)
  2. Select only eukaryotic proteins: Taxonomy [OC]: 2759 (taxonomy_id:2759)
  3. Filter-out sequences shorter than 40 residues: Sequence length: 40 to (length:[40 TO *])
  4. Filter-out unreviewed proteins: Reviewed: Yes (reviewed:true)
  5. Protein existence supported by experimental evidence: Protein Existence[PE]: Evidence at protein level (existence:1)
  6. Presence of experimentally validated signal peptide: Signal Peptide: * Evidence: Experimental (ft_signal_exp:*)
  7. Filter out proteins with SP shorter than 14 residues (custom filter, see below).

Final query: 
```bash
(existence:1) AND (length:[40 TO *]) AND (reviewed:true) AND (fragment:false) AND (taxonomy_id:2759) AND (ft_signal_exp:*)
```

 > Number of results (28/09/2026): **2,972**

**Negative dataset (Non-secretory proteins, with defined subcellular localization):**
  1. No fragments: Fragment: No (fragment:false)
  2. Only reviewed proteins: Reviewed: Yes (reviewed:true)
  3. Protein Existence supported by experimental evidence
  4. Only eukaryotic proteins: Taxonomy [OC]: 2759 (taxonomy_id:2759)
  5. Sequence length ≥ 40 residues: Sequence length: 40 to (length:[40 TO *])
  6. Exclude all proteins with any signal peptide: Signal Peptide: * Evidence: Any (NOT ft_signal:*)
  7. Experimentally localized to cytosol, nucleus, mitochondrion, plastid, peroxisome, or cell membrane: Subcellular location term: SL-0191/SL-0173/SL-0204/SL-0209/SL-0039 Evidence: Experimental

Final query: 
```bash
(existence:1) AND (length:[40 TO *]) AND (reviewed:true) AND (fragment:false) AND (taxonomy_id:2759) NOT (ft_signal:*) AND ((cc_scl_term_exp:SL-0091) OR (cc_scl_term_exp:SL-0191) OR (cc_scl_term_exp:SL-0173) OR (cc_scl_term_exp:SL-0204) OR (cc_scl_term_exp:SL-0209) OR (cc_scl_term_exp:SL-0039))
```

 > Number of results (28/09/2026): **20,974**

### b. Filtering the Positive Dataset
UniProtKB does not directly allow filtering signal peptides by length.

A custom Python script was implemented to:  
- Query UniProtKB via its REST API  
- Iterate through JSON results  
- Retain only proteins with signal peptides ≥ 14 residues  
- Export the final datasets in both `.tsv` and `.fasta` formats  
  
 > The final number of results in the positive dataset was: **2,953**

### c. Implementation Notes

- API & Pagination: handled via the UniProtKB REST API (https://rest.uniprot.org/uniprotkb/). Pagination is implemented using the Link header.
- Batch retrieval: results are retrieved in batches of 500 entries.
- Retry mechanism: requests.Session() with retry strategy ensures robustness against temporary server unavailability.
- Output files: both .tsv (structured metadata) and .fasta (protein sequences) files are generated for downstream analysis.
	
### d. Output files
  
  | Dataset | No. entries | Output files |
  | :---:  | :---:  | :---:  |
  | Positive  | 2,953  | [eukarya_SP_pos.tsv](output/eukarya_SP_pos.tsv) <br> [pos.fasta](output/pos.fasta) |
  | Negative  | 20,974  | [eukarya_SP_neg.tsv](output/eukarya_SP_neg.tsv) <br> [neg.fasta](output/neg.fasta) |

TSV columns (no header):
- Positive: UniProt accession, organism, kingdom, sequence length, SP end position (cleavage site)
- Negative: UniProt accession, organism, kingdom, sequence length, TM helix within the first 90 residues (True/False)

### e. Reproducibility
Run the notebook [00_Dataset_collection.ipynb](scripts/00_Dataset_collection.ipynb) (Python 3, `requests`, `pandas`).
The datasets were retrieved on 28/09/2026; re-running the queries on a later UniProtKB release may return slightly different numbers.


