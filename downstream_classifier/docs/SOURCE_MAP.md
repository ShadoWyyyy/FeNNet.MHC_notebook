# Source map: old notebooks, experiment orchestration and package APIs

## Existing notebook repository

The default branch inspected at the start was `master`, commit
`ee14ca9c35fe87be9342716847a7ca0ebc78edf1`. Its four existing commits and all
notebooks are retained. The only change to the old README is an appended
closing code fence and a link to this new material; no old scientific text or
notebook cells are rewritten.

The existing `7-1` through `7-6` notebooks contain earlier SystemHc/allele-
specific split/fine-tuning and analysis workflows using the older `fennet_mhc`
module. They are not relabeled as the later MUNIS downstream binary-classifier
experiments. Likewise, encoder-pretraining notebooks elsewhere in this repo
are not claimed to be newly integrated standalone package training entrypoints.

## Paper experiment evidence

- Figure 4b: the archived `recheck_pretrained_full` configuration, April 8,
  2026 five-epoch training log, test metrics, 24 per-allele results and the
  original complete test prediction table.
- Figure 4d: the original balanced runner, supported-allele/capped-class sampler,
  fixed-validation exporter, sklearn evaluator and aggregate script; 18
  archived `pretrained|scratch_n{10|100|1000}_seed{1|2|3}` run configurations
  and metrics. The source set was corroborated by the December server export
  and Phase 1-3 source/checkpoint audits.
- Source hashes in `provenance/SOURCE_PROVENANCE.csv` distinguish the verified
  source snapshot from the curated file, and identify path-only metadata
  normalization and the small engineering changes below.

No synthetic notebook, invented experiment record, new accuracy result or
substitute checkpoint was created. Tiny synthetic rows exist only in tests.
All public per-example scores come from the complete archived best-model
prediction file; the projection's parent file hash is in DATA_MANIFEST.csv.

## Compatible formal package dependency

The exact pinned dependency is FennOmix/FennOmix.MHC commit
`a5323dbb6dd632d15feac112d32d29cb852bf080` (software PR #91). Training is
implemented in `binding_classifier.py`, exposed by `pipeline_api.py` and
`cli.py`. These formal package files are **not copied or changed** here.
No change to default distance/rank prediction is made by these experiment
wrappers. The pin records verified present-day compatibility, not an unknown
historical training Git commit.

Reused research scripts are sourced from the pinned package repository's
`research/scripts/`. The balanced runner's portable script/data paths were
already part of that engineering integration; the actual experiment command
arguments are corroborated by every archived run configuration.

## New or adapted engineering only

- `download_munis.py`: two fixed official file URLs, expected byte sizes and
  SHA256; no silent replacement of an existing mismatched file.
- `prepare_data.py`: run the original fixed splitter, then require the exact
  archived train/validation SHA256 before accepting its outputs.
- The exporter explicitly writes LF CSV line endings for cross-platform byte
  identity; no change to split membership, algorithm or seeds.
- `run_figure4b.py`: a dry-run-by-default CLI command launcher using the actual
  archived configuration, not a second training implementation.
- The balanced runner adds only an optional explicit confirmed-boundary flag
  for the current strict predictor; its training settings are unchanged.
- `compact_predictions.py`: deterministic lossless projection of real scores,
  checking the original test row identity/order. No cohort or value changes.
- `verify_archived_results.py` and tests: compare the preserved evaluator and
  aggregator outputs against archived metrics; no model retraining.

Unknown historical launch snapshots, initialization-file identities and missing
low-data per-example predictions remain limitations, not assumptions to be
filled by a later compatible source commit. See REPRODUCIBILITY_LIMITS.md.
