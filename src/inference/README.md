# Inference service

Checks the quality of a photo and detects caries. It is internal (called by the worker), has no
state and does not store photos. Contract: [docs/08-prototype.md](../../docs/08-prototype.md) §8.3.

## Run (Python 3.13)

```
pip install -r requirements-dev.txt
python -m pytest
MODEL_PATH=best.onnx uvicorn app.main:app --port 8001
curl -F image=@photo.jpg http://localhost:8001/detect
```

Docker, with `best.onnx` in the folder `models`:

```
docker build -t cariesscan-inference .
docker run -p 8001:8001 -v ./models:/models:ro cariesscan-inference
```

The model is not in Git; it is produced by the training in `ml/`.

| Variable | Default | Meaning |
|---|---|---|
| `MODEL_PATH` | `/models/best.onnx` | YOLO model exported to ONNX, one class |
| `CONFIDENCE_THRESHOLD` | `0.18` | Highest F2 on the validation split, see [ml/README.md](../../ml/README.md) |

## Responses

| Status | When |
|---|---|
| 200 | `quality.ok` is false (`blurry`, `low_resolution`) or the photo was analysed |
| 413 / 415 / 422 | Larger than 10 MB / not JPEG or PNG / damaged or over 50 megapixels |

A box is `[x, y, width, height]` in pixels of the photo after EXIF rotation.
