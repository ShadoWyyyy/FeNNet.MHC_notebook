"""CPU tests for data preparation, training configuration and evaluation."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    path = ROOT / "scripts" / (name + ".py")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@pytest.mark.parametrize(
    "curve,epochs,head_lr,encoder_lr,pretrained",
    [("pretrained", 5, 5e-4, 1e-5, True), ("scratch", 8, 1e-3, 1e-4, False)],
)
def test_learning_curve_configs(curve, epochs, head_lr, encoder_lr, pretrained):
    config = json.loads((ROOT / "configs/learning_curve.json").read_text())[
        curve + "_train"
    ]
    runs = list((ROOT / "results/learning_curve/runs").glob(curve + "_*"))
    assert len(runs) == 9
    for run in runs:
        data = json.loads((run / "binding_classifier_metrics.json").read_text())
        assert {k: data[k] for k in config} == config
        assert data["epochs"] == epochs and data["head_learning_rate"] == head_lr
        assert (
            data["peptide_encoder_learning_rate"]
            == data["flank_encoder_learning_rate"]
            == encoder_lr
        )
        assert (
            data["init_peptide_encoder_from_pretrained"]
            == data["init_flank_encoder_from_pretrained"]
            == pretrained
        )
        assert data["random_state"] == 42 and data["fine_tune_hla_encoder"] is False


def test_best_config_not_staged_or_hla_joint():
    config = json.loads((ROOT / "configs/classifier.json").read_text())
    metrics = json.loads(
        (ROOT / "results/munis/binding_classifier_metrics.json").read_text()
    )
    assert {k: metrics[k] for k in config["train"]} == config["train"]
    assert metrics["resume_checkpoint_path"] is None and metrics["best_epoch"] == 5
    assert metrics["fine_tune_hla_encoder"] is False
    assert metrics["train_rows"] == 3532377 and metrics["val_rows"] == 185982


def test_balanced_sampler_caps_rare_and_filters_unsupported(tmp_path, monkeypatch):
    sampler = module("learning_curve/sample")
    rows = []
    for allele, positive, negative in [
        ("A02_01", 12, 100),
        ("B07_02", 3, 100),
        ("C07_01", 10, 7),
        ("A01_01", 4, 0),
        ("A99_99", 4, 20),
    ]:
        base = len(rows)
        rows.extend(
            dict(mhc=allele, label=int(i < positive), pep="AAAAAAAA", row_id=base + i)
            for i in range(positive + negative)
        )
    source = tmp_path / "pool.csv"
    pd.DataFrame(rows).to_csv(source, index=False)
    monkeypatch.setattr(
        sampler,
        "_load_supported_alleles",
        lambda **kwargs: {"A02_01", "B07_02", "C07_01", "A01_01"},
    )
    outputs = []
    for index in [1, 2]:
        output = tmp_path / f"sample{index}.csv"
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "sample",
                "--train-pool-csv",
                str(source),
                "--out-csv",
                str(output),
                "--positives-per-allele",
                "10",
                "--seed",
                "1",
            ],
        )
        sampler.main()
        outputs.append(pd.read_csv(output))
    pd.testing.assert_frame_equal(*outputs)
    data = outputs[0]
    counts = data.groupby(["mhc", "label"]).size().to_dict()
    assert counts == {
        ("A02_01", 0): 50,
        ("A02_01", 1): 10,
        ("B07_02", 0): 15,
        ("B07_02", 1): 3,
        ("C07_01", 0): 7,
        ("C07_01", 1): 10,
    }
    assert not data.row_id.duplicated().any()


def test_evaluator_uses_per_allele_medians(tmp_path):
    source = tmp_path / "scores.csv"
    pd.DataFrame(
        {
            "mhc": ["A", "A", "B", "B", "C", "C"],
            "label": [1, 0, 1, 0, 1, 1],
            "classifier_probability": [0.8, 0.2, 0.1, 0.9, 0.8, 0.9],
        }
    ).to_csv(source, index=False)
    output = tmp_path / "metrics.json"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/evaluate.py"),
            "--predictions-csv",
            str(source),
            "--out-json",
            str(output),
        ],
        check=True,
    )
    result = json.loads(output.read_text())
    assert result["num_alleles"] == 2
    assert result["median_ap"] == 0.75 and result["median_auroc"] == 0.5


def test_aggregate_uses_sample_standard_deviation():
    summary = module("learning_curve/summarize")
    df = pd.DataFrame(
        {
            "curve": ["pretrained"] * 3,
            "target_positives_per_allele": [10] * 3,
            "seed": [1, 2, 3],
            "train_rows": [60] * 3,
            "test_median_ap": [0.7, 0.8, 0.9],
            "test_median_auroc": [0.8, 0.9, 1.0],
            "best_epoch": [1, 2, 3],
        }
    )
    aggregate = summary._aggregate(df).iloc[0]
    np.testing.assert_allclose(aggregate.mean_ap, 0.8)
    np.testing.assert_allclose(aggregate.std_ap, 0.1)


def test_munis_launcher_cli_parameters_match_installed_package(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    launcher = module("train")
    from fennomix_mhc.cli import run

    data = tmp_path / "data"
    files = [
        data / "Datasets/learning_curve/el_train_pool.csv",
        data / "Datasets/learning_curve/el_val_fixed.csv",
        data / "Datasets/el_test.csv",
    ]
    for p in files:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("mhc,pep,label,left,right\nA02_01,AAAAAAAA,1,AAAAA,GGGGG\n")
    out = tmp_path / "out"
    out.mkdir()
    (out / "binding_classifier.pt").write_bytes(
        b"context-parsing-placeholder-not-a-model"
    )
    train, predict, _ = launcher.commands(data, out, "cpu", True)
    with run.commands["train-binding-classifier"].make_context(
        "train-binding-classifier", train[2:]
    ) as ctx:
        assert ctx.params["epochs"] == 5 and ctx.params["head_learning_rate"] == 5e-4
        assert (
            ctx.params["random_state"] == 42 and not ctx.params["fine_tune_hla_encoder"]
        )
        assert ctx.params["hidden_dims"] == "512,128"
    with run.commands["predict-binding-classifier"].make_context(
        "predict-binding-classifier", predict[2:]
    ) as ctx:
        assert ctx.params["allow_empty_boundary_flanks"] is True
        assert ctx.params["batch_size"] == 4096


def test_projection_preserves_score_strings_and_source_order(tmp_path):
    original = tmp_path / "test.csv"
    predictions = tmp_path / "pred.csv"
    original.write_text("mhc,pep,label\nA02_01,AAAAAAAA,1\nB07_02,BBBBBBBB,0\n")
    predictions.write_text(
        "mhc,pep,label,classifier_probability\nA02_01,AAAAAAAA,1,0.12345678901234567\nB07_02,BBBBBBBB,0,0.5\n"
    )
    commands = [
        sys.executable,
        str(ROOT / "scripts/data/export_scores.py"),
        "--predictions-csv",
        str(predictions),
        "--source-test-csv",
        str(original),
    ]
    a, b = tmp_path / "a.csv.gz", tmp_path / "b.csv.gz"
    for target in [a, b]:
        subprocess.run(commands + ["--out-gz", str(target)], check=True)
    assert a.read_bytes() == b.read_bytes()
    assert (
        pd.read_csv(a, dtype=str).classifier_probability.iloc[0]
        == "0.12345678901234567"
    )
    original.write_text("mhc,pep,label\nB07_02,BBBBBBBB,0\nA02_01,AAAAAAAA,1\n")
    bad = tmp_path / "mismatch.csv.gz"
    result = subprocess.run(commands + ["--out-gz", str(bad)], capture_output=True)
    assert result.returncode != 0 and not bad.exists()


def test_downloader_refuses_existing_bad_file(tmp_path, monkeypatch):
    downloader = module("data/download")
    target = tmp_path / "el_train.csv"
    target.write_text("not the released data")
    monkeypatch.setattr(
        sys, "argv", ["download", "--out-dir", str(tmp_path), "--verify-only"]
    )
    with pytest.raises(ValueError, match="preserved without overwrite"):
        downloader.main()
    assert target.read_text() == "not the released data"


def test_speed_summary_uses_mean_of_rates_and_peak_allocation(tmp_path):
    speed = module("speed/summarize")
    for framework in ("MUNIS", "FennOmix.MHC"):
        folder = tmp_path / framework
        folder.mkdir()
        report = {
            "framework": framework,
            "batch_size": 32,
            "dataset_csv": "pairs.csv",
            "runs": [
                {
                    "total_rows": 120,
                    "elapsed_seconds": t,
                    "peak_gpu_memory_bytes": t * 1024,
                }
                for t in (1, 2, 3)
            ],
        }
        (folder / "benchmark_summary.json").write_text(json.dumps(report))
    runs = speed.read_reports(tmp_path)
    summary = speed.summarize(runs)
    np.testing.assert_allclose(summary.mean_pairs_per_second, (120 + 60 + 40) / 3)
    assert summary.peak_gpu_memory_bytes.eq(3072).all()
    with pytest.raises(ValueError, match="three runs"):
        speed.summarize(runs.iloc[:-1])
    with pytest.raises(ValueError, match="equal input sizes"):
        speed.summarize(runs.assign(pairs=range(1, 7)))


def test_paired_classifier_features():
    import torch
    from fennomix_mhc.binding_classifier import PairClassifierHead

    h, p, left, right = (torch.randn(8, 480) for _ in range(4))
    pair = PairClassifierHead.build_pair_features(h, p)
    inputs = PairClassifierHead.build_pair_features(h, p, left, right)
    assert pair.shape == (8, 1922)
    assert inputs.shape == (8, 3362)
    torch.testing.assert_close(inputs[:, :1922], pair)
    torch.testing.assert_close(inputs[:, -480:], (left + right) / 2)
    assert PairClassifierHead(use_flanks=True)(h, p, left, right).shape == (8,)
