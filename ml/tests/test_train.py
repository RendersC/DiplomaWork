import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parents[1]))
import train  # noqa: E402


def test_report_names_the_split_and_model_version(tmp_path):
    weights = tmp_path / "best.onnx"
    weights.write_bytes(b"model")
    metrics = SimpleNamespace(box=SimpleNamespace(mp=0.81234, mr=0.7, map50=0.75, map=0.4))
    result = train.report(metrics, "yolo11s", weights)
    assert result["split"] == "val"
    assert result["precision"] == 0.8123 and result["mAP50"] == 0.75
    assert result["model_version"].startswith("sha256:")
