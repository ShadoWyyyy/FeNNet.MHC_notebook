# Downstream peptide presentation classifier

The classifier combines pretrained HLA and peptide embeddings with sequence context from both peptide flanks. Training updates the classifier head and the peptide and flank encoders while keeping the HLA embeddings fixed.

[Model and example](docs/MODEL.md) · [Setup and data](docs/SETUP.md) · [Training](docs/TRAINING.md) · [Evaluation](docs/EVALUATION.md) · [Inference speed](docs/SPEED.md)

## Reproduce the summary statistics

Run from `downstream_classifier/` with Python 3.11 on a CPU. The inputs are included; no weights or raw data download is needed.

```bash
python -m pip install -r configs/requirements-evaluation.txt
python scripts/verify.py --out-dir verification
```

| Experiment | Input | Reported result |
| --- | --- | --- |
| [MUNIS test set](docs/EVALUATION.md) | 250,296 pairs across 24 HLA alleles | Median AP 0.9472, median AUROC 0.9809 |
| [Learning curves](docs/EVALUATION.md#learning-curves) | Three sample sizes, three subsets per size, two initializations | At the lowest target: 0.8982 vs 0.7417 AP (pretrained vs random; mean of three medians) |
| [Inference](docs/SPEED.md) | 198,108 pairs, six alleles, one RTX 6000 Ada | At batch size 512, FennOmix-MHC processed 60,954 pairs/s with 417 MiB peak allocation |

`verification/verification.json` summarizes the comparisons. [Data sources and licenses](docs/DATA_RIGHTS.md) · [Result checksums](metadata/PUBLISHED_RESULT_FILES.csv)
