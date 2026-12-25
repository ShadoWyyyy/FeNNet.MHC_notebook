# FennOmix-MHC research workflows

This repository accompanies the FennOmix-MHC study of HLA class I peptide presentation. For routine prediction, use the [FennOmix-MHC software package](https://github.com/FennOmix/FennOmix.MHC). For experiments with its pretrained encoders, start here.

| I want to… | Start here |
| --- | --- |
| Build a classifier on HLA and peptide embeddings | [Architecture and PyTorch example](downstream_classifier/docs/MODEL.md) |
| Fine-tune the downstream classifier | [Environment and data](downstream_classifier/docs/SETUP.md) · [Training protocol](downstream_classifier/docs/TRAINING.md) |
| Check predictive performance | [MUNIS benchmark and per-allele metrics](downstream_classifier/docs/EVALUATION.md) |
| Compare pretrained and random initialization | [Learning curves](downstream_classifier/docs/EVALUATION.md#learning-curves) |
| Measure throughput and GPU memory | [FennOmix-MHC and MUNIS inference benchmark](downstream_classifier/docs/SPEED.md) |

## Check the reported results

Run with Python 3.11 on a CPU. The [experiment directory](downstream_classifier/) includes the test scores, learning-curve metrics and timing measurements.

```bash
git clone https://github.com/ShadoWyyyy/FeNNet.MHC_notebook.git
cd FeNNet.MHC_notebook/downstream_classifier
python -m pip install -r configs/requirements-evaluation.txt
python scripts/verify.py --out-dir verification
```

## Research notebooks

The numbered notebooks use the earlier `fennet_mhc` environment (Python 3.10+). Explore [representation learning](notebooks/1-3.train.ipynb), [immunopeptidomics](notebooks/2-2.generate_fasta_for_DDA.ipynb), [HLA clustering](notebooks/3-1.plot_HLA_clustering.ipynb), [structural analysis](notebooks/4-1.clustered_MHC_for_structure_motif.ipynb) or [fine-tuning](notebooks/7-1.prep_fine_tuining_data.ipynb).
