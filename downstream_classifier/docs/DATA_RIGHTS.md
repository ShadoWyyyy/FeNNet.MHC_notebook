# Dataset citation and licenses

## MUNIS benchmark

Wohlwend, J. et al. (2024). *Deep learning enhances the prediction of HLA class I presented CD8+ T cell epitopes in foreign pathogens*. Mendeley Data, V1. [doi:10.17632/5w2zg5jn27.1](https://data.mendeley.com/datasets/5w2zg5jn27/1).

Related article: Wohlwend, J. et al. *Nature Machine Intelligence* **7**, 232–243 (2025). [doi:10.1038/s42256-024-00971-y](https://doi.org/10.1038/s42256-024-00971-y).

The [dataset metadata](../data/munis_v1_sources.json) specifies [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Credit the authors, link to the license and indicate any changes. Attribution should not imply endorsement. Material identified as belonging to third parties may require additional permission.

## Derived test scores

The [test score table](../results/munis/archived_test_scores.csv.gz) combines the MUNIS test alleles and labels with FennOmix-MHC predictions. It retains all 250,296 rows in their original order and omits peptide, protein and flank sequences. The MUNIS data are attributed as above under CC BY 4.0.

| Column | Meaning |
| --- | --- |
| `source_test_row_index` | Zero-based position in MUNIS V1 `el_test.csv`, excluding the header |
| `mhc` | HLA allele as reported in the benchmark |
| `label` | Binary test label |
| `classifier_probability` | Predicted probability from the selected classifier checkpoint |

To recover sequence context, join the table to the [original test file](../data/munis_v1_sources.json) by row position before sorting or filtering.

## Code

The scripts and tests in `downstream_classifier/` use the [Apache License 2.0](../LICENSE). The license applies to this code separately from the data, model weights and notebooks elsewhere in the repository.
