"""Train and evaluate the flanking-sequence classifier on the MUNIS benchmark."""

import argparse
import csv
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys

from data.prepare import verify

ROOT = Path(__file__).resolve().parents[1]


def training_arguments(config):
    args = []
    for name in [
        "epochs",
        "batch_size",
        "embedding_batch_size",
        "weight_decay",
        "dropout",
        "validation_fraction",
        "random_state",
        "min_peptide_length",
        "max_peptide_length",
        "head_learning_rate",
        "peptide_encoder_learning_rate",
        "flank_encoder_learning_rate",
        "scheduler",
        "early_stopping_patience",
        "early_stopping_min_delta",
    ]:
        args.extend(["--" + name.replace("_", "-"), str(config[name])])
    args.extend(["--hidden-dims", ",".join(map(str, config["hidden_dims"]))])
    args.extend(
        [
            "--use-flanks",
            "--left-flank-column",
            "left",
            "--right-flank-column",
            "right",
            "--separate-flank-encoder",
            "--fine-tune-peptide-encoder",
            "--fine-tune-flank-encoder",
            "--pretrained-peptide-encoder-init",
            "--pretrained-flank-encoder-init",
        ]
    )
    assert not config["fine_tune_hla_encoder"]
    return args


def commands(data_root, out, device, boundary):
    config = json.loads((ROOT / "configs/classifier.json").read_text())
    train = [
        "fennomix-mhc",
        "train-binding-classifier",
        "--dataset-path",
        str(data_root / "Datasets/learning_curve/el_train_pool.csv"),
        "--validation-dataset-path",
        str(data_root / "Datasets/learning_curve/el_val_fixed.csv"),
        "--out-folder",
        str(out),
        "--device",
        device,
    ] + training_arguments(config["train"])
    predict = [
        "fennomix-mhc",
        "predict-binding-classifier",
        "--dataset-path",
        str(data_root / "Datasets/el_test.csv"),
        "--checkpoint-path",
        str(out / "binding_classifier.pt"),
        "--out-file",
        str(out / "el_test_with_classifier.csv"),
        "--device",
        device,
        "--batch-size",
        str(config["predict"]["batch_size"]),
        "--embedding-batch-size",
        str(config["predict"]["embedding_batch_size"]),
    ]
    if boundary:
        predict.append("--allow-empty-boundary-flanks")
    evaluate = [
        sys.executable,
        str(ROOT / "scripts/evaluate.py"),
        "--predictions-csv",
        str(out / "el_test_with_classifier.csv"),
        "--out-json",
        str(out / "el_test_metrics.json"),
        "--out-per-allele-csv",
        str(out / "el_test_per_allele.csv"),
    ]
    return [train, predict, evaluate]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--device", default="cuda")
    parser.add_argument(
        "--execute-training",
        action="store_true",
        help="Run the commands instead of printing a preview",
    )
    parser.add_argument(
        "--confirmed-boundary-flanks",
        action="store_true",
        help="Caller has independently confirmed empty test flanks denote protein boundaries",
    )
    args = parser.parse_args()
    planned = commands(
        args.data_root.resolve(),
        args.out_dir.resolve(),
        args.device,
        args.confirmed_boundary_flanks,
    )
    for cmd in planned:
        print(shlex.join(cmd), flush=True)
    if not args.execute_training:
        print("DRY_RUN_ONLY: no training, inference, or data changes executed")
        return
    if not args.confirmed_boundary_flanks:
        raise ValueError(
            "Confirm that empty test flanks are protein termini before using --confirmed-boundary-flanks."
        )
    if not os.environ.get("FENNOMIX_MHC_MODEL_DIR"):
        raise ValueError(
            "Set FENNOMIX_MHC_MODEL_DIR to the verified encoder/HLA library cache"
        )
    manifest = {
        row["role"]: row
        for row in csv.DictReader(
            (ROOT / "data/DATA_MANIFEST.csv").open(encoding="utf-8")
        )
    }
    for role, rel in [
        ("fixed_training_pool", "Datasets/learning_curve/el_train_pool.csv"),
        ("fixed_validation", "Datasets/learning_curve/el_val_fixed.csv"),
        ("munis_el_test", "Datasets/el_test.csv"),
    ]:
        verify(args.data_root / rel, manifest[role])
    if args.out_dir.exists():
        raise FileExistsError("Output directory exists. Specify a new --out-dir.")
    for cmd in planned:
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
