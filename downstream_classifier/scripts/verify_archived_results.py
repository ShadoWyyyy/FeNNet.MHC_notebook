"""Recompute archived scores/aggregates without loading weights or retraining."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    score = ROOT / "results/figure4b/archived_test_scores.csv.gz"
    subprocess.run([sys.executable, str(ROOT / "scripts/evaluate_binding_classifier_predictions.py"),
                    "--predictions-csv", str(score), "--out-json", str(args.out_dir / "figure4b_metrics.json"),
                    "--out-per-allele-csv", str(args.out_dir / "figure4b_per_allele.csv")], check=True)
    actual = json.loads((args.out_dir / "figure4b_metrics.json").read_text())
    expected = json.loads((ROOT / "results/figure4b/el_test_metrics.json").read_text())
    assert actual["num_alleles"] == expected["num_alleles"] == 24
    for key in ["median_ap", "median_auroc"]:
        np.testing.assert_allclose(actual[key], expected[key], atol=1e-12, rtol=0)
    a = pd.read_csv(args.out_dir / "figure4b_per_allele.csv")
    b = pd.read_csv(ROOT / "results/figure4b/el_test_per_allele.csv")
    pd.testing.assert_frame_equal(a, b, check_exact=False, atol=1e-12, rtol=0)
    subprocess.run([sys.executable, str(ROOT / "scripts/summarize_learning_curve_balanced_results.py"),
                    "--run-root", str(ROOT / "results/figure4d/runs"), "--out-dir", str(args.out_dir / "figure4d")], check=True)
    a = pd.read_csv(args.out_dir / "figure4d/balanced_learning_curve_aggregate.csv")
    b = pd.read_csv(ROOT / "results/figure4d/balanced_learning_curve_aggregate.csv")
    pd.testing.assert_frame_equal(a, b, check_exact=False, atol=1e-12, rtol=0)
    assert len(a) == 6 and (a.n_runs == 3).all()
    result = {"status": "PASS", "figure4b": {k: actual[k] for k in ["num_alleles", "median_ap", "median_auroc"]},
              "figure4d_archived_runs": 18, "figure4d_aggregate_groups": 6,
              "figure4d_scope": "Aggregation of archived run metrics; no per-example low-data predictions were available",
              "training_performed": False, "weights_loaded": False}
    (args.out_dir / "verification.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
