import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from eval_views import count_correct, iou, summarise  # noqa: E402


def test_iou():
    assert iou([0, 0, 10, 10], [0, 0, 10, 10]) == 1
    assert iou([0, 0, 10, 10], [5, 0, 10, 10]) == 50 / 150
    assert iou([0, 0, 10, 10], [20, 20, 5, 5]) == 0


def test_a_labelled_box_is_counted_once():
    label = [0, 0, 10, 10]
    assert count_correct([[0, 0, 10, 10], [1, 0, 10, 10]], [label]) == 1
    assert count_correct([[50, 50, 10, 10]], [label]) == 0
    assert count_correct([], [label]) == 0


def test_summary():
    result = summarise([(2, 1, 1), (1, 0, 0), (0, 1, 0)])
    assert (result["precision"], result["recall"]) == (0.333, 0.5)
    assert result["healthy_photos_with_findings"] == 1
    assert summarise([(0, 0, 0)])["precision"] is None
