"""Train the caries detector, evaluate it on the validation split, export ONNX.

    python ml/train.py --data data/a/data.yaml --project runs
    python ml/train.py --data data/a/data.yaml --project runs --resume   # after a disconnect
    python ml/train.py --data data/a data/b --name ab_960 --imgsz 960    # two datasets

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


def combine(folders, path):
    """Write a data.yaml that trains and validates on several dataset folders."""
    lines = [f"{split}:\n" + "".join(f"  - {Path(f).resolve().as_posix()}/images/{split}\n"
                                     for f in folders) for split in ("train", "val")]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(lines) + "names:\n  0: caries\n")
    return path


def report(metrics, model_name, weights, config=CONFIG, manifests=("dataset_a_v1",)):
    """Validation metrics as a plain dict that is saved next to the weights."""
    box = metrics.box
    return {
        "model": model_name,
        "model_version": "sha256:" + hashlib.sha256(Path(weights).read_bytes()).hexdigest()[:12],
        "split": "val",
        "manifest": " + ".join(manifests),
        "config": config,
        "precision": round(float(box.mp), 4),
        "recall": round(float(box.mr), 4),
        "mAP50": round(float(box.map50), 4),
        "mAP50_95": round(float(box.map), 4),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", nargs="+", required=True,
                        help="data.yaml, or the folders of several datasets (a b)")
    parser.add_argument("--model", default="yolo11s.pt")
    parser.add_argument("--project", default="runs")
    parser.add_argument("--name", help="folder of the run, default: name of the model")
    parser.add_argument("--imgsz", type=int, default=CONFIG["imgsz"])
    parser.add_argument("--batch", type=int, default=CONFIG["batch"])
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    from ultralytics import YOLO  # imported here so that report() can be tested without it

    config = CONFIG | {"imgsz": args.imgsz, "batch": args.batch}
    name = args.name or Path(args.model).stem
    run = Path(args.project).resolve() / name
    last = run / "weights" / "last.pt"
    data, manifests = args.data[0], ["dataset_a_v1"]
    if len(args.data) > 1:
        # Next to the datasets and not in the run folder: the paths change with every session.
        data = str(combine(args.data, Path(args.data[0]).resolve().parent / "combined.yaml"))
        manifests = [f"dataset_{Path(folder).name}_v1" for folder in args.data]
    if args.resume:
        import torch
        # After the last epoch the optimizer is removed from the file: nothing to continue,
        # only the export and the evaluation below are left.
        if torch.load(last, map_location="cpu", weights_only=False).get("optimizer"):
            YOLO(last).train(resume=True)
    else:
        YOLO(args.model).train(data=data, project=str(run.parent), name=name,
                               exist_ok=True, **config)

    best = run / "weights" / "best.pt"
    model = YOLO(best)
    onnx = Path(model.export(format="onnx", imgsz=args.imgsz, simplify=False))
    # The exported file is evaluated, because it is what the inference service runs.
    metrics = YOLO(onnx, task="detect").val(data=data, split="val", imgsz=args.imgsz, batch=1)
    result = report(metrics, name, onnx, config, manifests)
    (run / "metrics_val.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
