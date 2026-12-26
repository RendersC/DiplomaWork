"""Train the caries detector on dataset A, evaluate it on the validation split, export ONNX.

    python ml/train.py --data data/a/data.yaml --project runs
    python ml/train.py --data data/a/data.yaml --project runs --resume   # after a disconnect

The test split is deliberately not touched here (see docs/09-verification-plan.md).
"""
import argparse
import hashlib
import json
from pathlib import Path

CONFIG = {
    "imgsz": 640,
    "epochs": 60,
    "patience": 15,
    "batch": 16,
    "seed": 2026,
    "deterministic": True,
}


def report(metrics, model_name, weights):
    """Validation metrics as a plain dict that is saved next to the weights."""
    box = metrics.box
    return {
        "model": model_name,
        "model_version": "sha256:" + hashlib.sha256(Path(weights).read_bytes()).hexdigest()[:12],
        "split": "val",
        "manifest": "dataset_a_v1",
        "config": CONFIG,
        "precision": round(float(box.mp), 4),
        "recall": round(float(box.mr), 4),
        "mAP50": round(float(box.map50), 4),
        "mAP50_95": round(float(box.map), 4),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", required=True)
    parser.add_argument("--model", default="yolo11s.pt")
    parser.add_argument("--project", default="runs")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    from ultralytics import YOLO  # imported here so that report() can be tested without it

    name = Path(args.model).stem
    run = Path(args.project).resolve() / name
    last = run / "weights" / "last.pt"
    if args.resume:
        import torch
        # After the last epoch the optimizer is removed from the file: nothing to continue,
        # only the export and the evaluation below are left.
        if torch.load(last, map_location="cpu", weights_only=False).get("optimizer"):
            YOLO(last).train(resume=True)
    else:
        YOLO(args.model).train(data=args.data, project=str(run.parent), name=name,
                               exist_ok=True, **CONFIG)

    best = run / "weights" / "best.pt"
    model = YOLO(best)
    onnx = Path(model.export(format="onnx", imgsz=CONFIG["imgsz"], simplify=False))
    # The exported file is evaluated, because it is what the inference service runs.
    metrics = YOLO(onnx, task="detect").val(data=args.data, split="val", imgsz=CONFIG["imgsz"],
                                            batch=1)
    result = report(metrics, name, onnx)
    (run / "metrics_val.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
