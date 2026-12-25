# Inference throughput and peak GPU memory

This benchmark measures how quickly each workflow scores the same peptide–HLA pairs on one NVIDIA RTX 6000 Ada Generation GPU (48 GB). The input comes from a tryptic digest, separate from the [MUNIS accuracy test](EVALUATION.md).

| Batch size | FennOmix-MHC pairs/s | MUNIS pairs/s | FennOmix-MHC peak MiB | MUNIS peak MiB |
| ---: | ---: | ---: | ---: | ---: |
| 32 | 26,561 | 593 | 417.0 | 457.4 |
| 128 | 44,378 | 530 | 417.0 | 1,146.1 |
| 512 | 60,954 | 483 | 417.0 | 3,892.0 |

[Individual measurements](../results/speed/runs.csv) · [Full-precision summary](../results/speed/summary.csv)

## What was measured?

- **Workload:** 33,018 peptide contexts (32,254 distinct sequences) paired with six HLA alleles, yielding 198,108 rows. The panel comprised `A*02:01`, `A*02:16`, `B*27:06`, `B*53:01`, `C*07:06` and `C*07:11`.
- **Models:** one FennOmix-MHC classifier with a separate flank encoder versus the five-checkpoint MUNIS ensemble with flanks. The FennOmix-MHC embedding batch size stayed at 1,024. The comparison measures the two deployed workflows, not two individual networks.
- **Timing:** one warm-up followed by three timed passes per setting. Each pass covers CSV reading, model loading, prediction and CSV writing, with GPU synchronization. Throughput is the mean of the three rates (rows divided by elapsed seconds).
- **Memory:** maximum of the three PyTorch peak allocations (`torch.cuda.max_memory_allocated()`), converted from bytes to MiB by dividing by 1,048,576.

The timing runs used a separate FennOmix-MHC checkpoint from the accuracy benchmark. The original FASTA and timing checkpoint are not distributed here. You can recalculate the table on a CPU or repeat the protocol with your own files. New timings will depend on those files and your hardware.

## Recalculate the table

From `downstream_classifier/` with the [evaluation dependencies](../configs/requirements-evaluation.txt):

```bash
python scripts/speed/summarize.py --runs-csv results/speed/runs.csv --out-csv verification/speed.csv
```

## Repeat on a GPU

Use the [FennOmix-MHC environment](SETUP.md) with Biopython and a separate [MUNIS environment](https://github.com/jwohlwend/munis#install). The recorded versions were Python 3.11.15 / PyTorch 2.6.0+cu124 for FennOmix-MHC and Python 3.10.19 / PyTorch 2.3.1+cu121 for MUNIS. Use one GPU and run the programs sequentially.

From the active FennOmix-MHC environment in Bash, prepare the second interpreter:

```bash
python -m pip install biopython
git clone https://github.com/jwohlwend/munis.git munis
git -C munis checkout --detach bff4e92f665631f088617a8e34c143ed1378489e
python3.10 -m venv .venv-munis
.venv-munis/bin/python -m pip install -r munis/requirements.txt
.venv-munis/bin/python -m pip install ./munis
```

Set `FASTA` to a protein FASTA and `CHECKPOINT` to a flank-enabled classifier checkpoint. The [input builder](../scripts/speed/prepare.py) uses trypsin with zero missed cleavages, peptides of 8–15 residues and up to five flanking residues per side. It samples two alleles per locus from the intersection of the supported alleles (seed 42).

```bash
python scripts/speed/prepare.py --fasta "${FASTA:?Set FASTA}" --munis-root "$PWD/munis" \
  --out-csv work/pairs.csv --out-meta-json work/panel.json --seed 42 --max-peptides 100000
```

Use a fresh `outputs/speed` directory. The boundary flag is for this FASTA-derived input, where missing flanks occur at sequence termini. Use the same CSV in both environments.

```bash
set -e
export CUDA_VISIBLE_DEVICES=0
for b in 32 128 512; do
  args=(--dataset-csv work/pairs.csv --batch-size "$b" --warmup-runs 1 --timed-runs 3)
  python scripts/speed/run_fennomix.py "${args[@]}" --checkpoint-path "${CHECKPOINT:?Set CHECKPOINT}" \
    --embedding-batch-size 1024 --confirmed-boundary-flanks --out-dir "outputs/speed/fennomix_$b"
  .venv-munis/bin/python scripts/speed/run_munis.py "${args[@]}" --munis-root "$PWD/munis" \
    --use-flanks --out-dir "outputs/speed/munis_$b"
done
python scripts/speed/summarize.py --reports outputs/speed --out-csv outputs/speed.csv
```

Each directory contains a `benchmark_summary.json` with run times, peak allocation and environment information. Check coverage in the prediction outputs and the selected panel in `work/panel.json` before comparing workloads.
