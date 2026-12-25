# Environment and data

Run commands from `downstream_classifier/`. Choose the environment for your task.

| Task | Requirements |
| --- | --- |
| [Recalculate published metrics](EVALUATION.md) | Python 3.11, [evaluation dependencies](../configs/requirements-evaluation.txt), CPU |
| [Inspect the head](MODEL.md) or prepare data | Python 3.11, Git, PyTorch, FennOmix-MHC |
| [Train the classifier](TRAINING.md) | Above, plus model files and a CUDA GPU |
| [Measure inference speed](SPEED.md) | Separate FennOmix-MHC and MUNIS environments on the same GPU |

## Training environment

Use Bash with a new virtual environment. For training, install a CUDA build of PyTorch 2.9.0 suitable for your system. For CPU use, replace the PyTorch command with `python -m pip install torch==2.9.0 --index-url https://download.pytorch.org/whl/cpu`.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.9.0
python -m pip install -c configs/constraints-cpu-py311.txt \
  "fennomix-mhc @ git+https://github.com/FennOmix/FennOmix.MHC.git@a5323dbb6dd632d15feac112d32d29cb852bf080"
python -m pip check
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
```

The [package revision](../configs/package_dependency.json) and [dependency versions](../configs/constraints-cpu-py311.txt) specify the compatible implementation used to check this workflow. The original training environment and initialization file hashes were not captured at launch. For the CPU tests, install `configs/requirements-evaluation.txt` alongside the package and run `python -m pytest tests -q`.

## MUNIS benchmark

```bash
python scripts/data/download.py --out-dir raw_munis_v1
python scripts/data/prepare.py --raw-dir raw_munis_v1 --data-root work
```

The downloader retrieves `el_train.csv` and `el_test.csv` from [MUNIS V1](https://data.mendeley.com/datasets/5w2zg5jn27/1). If you already have the files, use `--verify-only` on the first command. The second command checks SHA256 hashes for the input and split files. Use a new working directory.

Key columns: `mhc` (HLA allele), `pep` (8–15 residues), `left` and `right` (flanking sequences), `label` (1 positive, 0 negative). See the [data manifest](../data/DATA_MANIFEST.csv) and [dataset citation](DATA_RIGHTS.md).

## Model files

The [model files](../data/MODEL_CHECKSUMS.json) are distributed separately. Access to the `v0.1.0-rc1` draft requires collaborator permissions. Contact the authors for access if needed. With an authorized GitHub CLI account:

```bash
gh release download v0.1.0-rc1 --repo FennOmix/FennOmix.MHC --dir ./model_cache
export FENNOMIX_MHC_MODEL_DIR="$PWD/model_cache"
export FENNOMIX_MHC_OFFLINE=1
fennomix-mhc download-models --model-dir "$FENNOMIX_MHC_MODEL_DIR" --offline
```

Keep both environment variables set when running the scripts. The pretrained encoders use `pept_model_v20240819.pt` and the HLA vectors come from `mhc_embeds_v20240819.pkl`. Training starts with a new classifier head. The supplied `binding_classifier.pt` is for inference.

**Next:** [Train on the prepared split](TRAINING.md).
