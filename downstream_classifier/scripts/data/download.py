"""Download the MUNIS V1 training and test files and verify their SHA256 checksums."""

import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import urllib.parse
import urllib.request


def sha256(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument(
        "--files",
        nargs="+",
        choices=["el_train.csv", "el_test.csv"],
        default=["el_train.csv", "el_test.csv"],
    )
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[2] / "data/munis_v1_sources.json"
    metadata = json.loads(source.read_text(encoding="utf-8"))
    out = Path(args.out_dir)
    if not args.verify_only:
        out.mkdir(parents=True, exist_ok=True)
    for item in metadata["files"]:
        if item["filename"] not in args.files:
            continue
        target = out / item["filename"]
        if target.exists():
            if (
                target.stat().st_size != item["size_bytes"]
                or sha256(target) != item["sha256"]
            ):
                raise ValueError(
                    f"Existing file does not match MUNIS V1; preserved without overwrite: {target}"
                )
            print("VERIFIED:", item["filename"])
            continue
        if args.verify_only:
            raise FileNotFoundError(target)
        url = urllib.parse.urlsplit(item["url"])
        if (
            url.scheme != "https"
            or url.hostname != "data.mendeley.com"
            or url.username
            or url.password
        ):
            raise ValueError("Expected the recorded official HTTPS Mendeley URL")
        temp = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=out, prefix=".munis-", suffix=".part", delete=False
            ) as handle:
                temp = Path(handle.name)
                request = urllib.request.Request(
                    item["url"], headers={"User-Agent": "FennOmix-reproducibility/1"}
                )
                with urllib.request.urlopen(request, timeout=90) as response:
                    if urllib.parse.urlsplit(response.geturl()).scheme != "https":
                        raise ValueError("Refusing non-HTTPS redirect")
                    for chunk in iter(lambda: response.read(1024 * 1024), b""):
                        handle.write(chunk)
            if (
                temp.stat().st_size != item["size_bytes"]
                or sha256(temp) != item["sha256"]
            ):
                raise ValueError(
                    "Downloaded content does not match the recorded V1 checksum"
                )
            if target.exists():
                raise FileExistsError(target)
            temp.rename(target)
        finally:
            if temp is not None and temp.exists():
                temp.unlink()
        print("DOWNLOADED_AND_VERIFIED:", item["filename"])


if __name__ == "__main__":
    main()
