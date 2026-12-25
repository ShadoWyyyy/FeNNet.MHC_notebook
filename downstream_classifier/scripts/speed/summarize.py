"""Summarize end-to-end throughput and peak allocated memory at matched batch sizes."""

import argparse
import json
import statistics
from pathlib import Path

import pandas as pd


def read_reports(root):
    rows = []
    sources = set()
    for path in sorted(root.glob("*/benchmark_summary.json")):
        report = json.loads(path.read_text(encoding="utf-8"))
        sources.add(report["dataset_csv"])
        model = {"FennOmix.MHC": "FennOmix-MHC", "MUNIS": "MUNIS"}[report["framework"]]
        for index, run in enumerate(report["runs"], 1):
            if run.get("supported_rows", run["total_rows"]) != run["total_rows"]:
                raise ValueError(f"Incomplete prediction coverage in {path}")
            rows.append(
                dict(
                    model=model,
                    batch_size=report["batch_size"],
                    run=index,
                    pairs=run["total_rows"],
                    elapsed_seconds=run["elapsed_seconds"],
                    peak_gpu_memory_bytes=run["peak_gpu_memory_bytes"],
                )
            )
    if len(sources) != 1 or not rows:
        raise ValueError("Expected reports from one shared input CSV in subdirectories")
    return pd.DataFrame(rows)


def summarize(rows):
    keys = ["model", "batch_size"]
    values = rows[["pairs", "elapsed_seconds", "peak_gpu_memory_bytes"]]
    if rows.empty or values.isna().any().any() or (values <= 0).any().any():
        raise ValueError("Expected positive counts, elapsed times and GPU allocations")
    if rows.pairs.nunique() != 1 or rows.duplicated(keys + ["run"]).any():
        raise ValueError("Use equal input sizes and unique runs")
    counts = rows.groupby(keys).size().unstack("model", fill_value=0)
    if set(counts.columns) != {"FennOmix-MHC", "MUNIS"} or not counts.eq(3).all().all():
        raise ValueError("Expected three runs per model at each matched batch size")
    rates = rows.assign(pairs_per_second=rows.pairs / rows.elapsed_seconds)
    return rates.groupby(["batch_size", "model"], as_index=False).agg(
        mean_pairs_per_second=("pairs_per_second", statistics.mean),
        peak_gpu_memory_bytes=("peak_gpu_memory_bytes", "max"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--runs-csv", type=Path)
    source.add_argument("--reports", type=Path)
    parser.add_argument("--out-csv", required=True, type=Path)
    args = parser.parse_args()
    rows = (
        pd.read_csv(args.runs_csv, float_precision="round_trip")
        if args.runs_csv
        else read_reports(args.reports)
    )
    summary = summarize(rows)
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(args.out_csv, index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
