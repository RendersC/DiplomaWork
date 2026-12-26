import cv2
import numpy as np
import onnx
import pytest
from fastapi.testclient import TestClient
from onnx import TensorProto, helper

from app import quality
from app.detector import decode
from app.main import app

SIZE = 640


@pytest.fixture
def client(tmp_path, monkeypatch):
    """The service with a tiny ONNX model that always returns the same three candidates."""
    output = np.zeros((1, 5, 4), np.float32)
    output[0, :, 0] = [320, 320, 100, 50, 0.9]
    output[0, :, 1] = [322, 321, 100, 50, 0.8]   # duplicate of the first, removed by NMS
    output[0, :, 2] = [100, 300, 40, 40, 0.1]    # below the threshold
    graph = helper.make_graph(
        [helper.make_node("Constant", [], ["output0"], value=onnx.numpy_helper.from_array(output))],
        "fixed", [helper.make_tensor_value_info("images", TensorProto.FLOAT, [1, 3, SIZE, SIZE])],
        [helper.make_tensor_value_info("output0", TensorProto.FLOAT, output.shape)])
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 17)])
    model.ir_version = 9
    onnx.save(model, tmp_path / "model.onnx")
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "model.onnx"))
    with TestClient(app) as client:
        yield client


def photo(width=1280, height=640, ext=".jpg", blur=False):
    image = np.random.default_rng(0).integers(0, 255, (height, width, 3), np.uint8)
    if blur:
        image = cv2.GaussianBlur(image, (0, 0), 25)
    return cv2.imencode(ext, image)[1].tobytes()


def post(client, data):
    return client.post("/detect", files={"image": ("photo.jpg", data)})


@pytest.mark.parametrize("ext", [".jpg", ".png"])
def test_box_is_returned_in_photo_pixels(client, ext):
    body = post(client, photo(ext=ext)).json()
    # 1280x640 is scaled by 0.5 and padded by 160 px at the top.
    assert body["findings"] == [{"box": [540, 270, 200, 100], "class": "caries", "confidence": 0.9}]
    assert body["quality"]["ok"] and body["quality"]["width"] == 1280
    assert body["model_version"].startswith("sha256:")
    assert set(body["timings_ms"]) == {"preprocess", "inference", "postprocess"}


@pytest.mark.parametrize("data, reason", [
    (photo(blur=True), "blurry"),
    (photo(200, 200), "low_resolution"),
])
def test_unusable_photo_is_rejected_without_detection(client, data, reason):
    body = post(client, data).json()
    assert body["quality"]["reason"] == reason and not body["quality"]["ok"]
    assert body["findings"] == [] and "timings_ms" not in body


@pytest.mark.parametrize("data, status", [
    (b"GIF89a", 415),
    (b"", 415),
    (b"\xff\xd8\xff" + b"0" * 100, 422),
    (b"\xff\xd8\xff" + b"0" * (10 * 1024 * 1024), 413),
    (cv2.imencode(".png", np.zeros((8000, 8000), np.uint8))[1].tobytes(), 422),
])
def test_invalid_files(client, data, status):
    assert post(client, data).status_code == status


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_service_does_not_start_without_a_model(monkeypatch):
    monkeypatch.setenv("MODEL_PATH", "missing.onnx")
    with pytest.raises(Exception), TestClient(app):
        pass


def test_box_is_cut_at_the_photo_border():
    output = np.array([[10, 630, 40, 40, 0.9]], np.float32).T
    assert decode(output, 0.25, 1, 0, 0, 640, 640)[0]["box"] == [0, 610, 30, 30]


def test_no_candidates():
    assert decode(np.zeros((5, 3), np.float32), 0.25, 1, 0, 0, 640, 640) == []


def test_blur_score_does_not_depend_on_resolution():
    small = cv2.resize(cv2.imdecode(np.frombuffer(photo(), np.uint8), 1), (640, 320),
                       interpolation=cv2.INTER_AREA)
    large = cv2.resize(small, (2560, 1280), interpolation=cv2.INTER_NEAREST)
    assert quality.blur_score(large) == pytest.approx(quality.blur_score(small), rel=0.05)
