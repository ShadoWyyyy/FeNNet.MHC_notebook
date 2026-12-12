# Data rights and attribution

The actual MUNIS dataset V1 metadata was inspected, not inferred from the code
repository license or a generic repository default. It specifies **Creative
Commons Attribution 4.0 International**:

- Dataset: Jeremy Wohlwend et al. (2024), *Deep learning enhances the prediction
  of HLA class I presented CD8+ T cell epitopes in foreign pathogens*, Mendeley
  Data V1, [DOI 10.17632/5w2zg5jn27.1](https://data.mendeley.com/datasets/5w2zg5jn27/1).
- Actual metadata: <https://data.mendeley.com/public-api/datasets/5w2zg5jn27>
  (version=1 checked during this curation).
- Independent DOI metadata: <https://api.datacite.org/dois/10.17632/5w2zg5jn27.1>.
- License: <https://creativecommons.org/licenses/by/4.0/>.
- Related article: Wohlwend et al., *Nature Machine Intelligence* 7, 232-243
  (2025), <https://doi.org/10.1038/s42256-024-00971-y>.

Credit the dataset and its authors, link the license, identify modifications,
and do not imply endorsement. The dataset notice also warns that additional
permission can be required for content identified as belonging to third
parties. Software licensing alone is not used to assign data rights here.

## What is committed

`results/figure4b/archived_test_scores.csv.gz` contains original MUNIS allele/
label information and the author's archived model scores, with a zero-based
source-test-row index. It is a **lossless column projection**, not the original
MUNIS file: peptide/protein/flank fields and redundant derived columns were
omitted; no rows or score values were changed. This adaptation is identified
and shared with the dataset attribution and CC BY 4.0 notice above.

Small per-allele/run-level scientific metrics and normalized experiment
configurations are included. Private absolute paths were removed from the
published metadata; all scientific numbers were retained. Source and curated
hashes are distinguished in `provenance/SOURCE_PROVENANCE.csv`.

## What is not committed

Original train/test, the full fixed training/validation CSVs, balanced training
subsets, full prediction tables, clinical/patient data, cache directories and
all weights are excluded. The first group is reproducibly obtainable from
pinned public URLs/checksums and the original split algorithm, rather than
being duplicated in Git. No Git LFS upload or model Release is created here.

No blanket license is imposed on the pre-existing notebooks. Reused research
scripts retain their upstream Apache-2.0 terms (`scripts/LICENSE.upstream-Apache-2.0.txt`).
New orchestration/testing code in this new directory is provided under the
same Apache-2.0 terms. This statement does not relicense the dataset, model
weights, or historical notebooks outside this directory.
