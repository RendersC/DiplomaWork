# ADR 0001. Serve the model in a separate ONNX Runtime service

Status: accepted, 22.12.2026 (DIP-20). Comparison with scores: [05](../05-technology-comparison.md) §5.2.

**Context.** The detector must analyse a photo in at most 1 s (p95) on 4 vCPU without a GPU
(NFR-1), while other API requests stay under 300 ms (NFR-4). The model will be replaced several
times during the project (FR-5, NFR-7).

**Decision.** A stateless FastAPI service with ONNX Runtime and one endpoint, `POST /detect`.
It also checks the photo quality. It does not store photos and is not reachable from outside.

**Alternatives**

| Alternative | Why not |
|---|---|
| PyTorch model inside the Celery worker | Simplest: no network call. But every worker process holds its own copy of the model, the backend image grows by the PyTorch libraries, and a new model means a new backend release. Kept as baseline B3 in the performance experiment. |
| NVIDIA Triton | Built for GPU servers and many models; too heavy for one CPU model. |

**Consequences**
- (+) The model is replaced by changing one file; the service can be tested and scaled alone.
- (−) One more container and a network call; the worker needs a timeout and retries (ADR 0002).
- (−) Pre- and post-processing is our own code, so it can differ from the training library. Checked
  on 2 images with a standard YOLO model: same objects, boxes differ by at most 0.4 px.

**To verify:** RQ2 measures whether the service is worth its cost ([09](../09-verification-plan.md) §9.4).
