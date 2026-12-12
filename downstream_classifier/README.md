# Downstream classifier experiments: Figure 4b and Figure 4d

These are **experiment reproduction materials**, not another Python package or
an encoder-pretraining implementation. Existing notebooks elsewhere in this
repository are preserved. No model weights or raw training datasets are stored
here. Paper Figure 4 corresponds to Figure 5 in some older working filenames;
the artifacts are identified by hashes and experiment roles, not that filename.

**Training scope: only the final selected strategy.** HLA stays fixed while
the peptide encoder, separate flank encoder and classifier head are optimized
jointly. No earlier head-only, shared-encoder, staged-unfreezing, joint-HLA,
learning-rate-search or ensemble-search training recipes are added. The
scratch arm is retained only as the requested Figure 4d initialization control
under the same final architecture, not as another recommended training recipe.

## Verified scope

| Component | Evidence / limitation |
| --- | --- |
| Original MUNIS V1 train and test | Actual local bytes match the upstream file SHA256 values |
| Fixed 95% training pool / 5% validation | Original files retained; restoration is accepted only if their archived SHA256 values match |
| Figure 4b best single model | Full archived configuration, five-epoch training log, 24-allele metrics, and lossless 250,296-row score projection |
| Figure 4d balanced curves | Actual runner, sampling/evaluation/summary scripts, all 18 archived configurations and metrics; aggregation is checkable |
| Historical exact training Git commit | Not captured; the package pin below is verified-compatible source, not a retrospective training-commit claim |
| Historical balanced-subset hashes | Not captured; sampling can be reconstructed but original byte identity cannot be certified |
| Figure 4d per-example predictions / model weights | Not present here; per-run AP cannot be independently recalculated from individual predictions with this archive alone |
| GPU training rerun | Not performed in this curation; default parameters are not claimed to recreate exact paper scores automatically |

Figure 4b target: **median per-allele AP 0.9472094334833043**, **median AUROC
0.9808848190275514**, across 24 alleles. Figure 4d targets and between-sampling-seed
sample standard deviations are in `results/figure4d/balanced_learning_curve_aggregate.csv`.

## Layout

- `scripts/`: portable preparation/launch wrappers plus actual archived research algorithms.
- `configs/`: actual experiment settings and the pinned software dependency.
- `data/`: upstream downloads, hashes, sizes, row counts, schema and model checksums; no raw training rows.
- `results/`: permitted small archived metrics and a compact score projection, not new experiments.
- `provenance/`: source hashes and a later observed server environment, explicitly not a training-time environment lock.
- `docs/`: protocol, rights and reproducibility limits.
- `tests/`: synthetic engineering checks; never paper-scale training.

## Software and environment

Training remains implemented in the formal package's
`fennomix_mhc.binding_classifier.train_binding_classifier()`, with public
`pipeline_api.train_binding_classifier()` and `fennomix-mhc train-binding-classifier`.
The experiment scripts here orchestrate those functions; they do not replace
the classifier head, encoder, loss, optimizer or scientific metrics.

