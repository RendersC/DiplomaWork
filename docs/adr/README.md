# Architecture Decision Records

| ADR | Decision | Status |
|---|---|---|
| [0001](0001-separate-inference-service.md) | Serve the model in a separate ONNX Runtime service | Accepted |
| [0002](0002-asynchronous-analysis.md) | Analyse photos in a background job; the browser polls the status | Accepted |
| [0003](0003-photo-storage.md) | Private S3 storage; SeaweedFS instead of MinIO | Accepted |
| [0004](0004-patient-level-split.md) | Own patient-level split instead of the published one | Accepted |
| [0005](0005-llm-baseline-model.md) | Replace the deprecated LLM baseline model | Proposed |

The full comparison of technologies with scores is in [05](../05-technology-comparison.md).
