"""How many lesions of dataset B (AlphaDent, validation part) a detector finds, by photo view.

    python ml/eval_lesions.py --data data/b --model models/best.onnx

Dataset B marks the lesion and the detector marks the tooth, so IoU does not fit. A lesion is
found when its centre is inside a finding; a finding is correct when it contains the centre of a
lesion. Large boxes make this easier, so the median size of a finding is reported too.
"""
import argparse
import json
import random
import statistics
import sys
from pathlib import Path

from dataset_b import MANIFEST, VIEWS, read_csv

THRESHOLDS = [0.05, 0.10, 0.18, 0.25]
RESAMPLES = 1000


def contains(box, point):
    return box[0] <= point[0] <= box[0] + box[2] and box[1] <= point[1] <= box[1] + box[3]


def count(found, centres):
    """(lesions, lesions found, findings, correct findings) of one photo."""
    return (len(centres), sum(any(contains(b, c) for b in found) for c in centres),
            len(found), sum(any(contains(b, c) for c in centres) for b in found))


def share(part, total):
    return round(part / total, 3) if total else None


def interval(photos):
    """95% bootstrap interval of the share of found lesions; whole patients are resampled."""
    patients = {}
    for name, numbers in photos:
        patients.setdefault(name, []).append(numbers)
    rng, groups, shares = random.Random(2026), list(patients.values()), []
    for _ in range(RESAMPLES):
        sample = [n for group in rng.choices(groups, k=len(groups)) for n in group]
        if total := sum(n[0] for n in sample):
            shares.append(sum(n[1] for n in sample) / total)
    shares.sort()
    return [round(shares[int(len(shares) * q)], 3) for q in (0.025, 0.975)] if shares else None


def summarise(photos):
    """photos: [(patient, count(...))]"""
    lesions, hit, found, correct = (sum(n[i] for _, n in photos) for i in range(4))
    sick = [n for _, n in photos if n[0]]
    return {
        "photos": len(photos), "patients": len({name for name, _ in photos}),
        "lesions": lesions, "lesions_found": hit, "recall": share(hit, lesions),
        "recall_95ci": interval(photos),
        "findings": found, "correct_findings": correct, "precision": share(correct, found),
        "caries_photos": len(sick), "caries_photos_with_findings": sum(n[2] > 0 for n in sick),
        "healthy_photos_with_findings": sum(n[2] > 0 for _, n in photos if not n[0]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=Path("data/b"))
    parser.add_argument("--model", required=True)
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "inference"))
    import cv2
    from app.detector import Detector

    detector = Detector(args.model, min(THRESHOLDS))
    views = {row["file"]: row["view"] for row in read_csv(VIEWS)}
    photos, sizes = [], []
    for row in read_csv(MANIFEST):
        if row["split"] != "val":
            continue
        image = cv2.imread(str(args.data / "images" / "val" / f"{row['file']}.jpg"))
        height, width = image.shape[:2]
        lines = (args.data / "lesions" / "val" / f"{row['file']}.txt").read_text().splitlines()
        centres = [(float(x) * width, float(y) * height) for _, x, y, _, _ in map(str.split, lines)]
        findings = detector.detect(image)[0]
        sizes += [f["box"][2] * f["box"][3] / (width * height) for f in findings]
        photos.append((views[row["file"]], row["group"], findings, centres))

    def at(threshold, view=None):
        return summarise([
            (group, count([f["box"] for f in findings if f["confidence"] >= threshold], centres))
            for v, group, findings, centres in photos if view in (None, v)])

    print(json.dumps({
        "dataset": "AlphaDent", "split": "val", "model_version": detector.version,
        "image_size": detector.size,
        "median_finding_area": round(statistics.median(sizes), 4) if sizes else None,
        "thresholds": {str(t): {"total": at(t)} | {v: at(t, v) for v in ("front", "side", "chewing")}
                       for t in THRESHOLDS},
    }, indent=2))


if __name__ == "__main__":
    main()
