"""Dataset B (AlphaDent, Zenodo 10.5281/zenodo.16582489, CC BY 4.0): split and YOLO export.

    python ml/dataset_b.py split AlphaDent.zip           # creates the manifest (once)
    python ml/dataset_b.py build AlphaDent.zip data/b    # writes the YOLO folders

Dataset A has a box around the whole tooth, AlphaDent has a mask of the lesion only. One model
cannot learn both, so a lesion is turned into a box of about the size of a tooth (tooth_boxes).
The original lesion boxes are kept in lesions/ and are used for the evaluation (eval_lesions.py).
"""
import argparse
import collections
import csv
import hashlib
import random
import re
import zipfile
from pathlib import Path, PurePosixPath

ARCHIVE_MD5 = "196953cd74e92240ddc77f433af80386"
SPLITS = Path(__file__).parent / "splits"
MANIFEST = SPLITS / "dataset_b_v1.csv"
VIEWS = SPLITS / "dataset_b_val_views.csv"  # set by eye, only for the validation part
FIELDS = ["file", "split", "group", "has_caries"]
CARIES = range(3, 9)  # classes 0-2 are abrasion, filling and crown
TEST_SHARE = 0.15
SEED = 2026
# Typical side of a tooth as a share of the longer side of the photo, close to the median box of
# the detector trained on dataset A (0.115).
TOOTH = 0.10
SAME_TOOTH_IOU = 0.4
LONG_SIDE = 1280  # the originals have 15 megapixels, which makes the training slow


def patient(stem):
    """p002_F_52_001 -> p002"""
    return re.match(r"^(p\d+)_", stem).group(1)


def lesions(text):
    """Caries polygons of one label file as boxes [x1, y1, x2, y2], shares of the photo size."""
    boxes = []
    for line in text.splitlines():
        name, *values = line.split()
        if int(name) not in CARIES:
            continue
        x = [min(max(float(v), 0), 1) for v in values[0::2]]
        y = [min(max(float(v), 0), 1) for v in values[1::2]]
        if max(x) > min(x) and max(y) > min(y):
            boxes.append([min(x), min(y), max(x), max(y)])
    return boxes


def overlap(a, b):
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    common = max(w, 0) * max(h, 0)
    return common / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - common)


def tooth_boxes(boxes, width, height):
    """Grow every lesion to the size of a tooth; lesions of one tooth become one box.

    An approximation: the real border of the tooth is not known.
    """
    side = TOOTH * max(width, height)
    teeth = []
    for x1, y1, x2, y2 in boxes:
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        w, h = max(x2 - x1, side / width), max(y2 - y1, side / height)
        box = [max(cx - w / 2, 0), max(cy - h / 2, 0), min(cx + w / 2, 1), min(cy + h / 2, 1)]
        while same := next((t for t in teeth if overlap(t, box) >= SAME_TOOTH_IOU), None):
            teeth.remove(same)
            box = [min(box[0], same[0]), min(box[1], same[1]),
                   max(box[2], same[2]), max(box[3], same[3])]
        teeth.append(box)
    return teeth


def to_yolo(boxes):
    return "\n".join(f"0 {(a + c) / 2:.6f} {(b + d) / 2:.6f} {c - a:.6f} {d - b:.6f}"
                     for a, b, c, d in boxes)


def make_manifest(labels):
    """labels: {(published part, stem): text}. The published validation part stays validation.

    The published test part has no labels, so our test part is taken from the published train
    part, by patient, with an equal share of patients with and without caries.
    """
    positive = {stem: bool(lesions(text)) for (_, stem), text in labels.items()}
    patients = collections.defaultdict(list)
    for part, stem in labels:
        patients[patient(stem)].append((part, stem))
    mixed = [p for p, files in patients.items() if len({part for part, _ in files}) > 1]
    if mixed:
        raise ValueError(f"patients in two published parts: {mixed}")
    split = {p: "val" for p, files in patients.items() if files[0][0] == "valid"}
    rng = random.Random(SEED)
    for sick in (True, False):
        group = sorted(p for p, files in patients.items()
                       if p not in split and any(positive[s] for _, s in files) == sick)
        rng.shuffle(group)
        limit = round(len(group) * TEST_SHARE)
        split |= {p: "test" if n < limit else "train" for n, p in enumerate(group)}
    return [{"file": stem, "split": split[patient(stem)], "group": patient(stem),
             "has_caries": int(positive[stem])} for _, stem in sorted(labels, key=lambda k: k[1])]


def read_labels(archive):
    paths = (PurePosixPath(name) for name in archive.namelist())
    return {(p.parent.name, p.stem): archive.read(str(p)).decode()
            for p in paths if p.parts[0] == "labels" and p.suffix == ".txt"}


def build(archive, rows, out):
    """Write out/{images,labels,lesions}/{split}/ and out/data.yaml."""
    import cv2
    import numpy as np

    out = Path(out)
    for row in rows:
        stem, split = row["file"], row["split"]
        part = "valid" if split == "val" else "train"
        boxes = lesions(archive.read(f"labels/{part}/{stem}.txt").decode())
        image = cv2.imdecode(np.frombuffer(archive.read(f"images/{part}/{stem}.jpg"), np.uint8),
                             cv2.IMREAD_COLOR)
        height, width = image.shape[:2]
        scale = LONG_SIDE / max(height, width)
        if scale < 1:
            image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        for kind in ("images", "labels", "lesions"):
            (out / kind / split).mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(out / "images" / split / f"{stem}.jpg"), image)
        (out / "labels" / split / f"{stem}.txt").write_text(
            to_yolo(tooth_boxes(boxes, width, height)))
        (out / "lesions" / split / f"{stem}.txt").write_text(to_yolo(boxes))
    (out / "data.yaml").write_text(
        f"path: {out.resolve().as_posix()}\ntrain: images/train\nval: images/val\n"
        "test: images/test\nnames:\n  0: caries\n")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_manifest(rows, path=MANIFEST):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def summary(rows):
    lines = ["split  images  with caries  patients"]
    for split in ("train", "val", "test"):
        part = [r for r in rows if r["split"] == split]
        positives = sum(int(r["has_caries"]) for r in part)
        lines.append(f"{split:5}  {len(part):6}  {positives:5} ({positives / len(part):.1%})"
                     f"  {len({r['group'] for r in part}):8}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["split", "build"])
    parser.add_argument("archive")
    parser.add_argument("out", nargs="?", default="data/b")
    args = parser.parse_args()
    with open(args.archive, "rb") as f:
        if hashlib.file_digest(f, "md5").hexdigest() != ARCHIVE_MD5:
            raise SystemExit("MD5 mismatch: download the archive again")
    with zipfile.ZipFile(args.archive) as archive:
        if args.command == "build":
            rows = read_csv(MANIFEST)
            # The test part is not unpacked, so it cannot be used by mistake before DIP-35.
            build(archive, [r for r in rows if r["split"] != "test"], args.out)
        else:
            if MANIFEST.exists():
                raise SystemExit(f"{MANIFEST} is frozen; use a new version for a new split")
            rows = make_manifest(read_labels(archive))
            write_manifest(rows)
    print(summary(rows))


if __name__ == "__main__":
    main()
