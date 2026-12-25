"""Recalculate the MUNIS, learning-curve and inference summaries on a CPU."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd

SCRIPTS = Path(__file__).resolve().parent
RESULTS = SCRIPTS.parent / "results"


def compare_tables(actual, expected):
    frame = pd.read_csv(actual)
    pd.testing.assert_frame_equal(
        frame, pd.read_csv(expected), check_exact=False, atol=1e-12, rtol=0
    )
    return frame


def check_munis(out):
    source = RESULTS / "munis"
    metrics = out / "munis_metrics.json"
    per_allele = out / "munis_per_allele.csv"
    subprocess.run(
        [
            sys.executable,
            SCRIPTS / "evaluate.py",
            "--predictions-csv",
            source / "archived_test_scores.csv.gz",
            "--out-json",
            metrics,
            "--out-per-allele-csv",
            per_allele,
        ],
        check=True,
    )
    actual = json.loads(metrics.read_text())
    expected = json.loads((source / "el_test_metrics.json").read_text())
    alleles = compare_tables(per_allele, source / "el_test_per_allele.csv")
    if not (
        actual["num_alleles"] == expected["num_alleles"] == len(alleles) == 24
        and alleles.n.sum() == 250296
    ):
        raise ValueError("Expected 250,296 pairs across 24 alleles")
    for key in ["median_ap", "median_auroc"]:
        np.testing.assert_allclose(actual[key], expected[key], atol=1e-12, rtol=0)
    return {key: actual[key] for key in ("num_alleles", "median_ap", "median_auroc")}


def check_curves(out):
    source = RESULTS / "learning_curve"
    subprocess.run(
        [
            sys.executable,
            SCRIPTS / "learning_curve/summarize.py",
            "--run-root",
            source / "runs",
            "--out-dir",
            out,
        ],
        check=True,
    )
    filename = "balanced_learning_curve_aggregate.csv"
    curves = compare_tables(out / filename, source / filename)
    if len(curves) != 6 or not curves.n_runs.eq(3).all():
        raise ValueError("Expected six groups of three runs")
    return {"runs": int(curves.n_runs.sum()), "groups": len(curves)}


def check_speed(out):
    source = RESULTS / "speed"
    summary = out / "speed.csv"
    subprocess.run(
        [
            sys.executable,
            SCRIPTS / "speed/summarize.py",
            "--runs-csv",
            source / "runs.csv",
            "--out-csv",
            summary,
        ],
        check=True,
    )
    speed = compare_tables(summary, source / "summary.csv")
    return {"batch_sizes": speed.batch_size.unique().tolist()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", required=True, type=Path)
    out = parser.parse_args().out_dir
    out.mkdir(parents=True, exist_ok=True)
    report = {
        "munis": check_munis(out),
        "learning_curve": check_curves(out / "learning_curve"),
        "speed": check_speed(out),
        "status": "PASS",
    }
    (out / "verification.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
