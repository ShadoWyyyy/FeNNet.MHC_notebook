# Predictive performance on MUNIS

[Dataset](DATA_RIGHTS.md) · [Training split](TRAINING.md#split-and-model-selection) · [Inference speed](SPEED.md)

From `downstream_classifier/`, use Python 3.11 to check the supplied results on a CPU:

```bash
python -m pip install -r configs/requirements-evaluation.txt
python scripts/verify.py --out-dir verification
```

`verification/verification.json` reports the comparisons. The script checks the per-allele results and medians, learning-curve summaries and inference statistics against the supplied tables.

## Test metrics

The [MUNIS test set](../data/munis_v1_sources.json) contains 41,671 positive and 208,625 negative examples. For each HLA allele, [evaluate.py](../scripts/evaluate.py) calculates average precision (AP) and area under the ROC curve (AUROC) using scikit-learn. The median gives each allele equal weight regardless of its sample count.

| Test pairs | Alleles | Median AP | Median AUROC |
| ---: | ---: | ---: | ---: |
| 250,296 | 24 | 0.9472 | 0.9809 |

[Per-allele results](../results/munis/el_test_per_allele.csv) · [Prediction scores](../results/munis/archived_test_scores.csv.gz) · [Full-precision medians](../results/munis/el_test_metrics.json)

To evaluate a new [training run](TRAINING.md#full-training-set):

```bash
python scripts/evaluate.py --predictions-csv outputs/munis/el_test_with_classifier.csv \
  --out-json outputs/summary.json --out-per-allele-csv outputs/per_allele.csv
```

For another predictor, supply a CSV with `mhc`, binary `label` and a numeric score (higher means more likely positive). Specify its column with `--score-column`. The evaluator excludes missing scores and groups without both classes. For a fair comparison, use identical test rows and check coverage and class counts against the per-allele table. All 24 benchmark alleles have both labels.

## Learning curves

Each point is the mean ± sample standard deviation of three median AP values, one per training subset. The target is an upper limit on the number of positives per allele.

| Target | Training pairs | Pretrained | Random initialization |
| ---: | ---: | ---: | ---: |
| 10 | 8,490 | 0.8982 ± 0.0050 | 0.7417 ± 0.0109 |
| 100 | 76,872 | 0.9133 ± 0.0013 | 0.8927 ± 0.0032 |
| 1,000 | 673,686 | 0.9341 ± 0.0015 | 0.9271 ± 0.0028 |

The difference was largest at the smallest training size. The [two conditions](TRAINING.md#optimization) differ in peptide and flank initialization, learning rates and epoch limits.

The CPU check uses [18 run-level summaries](../results/learning_curve/runs/). Individual predictions are available only for the full training experiment. To aggregate new runs:

```bash
python scripts/learning_curve/summarize.py --run-root outputs/learning_curve \
  --out-dir outputs/summary
```

Compare `balanced_learning_curve_aggregate.csv` with the [reference table](../results/learning_curve/balanced_learning_curve_aggregate.csv). Expect six groups of three runs. [Plot data](../results/learning_curve/balanced_learning_curve_plot_ready.csv) include both AP and AUROC.