Pin the compatible package to **a5323dbb6dd632d15feac112d32d29cb852bf080** of
[FennOmix/FennOmix.MHC](https://github.com/FennOmix/FennOmix.MHC).
Related software integration: [PR #91](https://github.com/FennOmix/FennOmix.MHC/pull/91).
This notebook work does not close the software repository's Issue #90 or alter
the software's default distance/rank mode.

For evaluation only, Python 3.11 with numpy 1.26.4, pandas 2.3.3 and
scikit-learn 1.7.2 is the locally checked profile. Install pytest to run tests.
For archived-score/aggregate verification alone, install only
`python -m pip install -r downstream_classifier/configs/requirements-evaluation.txt`;
the verifier does not require pretrained assets or the formal runtime package.
The sampler/CLI contract tests additionally require the pinned runtime below.
Split restoration/sampling additionally import the pinned package. A clean CPU
installation profile is provided in `configs/constraints-cpu-py311.txt`:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.9.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -c downstream_classifier/configs/constraints-cpu-py311.txt "fennomix-mhc @ git+https://github.com/FennOmix/FennOmix.MHC.git@a5323dbb6dd632d15feac112d32d29cb852bf080"
python -m pip check
```

Use an appropriate CUDA PyTorch build for a separate GPU training environment;
the CPU constraints are not a GPU lock. The December server environment record
is a later observation, not proof of the April training environment. Neither
that record nor the current CPU profile guarantees bitwise training replay.

## Obtain the actual data

Source: Wohlwend et al., MUNIS dataset V1,
[DOI 10.17632/5w2zg5jn27.1](https://data.mendeley.com/datasets/5w2zg5jn27/1).
The actual dataset metadata specifies CC BY 4.0; see `docs/DATA_RIGHTS.md`.
File-specific UUID URLs and upstream SHA256 values are pinned, not a moving latest dataset.

From the repository root:

```bash
python downstream_classifier/scripts/download_munis.py --out-dir ./raw_munis_v1
python downstream_classifier/scripts/prepare_data.py --raw-dir ./raw_munis_v1 --data-root ./work
```

If downloaded manually, use the **same V1 bytes**, then run `download_munis.py
--out-dir ./raw_munis_v1 --verify-only`. Existing mismatched files are preserved
and rejected, not overwritten. Split restoration reuses the original label-
stratified algorithm with 0.05 / 42 and must match the archived output hashes.
This is deterministic restoration of a known split, not permission to choose
another random split. Original row order and `source_row_index` are retained;
there is no allele-name or peptide deduplication.

Inputs: `mhc` (allele), `pep` (peptide), `left`, `right`, `label` (0/1).
`prot` and the original CSV index are retained metadata. Original raw files
contain 4,307,898 training rows and 250,296 test rows. Exported pool/validation
contain 4,092,504 / 215,394 rows **before** HLA support filtering; classifier-
supported rows used by the best run are 3,532,377 / 185,982. The split happens
before support filtering, as in the historical workflow. See the manifest.

## Obtain pretrained initialization assets

No checkpoints are committed to this repository. Obtain the four checksum-
verified model assets from the formal software repository's `v0.1.0-rc1`
Release. At curation time that Release is **Draft**, so authorized users must
authenticate with GitHub and download it first; anonymous/default downloader
URLs are not promised to work while it remains a draft.

```bash
gh release download v0.1.0-rc1 --repo FennOmix/FennOmix.MHC --dir ./model_cache
export FENNOMIX_MHC_MODEL_DIR="$PWD/model_cache"
export FENNOMIX_MHC_OFFLINE=1
fennomix-mhc download-models --model-dir ./model_cache --offline
```

The pretrained peptide model initializes both the peptide and the independent
flank encoder. Left/right share the flank encoder. HLA uses the unchanged fixed
embedding library in **both** pretrained and scratch curves; scratch does not
mean randomizing the HLA side. Model names, sizes and SHA256 are in
`data/MODEL_CHECKSUMS.json`. The best classifier is an output/reference asset,
not a resume checkpoint or initialization for the full-data run.

## Figure 4b: actual supervised fine-tuning configuration

```bash
# Dry-run command listing only; does not start training.
python downstream_classifier/scripts/run_figure4b.py --data-root ./work --out-dir ./outputs/figure4b
```

The actual configuration is in `configs/figure4b.json`: head (512,128), dropout
0.2, fixed HLA library, separate peptide/flank encoders, both initialized from
the pretrained peptide model and jointly optimized with the head; no staged
resume. At most 5 epochs, train batch 1024, encoder batch 1024, head LR 5e-4,
both encoder LRs 1e-5, weight decay 1e-5, scheduler none, validation AP early
stopping patience 1 / min_delta 1e-4. Best checkpoint was epoch 5. Class weight
is computed from supported training labels, not assumed from a nominal ratio.

The raw test data contain empty flank cells. The historical predictor accepted
these; the pinned current predictor requires an **explicit caller-confirmed
protein-boundary interpretation**. Do not silently replace unknown context or
relax validation. Once those cells have been independently confirmed, an actual
GPU run may be requested explicitly:

```bash
CUDA_VISIBLE_DEVICES=0 python downstream_classifier/scripts/run_figure4b.py --data-root ./work --out-dir ./outputs/figure4b --confirmed-boundary-flanks --execute-training
```

The launcher refuses execution without that confirmation and refuses an
existing output folder. It invokes the existing CLI for training, test prediction
and the historical sklearn evaluator. It does not promise identical optimization
trajectories on different hardware/library versions. See `docs/PROTOCOL.md`.

## Figure 4d: balanced pretrained versus scratch curves

```bash
# Runs real training: review configurations and resolve boundary context first.
DATA_ROOT="$PWD/work" RUN_DIR="$PWD/outputs/figure4d" GPU=0 TARGETS="10 100 1000" SEEDS="1 2 3" CONFIRMED_BOUNDARY_FLANKS=1 bash downstream_classifier/scripts/run_learning_curve_balanced.sh
```

This is the actual balanced runner made portable through `DATA_ROOT` and its
script directory, not a new learning algorithm. The optional boundary flag only
affects the current strict test predictor. Sampling filters supported alleles
first and keeps the fixed 152 training alleles with both classes. For target n:
`n_pos=min(available_pos,n)` and `n_neg=min(available_neg,5*n_pos)`, without
replacement. Rare alleles are capped, not removed merely for being below n.
Subsets have 8,490 / 76,872 / 673,686 rows. Validation/test remain fixed.

Pretrained: at most 5 epochs, head LR 5e-4, encoder LRs 1e-5.
Scratch: at most 8 epochs, head LR 1e-3, encoder LRs 1e-4. Both retain the same
HLA library and architecture. Other settings are recorded in `configs/figure4d.json`.
Sampling seeds 1/2/3 are **not three independently controlled training seeds**:
all archived training metadata use `random_state=42`, with additional module-
level RNG initialization described in the protocol. The comparison is not an
ablation of HLA pretraining or of initialization under identical LR/epoch budgets.

## Verify archived results without data download or GPU

```bash
python downstream_classifier/scripts/verify_archived_results.py --out-dir ./verification
python -m pytest downstream_classifier/tests -q
```

Figure 4b is recomputed from the exact archived per-row score strings, grouped
by HLA allele, using sklearn AP and ROC-AUC and then the median across 24 alleles.
The 3 MB gzip is a lossless four-column projection, not a sampled cohort. Its
row indices join the original MUNIS V1 test row order. The export transformation
is available in `scripts/compact_predictions.py`.

Figure 4d aggregation recomputes mean and sample SD (`ddof=1`) from 18 archived
run-level metrics. It does **not** independently recalculate the low-data APs
from predictions that are absent from this archive. No training or weight
loading is required for this archived-result check. Public validation outcomes
are recorded in `provenance/VALIDATION_REPORT.md` after the curation tests.
