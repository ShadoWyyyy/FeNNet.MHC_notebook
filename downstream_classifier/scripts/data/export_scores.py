"""Export lossless per-row scores; retain the fixed MUNIS test row positions."""

import argparse
import csv
import gzip
import io
import math
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions-csv", required=True, type=Path)
    parser.add_argument("--source-test-csv", required=True, type=Path)
    parser.add_argument("--out-gz", required=True, type=Path)
    args = parser.parse_args()
    if args.out_gz.exists():
        raise FileExistsError(args.out_gz)
    args.out_gz.parent.mkdir(parents=True, exist_ok=True)
    try:
        with args.predictions_csv.open(
            encoding="utf-8", newline=""
        ) as f, args.source_test_csv.open(
            encoding="utf-8", newline=""
        ) as t, args.out_gz.open("xb") as raw:
            source = iter(csv.DictReader(t))
            with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
                with io.TextIOWrapper(gz, encoding="utf-8", newline="") as handle:
                    w = csv.writer(handle, lineterminator="\n")
                    w.writerow(
                        [
                            "source_test_row_index",
                            "mhc",
                            "label",
                            "classifier_probability",
                        ]
                    )
                    for i, row in enumerate(csv.DictReader(f)):
                        original = next(source)
                        if any(row[k] != original[k] for k in ["mhc", "pep", "label"]):
                            raise ValueError(
                                f"Source test identity/order differs at row {i}"
                            )
                        probability = float(row["classifier_probability"])
                        if not math.isfinite(probability) or not 0 <= probability <= 1:
                            raise ValueError(
                                f"Expected a finite probability in [0, 1] at row {i}"
                            )
                        w.writerow(
                            [i, row["mhc"], row["label"], row["classifier_probability"]]
                        )
                    if next(source, None) is not None:
                        raise ValueError(
                            "Predictions contain fewer rows than the source test set"
                        )
    except Exception:
        if args.out_gz.exists():
            args.out_gz.unlink()
        raise


if __name__ == "__main__":
    main()
