"""Dataset A (Zenodo 10.5281/zenodo.14827784, CC BY 4.0): patient-level split and YOLO export.

The published train/valid/test split was made per image, so photos of one patient occur in
several splits. This module builds a split in which a patient belongs to exactly one part.

    python ml/dataset_a.py split "Benchmarking Dataset.zip"        # creates the manifest (once)
    python ml/dataset_a.py build "Benchmarking Dataset.zip" data/a  # writes the YOLO folders
"""
import argparse
import collections
import csv
import hashlib
import random
import re
import zipfile
from pathlib import Path, PurePosixPath

ARCHIVE_MD5 = "852520f16faf65f4704ee06bd82561fa"
MANIFEST = Path(__file__).parent / "splits" / "dataset_a_v1.csv"
FIELDS = ["file", "split", "group", "view", "has_caries"]
RATIOS = {"train": 0.70, "val": 0.15, "test": 0.15}
SEED = 2026
SESSION_GAP_MS = 10 * 60 * 1000

# anonymous_003-007-1214-00_1732862917124_Frontal_View  -> patient code 003-007-1214
WITH_PATIENT = re.compile(r"^anonymous_(\d+)[-_](\d+)[-_](\d+)[-_]\d+_\d+_(\w+)_View$")
# anonymous-frontalView-1726821735681                   -> no patient code, only a timestamp
WITH_TIME = re.compile(r"^anonymous-(\w+)View-(\d+)$")
VIEWS = {
    "frontal": "frontal",
    "left_lateral": "left", "leftlateral": "left",
    "right_lateral": "right", "rightlateral": "right",
    "mandibular": "lower",
    "maxillary_occlusal": "upper", "maxillary": "upper",
}


def group_images(stems):
    """Return {stem: (group, view)}. Files that match neither name pattern are left out.

    Photos without a patient code are grouped into sessions: a pause longer than
    SESSION_GAP_MS starts a new one. A session may hold two patients (safe: they stay
    together), but one patient is not divided unless their photos are > 10 minutes apart.
    """
    result, timed = {}, []
    for stem in stems:
        if m := WITH_PATIENT.match(stem):
            result[stem] = ("p" + "-".join(m.group(1, 2, 3)), VIEWS[m.group(4).lower()])
        elif m := WITH_TIME.match(stem):
            timed.append((int(m.group(2)), stem, VIEWS[m.group(1).lower()]))
    session, previous = 0, None
    for time, stem, view in sorted(timed):
        if previous is None or time - previous > SESSION_GAP_MS:
            session += 1
        previous = time
        result[stem] = (f"s{session:03d}", view)
    return result


def assign_splits(groups, seed=SEED):
    """Assign whole groups to splits. `groups` is {group: (images, images with caries)}.

    Groups are shuffled within strata of equal (images, positives); each goes to the split
    that is furthest below its target, so sizes and caries prevalence stay balanced.
    """
    strata = collections.defaultdict(list)
    for name in sorted(groups):
        strata[groups[name]].append(name)
    rng = random.Random(seed)
    filled = dict.fromkeys(RATIOS, 0)
    total, result = 0, {}
    for (images, _), names in sorted(strata.items()):
        rng.shuffle(names)
        for name in names:
            total += images
            split = max(RATIOS, key=lambda s: RATIOS[s] * total - filled[s])
            filled[split] += images
            result[name] = split
    return result


def read_archive(archive):
    """Return ({stem: image path}, {stem: YOLO label path}) for the archive members."""
    images, labels = {}, {}
    for info in archive.infolist():
        path = PurePosixPath(info.filename)
        if path.parent.name == "images" and path.suffix.lower() == ".jpg":
            images[path.stem] = info
        elif path.parent.name == "yolo" and path.suffix == ".txt":
            labels[path.stem] = info
    return images, labels


def make_manifest(archive):
    images, labels = read_archive(archive)
    grouped = group_images(images)
    positive = {stem for stem in grouped if stem in labels and labels[stem].file_size > 0}
    counts = collections.defaultdict(lambda: [0, 0])
    for stem, (group, _) in grouped.items():
        counts[group][0] += 1
        counts[group][1] += stem in positive
    splits = assign_splits({g: tuple(c) for g, c in counts.items()})
    rows = [
        {"file": stem, "split": splits[group], "group": group, "view": view,
         "has_caries": int(stem in positive)}
        for stem, (group, view) in sorted(grouped.items())
    ]
    return rows, len(images) - len(rows)


def parse_label(text):
    """Validate YOLO label text and map every class to 0 ("caries")."""
    lines = []
    for line in text.splitlines():
        if not line.strip():
            continue
        _, *box = line.split()
        if len(box) != 4:
            raise ValueError(f"expected 4 box values: {line!r}")
        x, y, w, h = map(float, box)
        if not (0 <= x <= 1 and 0 <= y <= 1 and 0 < w <= 1 and 0 < h <= 1):
            raise ValueError(f"box is outside the image: {line!r}")
        lines.append(" ".join(["0", *box]))
    return "\n".join(lines)


def build(archive, rows, out):
    """Write out/{images,labels}/{split}/ and out/data.yaml. No caries = empty label file.

    Some published labels have boxes outside the image. Such a photo is left out completely,
    because dropping only its boxes would teach the model that the photo shows no caries.
    Returns the rows that were written; the others are listed in out/excluded.csv.
    """
    images, labels = read_archive(archive)
    out = Path(out)
    written, excluded = [], []
    for row in rows:
        stem, split = row["file"], row["split"]
        text = archive.read(labels[stem]).decode() if stem in labels else ""
        try:
            label = parse_label(text)
        except ValueError:
            excluded.append(row)
            continue
        written.append(row)
        for kind in ("images", "labels"):
            (out / kind / split).mkdir(parents=True, exist_ok=True)
        (out / "images" / split / f"{stem}.jpg").write_bytes(archive.read(images[stem]))
        (out / "labels" / split / f"{stem}.txt").write_text(label)
    write_manifest(excluded, out / "excluded.csv")
    (out / "data.yaml").write_text(
        f"path: {out.resolve().as_posix()}\ntrain: images/train\nval: images/val\n"
        "test: images/test\nnames:\n  0: caries\n"
    )
    return written


def read_manifest(path=MANIFEST):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summary(rows):
    lines = ["split  images  with caries  groups"]
    for split in RATIOS:
        part = [r for r in rows if r["split"] == split]
        positives = sum(int(r["has_caries"]) for r in part)
        lines.append(f"{split:5}  {len(part):6}  {positives:5} ({positives / len(part):.1%})"
                     f"  {len({r['group'] for r in part}):6}")
    return "\n".join(lines)


def check_md5(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "md5").hexdigest() != ARCHIVE_MD5:
            raise SystemExit("MD5 mismatch: download the archive again")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["split", "build"])
    parser.add_argument("archive")
    parser.add_argument("out", nargs="?", default="data/a")
    args = parser.parse_args()
    check_md5(args.archive)
    with zipfile.ZipFile(args.archive) as archive:
        if args.command == "build":
            manifest = read_manifest()
            rows = build(archive, manifest, args.out)
            print("photos excluded because of invalid boxes:", len(manifest) - len(rows))
        else:
            if MANIFEST.exists():
                raise SystemExit(f"{MANIFEST} is frozen; use a new version for a new split")
            rows, skipped = make_manifest(archive)
            write_manifest(rows)
            print("skipped files (name has no patient code or timestamp):", skipped)
    print(summary(rows))


def write_manifest(rows, path=MANIFEST):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
