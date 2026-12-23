import collections
import io
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
import dataset_a as d  # noqa: E402

PATIENT = "anonymous_003-007-1214-00_1732862917124_Frontal_View"
PATIENT_OTHER_VIEW = "anonymous_003-007-1214-00_1732862999999_Mandibular_View"


def test_patient_code_defines_the_group():
    g = d.group_images([PATIENT, PATIENT_OTHER_VIEW, "anonymous_003_103_444_00_1728484210222_Frontal_View"])
    assert g[PATIENT] == ("p003-007-1214", "frontal")
    assert g[PATIENT_OTHER_VIEW] == ("p003-007-1214", "lower")
    assert len({group for group, _ in g.values()}) == 2


def test_timestamps_are_grouped_into_sessions():
    minute = 60_000
    names = [f"anonymous-frontalView-{t}" for t in (0, 9 * minute, 20 * minute)]
    groups = [d.group_images(names)[n][0] for n in names]
    assert groups[0] == groups[1] != groups[2]


def test_unknown_names_are_skipped():
    assert d.group_images(["anonymous-somebody"]) == {}


def test_assign_splits_is_deterministic():
    groups = {f"p{i}": (5, i % 3) for i in range(200)}
    assert d.assign_splits(groups) == d.assign_splits(dict(reversed(groups.items())))


def test_labels_are_validated_and_mapped_to_one_class():
    assert d.parse_label("3 0.5 0.5 0.1 0.2\n\n") == "0 0.5 0.5 0.1 0.2"
    for bad in ("0 1.5 0.5 0.1 0.1", "0 0.5 0.5 0 0.1", "0 0.5 0.5"):
        with pytest.raises(ValueError):
            d.parse_label(bad)


def test_build_writes_images_and_empty_labels(tmp_path):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr(f"B/train/images/{PATIENT}.jpg", b"jpg")
        z.writestr(f"B/train/yolo/{PATIENT}.txt", "0 0.5 0.5 0.1 0.1")
        z.writestr(f"B/test/images/{PATIENT_OTHER_VIEW}.jpg", b"jpg")
    with zipfile.ZipFile(buffer) as z:
        rows, skipped = d.make_manifest(z)
        d.build(z, rows, tmp_path)
    assert skipped == 0 and len({r["split"] for r in rows}) == 1
    split = rows[0]["split"]
    assert (tmp_path / "labels" / split / f"{PATIENT}.txt").read_text() == "0 0.5 0.5 0.1 0.1"
    assert (tmp_path / "labels" / split / f"{PATIENT_OTHER_VIEW}.txt").read_text() == ""


def test_photo_with_invalid_box_is_excluded_not_turned_into_a_negative(tmp_path):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr(f"B/test/images/{PATIENT}.jpg", b"jpg")
        z.writestr(f"B/test/yolo/{PATIENT}.txt", "0 0.5 0.5 0.1 0.1\n0 0.3 1.49 0.2 0.3")
        z.writestr(f"B/test/images/{PATIENT_OTHER_VIEW}.jpg", b"jpg")
    with zipfile.ZipFile(buffer) as z:
        rows, _ = d.make_manifest(z)
        written = d.build(z, rows, tmp_path)
    assert [r["file"] for r in written] == [PATIENT_OTHER_VIEW]
    assert not list(tmp_path.rglob(f"{PATIENT}.*"))
    assert [r["file"] for r in d.read_manifest(tmp_path / "excluded.csv")] == [PATIENT]


# --- the committed (frozen) manifest ---

def test_manifest_has_no_patient_leakage():
    splits = collections.defaultdict(set)
    for row in d.read_manifest():
        splits[row["group"]].add(row["split"])
    assert all(len(s) == 1 for s in splits.values())


def test_manifest_groups_match_file_names():
    rows = d.read_manifest()
    assert {r["file"]: (r["group"], r["view"]) for r in rows} == d.group_images(r["file"] for r in rows)


def test_manifest_is_balanced():
    rows = d.read_manifest()
    prevalence = sum(int(r["has_caries"]) for r in rows) / len(rows)
    for split, ratio in d.RATIOS.items():
        part = [r for r in rows if r["split"] == split]
        assert len(part) / len(rows) == pytest.approx(ratio, abs=0.01)
        assert sum(int(r["has_caries"]) for r in part) / len(part) == pytest.approx(prevalence, abs=0.02)
