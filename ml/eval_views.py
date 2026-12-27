"""Precision and recall for each photo view on the validation split.

    python ml/eval_views.py --images data/a/images/val --labels data/a/labels/val --model models/best.onnx

Runs the same detector code as the inference service. A finding is correct when it overlaps a
labelled box that is not taken yet with IoU >= 0.5. The test split is not used here.
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dataset_a import parse_label, read_manifest

VIEWS = ["lower", "upper", "right", "left", "frontal"]


def iou(a, b):
    """Boxes are [x, y, width, height]."""
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    common = max(w, 0) * max(h, 0)
    return common / (a[2] * a[3] + b[2] * b[3] - common)


def count_correct(found, labelled, threshold=0.5):
    """Number of correct findings; `found` is sorted by confidence."""
    free, correct = list(labelled), 0
    for box in found:
        best = max(free, key=lambda other: iou(box, other), default=None)
        if best is not None and iou(box, best) >= threshold:
            free.remove(best)
            correct += 1
    return correct


def summarise(photos):
    """photos: [(found, labelled, correct)], one tuple of numbers for each photo."""
    found, labelled, correct = (sum(p[i] for p in photos) for i in range(3))
    return {
        "photos": len(photos),
        "photos_with_caries": sum(p[1] > 0 for p in photos),
        "boxes": labelled,
        "found": found,
        "correct": correct,
        "precision": round(correct / found, 3) if found else None,
        "recall": round(correct / labelled, 3) if labelled else None,
        "healthy_photos_with_findings": sum(p[1] == 0 and p[0] > 0 for p in photos),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--threshold", type=float, default=0.18)
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "inference"))
    import cv2
    from app.detector import Detector

    detector = Detector(args.model, args.threshold)

    def evaluate(row):
        text = (args.labels / f"{row['file']}.txt").read_text()
        try:
            lines = parse_label(text).splitlines()
        except ValueError:
            return None  # excluded from training and evaluation, see dataset_a.build
        image = cv2.imread(str(args.images / f"{row['file']}.jpg"))
        height, width = image.shape[:2]
        labelled = []
        for line in lines:
            _, x, y, w, h = map(float, line.split())
            labelled.append([(x - w / 2) * width, (y - h / 2) * height, w * width, h * height])
        found = [f["box"] for f in detector.detect(image)[0]]
        return row["view"], (len(found), len(labelled), count_correct(found, labelled))

    rows = [r for r in read_manifest() if r["split"] == "val"]
    with ThreadPoolExecutor(2) as pool:
        results = [r for r in pool.map(evaluate, rows) if r]
    views = {view: summarise([p for v, p in results if v == view]) for view in VIEWS}
    print(json.dumps({"split": "val", "model_version": detector.version,
                      "threshold": args.threshold, "iou": 0.5, "views": views,
                      "total": summarise([p for _, p in results])}, indent=2))


if __name__ == "__main__":
    main()
