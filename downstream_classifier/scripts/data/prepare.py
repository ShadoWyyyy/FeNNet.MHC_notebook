"""Prepare the MUNIS training pool, validation set and test set."""

import argparse
import csv
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def verify(path, entry):
    if (
        Path(path).stat().st_size != int(entry["size_bytes"])
        or digest(path) != entry["sha256"]
    ):
        raise ValueError(f"File size or checksum mismatch: {Path(path).name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", required=True)
    parser.add_argument("--data-root", required=True)
    args = parser.parse_args()
    raw = Path(args.raw_dir).resolve()
    root = Path(args.data_root).resolve()
    manifest = {
        row["role"]: row
        for row in csv.DictReader(
            (ROOT / "data/DATA_MANIFEST.csv").open(encoding="utf-8")
        )
    }
    verify(raw / "el_train.csv", manifest["munis_el_train"])
    verify(raw / "el_test.csv", manifest["munis_el_test"])
    destinations = {
        "fixed_training_pool": root / "Datasets/learning_curve/el_train_pool.csv",
        "fixed_validation": root / "Datasets/learning_curve/el_val_fixed.csv",
        "munis_el_test": root / "Datasets/el_test.csv",
    }
    if any(p.exists() for p in destinations.values()):
        raise FileExistsError(
            "Use a new data root; existing split/test files will not be overwritten"
        )
    root.mkdir(parents=True, exist_ok=True)
    # Validate both split files before moving them into the data directory.
    with tempfile.TemporaryDirectory(prefix=".restore-fixed-split-", dir=root) as temp:
        temp = Path(temp)
        train, val = temp / "el_train_pool.csv", temp / "el_val_fixed.csv"
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/data/split.py"),
                "--dataset-path",
                str(raw / "el_train.csv"),
                "--out-train-csv",
                str(train),
                "--out-val-csv",
                str(val),
                "--validation-fraction",
                "0.05",
                "--random-state",
                "42",
            ],
            check=True,
        )
        verify(train, manifest["fixed_training_pool"])
        verify(val, manifest["fixed_validation"])
        for role, source in [("fixed_training_pool", train), ("fixed_validation", val)]:
            destinations[role].parent.mkdir(parents=True, exist_ok=True)
            source.rename(destinations[role])
    shutil.copyfile(raw / "el_test.csv", destinations["munis_el_test"])
    verify(destinations["munis_el_test"], manifest["munis_el_test"])
    print("MUNIS split verified: train=4092504 validation=215394 test=250296")
    print("Training and sampling filter for supported HLA alleles after splitting.")


if __name__ == "__main__":
    main()
