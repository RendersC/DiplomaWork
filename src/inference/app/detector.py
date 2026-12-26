"""Caries detector: YOLO exported to ONNX, executed by ONNX Runtime."""
import hashlib
import time
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

CLASSES = ["caries"]
IOU_THRESHOLD = 0.7


def letterbox(image, size):
    """Resize with the aspect ratio kept and pad to size x size, as YOLO does in training."""
    height, width = image.shape[:2]
    scale = min(size / height, size / width)
    new_w, new_h = round(width * scale), round(height * scale)
    left, top = (size - new_w) // 2, (size - new_h) // 2
    canvas = np.full((size, size, 3), 114, np.uint8)
    canvas[top:top + new_h, left:left + new_w] = cv2.resize(image, (new_w, new_h))
    return canvas, scale, left, top


def decode(output, threshold, scale, left, top, width, height):
    """Turn raw YOLO output (4 + classes, candidates) into findings in photo pixels.

    A box is [x, y, width, height], where x and y are the top left corner.
    """
    boxes, scores = output[:4].T, output[4:].T
    classes, confidence = scores.argmax(1), scores.max(1)
    keep = confidence >= threshold
    boxes, classes, confidence = boxes[keep], classes[keep], confidence[keep]
    centre, size = boxes[:, :2], boxes[:, 2:]
    limits = [width, height]
    start = np.clip((centre - size / 2 - [left, top]) / scale, 0, limits)
    end = np.clip((centre + size / 2 - [left, top]) / scale, 0, limits)
    result = np.hstack([start, end - start])
    # NMSBoxes returns indices sorted by confidence.
    chosen = cv2.dnn.NMSBoxes(result.tolist(), confidence.tolist(), threshold, IOU_THRESHOLD)
    return [{"box": [round(float(v)) for v in result[i]], "class": CLASSES[classes[i]],
             "confidence": round(float(confidence[i]), 3)}
            for i in np.array(chosen, dtype=int).flatten()]


class Detector:
    def __init__(self, path, threshold):
        self.session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
        self.threshold = threshold
        self.version = "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]
        model_input = self.session.get_inputs()[0]
        self.input_name, self.size = model_input.name, model_input.shape[2]

    def detect(self, image):
        t0 = time.perf_counter()
        canvas, scale, left, top = letterbox(image, self.size)
        tensor = canvas[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255
        t1 = time.perf_counter()
        output = self.session.run(None, {self.input_name: tensor})[0][0]
        t2 = time.perf_counter()
        height, width = image.shape[:2]
        findings = decode(output, self.threshold, scale, left, top, width, height)
        t3 = time.perf_counter()
        steps = {"preprocess": t1 - t0, "inference": t2 - t1, "postprocess": t3 - t2}
        return findings, {name: round(value * 1000, 1) for name, value in steps.items()}
