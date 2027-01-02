import io
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
import dataset_b as b  # noqa: E402
from eval_lesions import count, summarise  # noqa: E402

CARIES = "7 0.4 0.4 0.5 0.4 0.5 0.5"
FILLING = "1 0.1 0.1 0.2 0.1 0.2 0.2"


def test_only_caries_is_used():
    assert b.lesions(f"{FILLING}\n{CARIES}\n") == [[0.4, 0.4, 0.5, 0.5]]
    assert b.lesions(f"{FILLING}\n") == []


def test_small_lesion_grows_to_a_tooth_and_keeps_its_centre():
    [box] = b.tooth_boxes([[0.50, 0.50, 0.52, 0.52]], 1500, 1000)
    assert box == pytest.approx([0.46, 0.435, 0.56, 0.585])
    assert (box[2] - box[0]) * 1500 == pytest.approx((box[3] - box[1]) * 1000)


def test_large_lesion_is_not_made_smaller_and_box_stays_inside():
    assert b.tooth_boxes([[0, 0, 0.5, 0.5]], 100, 100) == [[0, 0, 0.5, 0.5]]
    assert min(b.tooth_boxes([[0, 0, 0.01, 0.01]], 100, 100)[0]) == 0


def test_lesions_of_one_tooth_are_merged():
    near = [[0.50, 0.50, 0.52, 0.52], [0.52, 0.52, 0.54, 0.54]]
    assert len(b.tooth_boxes(near, 100, 100)) == 1
    assert len(b.tooth_boxes([near[0], [0.8, 0.8, 0.82, 0.82]], 100, 100)) == 2


def test_manifest_keeps_patients_together_and_the_published_validation():
    labels = {("train", f"p{i:03}_F_30_{n:03}"): CARIES if i % 2 else FILLING
              for i in range(100) for n in range(3)}
    labels[("valid", "p200_M_40_001")] = CARIES
    rows = b.make_manifest(labels)
    splits = {}
    for row in rows:
        splits.setdefault(row["group"], set()).add(row["split"])
    assert all(len(s) == 1 for s in splits.values()) and splits["p200"] == {"val"}
    assert sum(s == {"test"} for s in splits.values()) == 16  # 15% of 50 and 50
    with pytest.raises(ValueError):
        b.make_manifest(labels | {("valid", "p001_F_30_009"): ""})


def test_frozen_manifest_has_no_patient_leakage():
    rows = b.read_csv(b.MANIFEST)
    groups = {s: {r["group"] for r in rows if r["split"] == s} for s in ("train", "val", "test")}
    assert not (groups["train"] & groups["val"] or groups["train"] & groups["test"]
                or groups["val"] & groups["test"])
    assert {r["file"] for r in rows if r["split"] == "val"} == {
        r["file"] for r in b.read_csv(b.VIEWS)}


def test_build_makes_photos_smaller(tmp_path):
    cv2 = pytest.importorskip("cv2")
    import numpy as np
    photo = cv2.imencode(".jpg", np.zeros((2000, 3000, 3), np.uint8))[1].tobytes()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr("images/valid/p1_F_30_001.jpg", photo)
        z.writestr("labels/valid/p1_F_30_001.txt", CARIES)
    with zipfile.ZipFile(buffer) as z:
        b.build(z, [{"file": "p1_F_30_001", "split": "val"}], tmp_path)
    assert cv2.imread(str(tmp_path / "images/val/p1_F_30_001.jpg")).shape == (853, 1280, 3)
    assert (tmp_path / "lesions/val/p1_F_30_001.txt").read_text() == (
        "0 0.450000 0.450000 0.100000 0.100000")


def test_lesion_is_found_when_its_centre_is_in_a_box():
    assert count([[0, 0, 10, 10], [50, 50, 5, 5]], [(5, 5), (6, 6), (90, 90)]) == (3, 2, 2, 1)
    result = summarise([("p1", (3, 2, 2, 1)), ("p2", (0, 0, 1, 0))])
    assert (result["recall"], result["precision"]) == (0.667, 0.333)
    assert result["healthy_photos_with_findings"] == 1 and result["patients"] == 2
    assert result["recall_95ci"] == [0.667, 0.667]
