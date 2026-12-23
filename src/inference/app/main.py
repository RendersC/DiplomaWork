"""Internal inference service: POST /detect (contract in docs/08-prototype.md, 8.3)."""
import os

# Must be set before OpenCV is loaded: a small file can unpack into a huge image.
os.environ.setdefault("OPENCV_IO_MAX_IMAGE_PIXELS", str(50_000_000))

from contextlib import asynccontextmanager  # noqa: E402

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from fastapi import FastAPI, File, HTTPException, Request, UploadFile  # noqa: E402

from . import quality  # noqa: E402
from .detector import Detector  # noqa: E402

MAX_BYTES = 10 * 1024 * 1024
SIGNATURES = (b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")


@asynccontextmanager
async def lifespan(app):
    # The service must not start without a model, so errors are not caught here.
    app.state.detector = Detector(os.environ.get("MODEL_PATH", "/models/best.onnx"),
                                  float(os.environ.get("CONFIDENCE_THRESHOLD", "0.25")))
    yield


app = FastAPI(title="CariesScan inference service", lifespan=lifespan)


def read_image(data):
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The photo is larger than 10 MB")
    if not data.startswith(SIGNATURES):
        raise HTTPException(415, "Only JPEG and PNG photos are supported")
    try:
        # IMREAD_COLOR also applies the EXIF rotation written by phone cameras.
        image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    except cv2.error:
        image = None
    if image is None:
        raise HTTPException(422, "The photo is damaged or too large")
    return image


@app.get("/health")
def health(request: Request):
    return {"status": "ok", "model_version": request.app.state.detector.version}


# A plain function: FastAPI runs it in a thread, so /health answers during inference.
@app.post("/detect")
def detect(request: Request, image: UploadFile = File()):
    photo = read_image(image.file.read(MAX_BYTES + 1))
    detector = request.app.state.detector
    result = {"quality": quality.check(photo), "model_version": detector.version, "findings": []}
    if result["quality"]["ok"]:
        result["findings"], result["timings_ms"] = detector.detect(photo)
    return result
