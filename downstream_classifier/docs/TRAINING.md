# Supervised fine-tuning on MUNIS

[Setup and data](SETUP.md) · [Classifier design](MODEL.md) · [Evaluation](EVALUATION.md)

Run from `downstream_classifier/`. To inspect the full training, prediction and evaluation commands without starting a run:

```bash
python scripts/train.py --data-root work --out-dir outputs/munis
```

## Split and model selection

The [splitter](../scripts/data/split.py) reserves 5% of the 4,307,898 MUNIS training rows for validation, stratifying by label (`random_state=42`). The split is by row, so the same peptide or allele can appear in both partitions. Filtering by HLA support follows the split.

| File under `work/Datasets/` | Input pairs | Pairs used |
| --- | ---: | ---: |
| `learning_curve/el_train_pool.csv` | 4,092,504 | 3,532,377 |
| `learning_curve/el_val_fixed.csv` | 215,394 | 185,982 |
| `el_test.csv` | 250,296 | 250,296 |

Checkpoint selection uses **pooled validation AP** (minimum improvement 0.0001, patience one epoch). The selected full-data checkpoint was [epoch 5](../results/munis/training.log). The original MUNIS test set is evaluated separately using [per-allele metrics](EVALUATION.md). The package computes validation AP during training; the test evaluator uses scikit-learn. Their handling of tied scores can differ.

## Optimization

The [training implementation](https://github.com/FennOmix/FennOmix.MHC/blob/a5323dbb6dd632d15feac112d32d29cb852bf080/fennomix_mhc/binding_classifier.py#L2112-L2192) uses Adam with weight decay 1e-5, fixed learning rates and batches of 1,024 for training and embedding. The positive loss weight is the negative-to-positive ratio among supported training rows (6.2538 for the full training set).

| Condition | Peptide and flank initialization | Head LR | LR per encoder | Epoch limit |
| --- | --- | ---: | ---: | ---: |
| Full training and pretrained subsets | Pretrained | 5e-4 | 1e-5 | 5 |
| Random initialization on subsets | Random | 1e-3 | 1e-4 | 8 |

Both conditions jointly update the head, peptide encoder and flank encoder. HLA embeddings remain fixed. The learning curves compare two training schedules, so their difference reflects initialization **and** optimization settings.

## Full training set

The test CSV has 1,181 empty left flanks and 1,682 empty right flanks. **Before running either workflow**, verify that these correspond to protein termini. The flags below tell the predictor you have done so. If context is unknown, use the [supplied test scores](EVALUATION.md) instead.

```bash
CUDA_VISIBLE_DEVICES=0 python scripts/train.py --data-root work --out-dir outputs/munis \
  --confirmed-boundary-flanks --execute-training
```

[train.py](../scripts/train.py) uses [classifier.json](../configs/classifier.json) and writes the checkpoint, predictions and metrics to a new directory. Prediction uses batches of 4,096 with an embedding batch size of 1,024.

## Paired learning curves

The [sampler](../scripts/learning_curve/sample.py) keeps [152 supported alleles](../data/retained_alleles.csv) with both labels. For each allele it draws up to *n* positives without replacement, then up to five negatives per sampled positive. Each condition receives the **same subset**, validation set and test set.

Seeds 1, 2 and 3 control subset selection and row shuffling. They vary the training examples, not the model seed. The [encoder module](https://github.com/FennOmix/FennOmix.MHC/blob/a5323dbb6dd632d15feac112d32d29cb852bf080/fennomix_mhc/mhc_binding_model.py#L22-L24) seeds Python, NumPy and PyTorch with 1337 at import. The [run settings](../configs/learning_curve.json) retain `random_state=42` for the splitter; the runs use the explicit validation file. [Subset checksums](../metadata/RECONSTRUCTED_SUBSET_VALIDATION.csv) refer to reconstructed samples, as the original subset hashes were not recorded.

```bash
DATA_ROOT="$PWD/work" RUN_DIR="$PWD/outputs/learning_curve" GPU=0 \
  TARGETS="10 100 1000" SEEDS="1 2 3" CONFIRMED_BOUNDARY_FLANKS=1 \
  bash scripts/learning_curve/run.sh
```

Choose a fresh `RUN_DIR`. This command trains and evaluates 18 models. See [learning-curve aggregation](EVALUATION.md#learning-curves) to summarize the runs.
