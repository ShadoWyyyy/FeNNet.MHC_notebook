# Reproducibility limits and remaining materials

## Established

The original train/test hashes match the MUNIS V1 upstream metadata. Restored
training/validation CSVs match the actual archived split hashes, including row
order. The best-run metrics can be recalculated from the full, lossless
archived score projection. All 18 balanced-run configurations and reported
run-level metrics are present, and their six mean/sample-SD aggregates can be
recomputed without training. No new experiments are represented as old data.

## Still needed for stronger historical replay

- Exact source snapshot or Git commit captured at the historical training
  launch; the current package commit is verified-compatible, not asserted to
  be that historical source version.
- A launch-time environment lock and all initial model-file hashes; the
  December server environment observation and current compatible assets do
  not retrospectively prove these.
- Original balanced-subset CSV hashes or membership manifests. Current
  reconstructed subsets are labeled as reconstructed, not historical-byte
  verified artifacts.
- Per-example Figure 4d predictions if independent recalculation of each of
  the 18 low-data AP/AUROC metrics is required. Only aggregation of the
  archived run metrics is currently possible.
- Original per-epoch Figure 4d training logs if detailed convergence curves
  beyond the available best_epoch/epochs_completed metadata are required.
- Independent confirmation that empty test flank cells correspond to genuine
  protein boundaries before opting into the current predictor's explicit
  compatibility flag. No blanket fill or silent fallback is provided.
- A separately executed GPU training replay and independent environment
  validation; neither is performed or claimed in this curation.

## Availability limits, not hidden data substitutions

Model files are not committed here. At curation time their formal repository
Release is a Draft accessible to authorized collaborators; general anonymous
access is not available until a separate public publication decision. Ask the
authors for authorized assets if needed. Archived-score/aggregate verification
does not require model access.

Large raw datasets are intentionally obtained from their fixed, checksum-
verified public sources, not Git LFS or a new Release in this notebook repo.
The dataset license was checked; this is a size/duplication choice, not a claim
that the training files were uploaded. No additional patient or clinical data,
model weights, notebook output caches, or unreviewed private archives are added.

The pretrained-versus-scratch experiment fixes the pretrained HLA library in
both arms, changes peptide/flank initialization and uses different historical
learning-rate/epoch budgets. Do not interpret it as randomizing every encoder
or as an identical-budget causal isolation of initialization alone.
