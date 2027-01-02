# 7. Architecture and Diagrams

Version of 24.12.2026 (DIP-29). It describes the implemented system; parts that do not exist yet are marked
*planned*. Decisions with alternatives: [ADRs](adr/README.md). Which concern each view answers:
[13](13-standards-check.md) §13.2.

Editable sources (PlantUML): [diagrams/src](../diagrams/src). Rendered: [diagrams/export](../diagrams/export).
To render: `plantuml -o ../export diagrams/src/*.puml`.

## 7.1 System context

![system-context](../diagrams/export/system-context.png)

- **Purpose:** the border of the system and who exchanges data with it.
- **Elements:** patient and administrator; the dentist only sees what the patient shows. Open datasets are used
  offline. The LLM provider is dashed: it is not connected in the MVP.
- **Alternatives:** the first version had an e-mail service and sent the photo to the LLM. E-mail is not needed by any
  requirement. Sending photos abroad would need a separate consent, so the plan is to send findings only.
- **Implementation:** no outgoing connection from the platform exists in `docker-compose.yml` or the code.

## 7.2 Use cases

![use-case](../diagrams/export/use-case.png)

- **Purpose:** what each role can do; the base for the backlog ([06](06-requirements.md) §6.6).
- **Elements:** an upload always includes consent, the quality check and detection, so detection never runs on an
  unusable photo (FR-4). The explanation only extends the result (NFR-5).
- **Alternatives:** analysis without an account (FR-16) was asked for in two interviews; it is postponed, because history and
  deletion need an owner of the data.
- **Implementation:** done: register, log in, consent, upload, quality check, detection, result, history, deletion
  of an analysis and of the account. Not started: explanation, PDF, comparison.

## 7.3 Components

![component](../diagrams/export/component.png)

| Component | Responsibility | Requirements | Code |
|---|---|---|---|
| Web application (React) | Screens, polling, boxes over the photo | FR-1–FR-3, FR-6, FR-9, NFR-11, NFR-15, NFR-16 | `src/frontend` |
| Nginx | HTTPS, static files, routing of `/api`, `/admin` and `/photos`, limit of log-in attempts | NFR-8 | `src/frontend/nginx` |
| Backend API (Django + DRF) | Accounts, consent, analyses, signed links, admin | FR-1–FR-3, FR-9, FR-10, FR-12, FR-17, NFR-9 | `src/backend` |
| Analysis worker (Celery) | Background analysis, retries | NFR-2, NFR-4, NFR-6 | `src/backend/analyses/tasks.py` |
| Inference service (FastAPI + ONNX Runtime) | Quality check and detection, no state | FR-4, FR-5, NFR-1, NFR-7 | `src/inference` |
| PostgreSQL | Users, consents, analyses, findings | FR-9 | `src/backend/*/models.py` |
| Redis | Job queue | NFR-3, NFR-4 | `docker-compose.yml` |
| SeaweedFS (S3) | Private photos | NFR-9 | `docker-compose.yml` |
| LLM adapter (*after the MVP*) | Explanation from findings | FR-7, FR-8, NFR-5 | — |

- **Purpose:** the parts of the system and their connections.
- **Alternatives:** model inside the worker ([ADR 0001](adr/0001-separate-inference-service.md)), synchronous
  analysis ([ADR 0002](adr/0002-asynchronous-analysis.md)), other storage ([ADR 0003](adr/0003-photo-storage.md)).

## 7.4 Deployment

![deployment](../diagrams/export/deployment.png)

- **Purpose:** where each part runs and which ports are open; needed for data protection and the load test.
- **Elements:** one server; every box inside it is a container. `setup` creates the tables and the photo bucket and
  exits. The model file is mounted read-only.
- **Alternatives:** Kubernetes would restart and scale containers across servers, but one server is enough for the target of 20
  analyses per minute (NFR-3). A GPU server is not needed if NFR-1 is met on the CPU.
- **Implementation:** `docker-compose.yml`; CI starts it for every pull request. Today it runs only locally and in CI;
  the server in Kazakhstan is planned. Only Nginx is open to the network; security check: [14](14-security-checklist.md).

## 7.5 Main scenario: analysis of a photo

![sequence-analysis](../diagrams/export/sequence-analysis.png)

- **Purpose:** the order of calls and what happens on errors.
- **Elements:** the API answers before the analysis starts; the worker writes the result in one transaction; the browser loads the
  photo directly from the storage by a signed link.
- **Alternatives:** waiting for the result in one request, or a WebSocket ([ADR 0002](adr/0002-asynchronous-analysis.md)).
- **Implementation:** `analyses/views.py`, `analyses/tasks.py`, `src/inference/app/main.py`,
  `src/frontend/src/pages/Result.tsx`; tested as a whole by `tests/smoke/smoke.py`.

## 7.6 Data model

![er](../diagrams/export/er.png)

- **Purpose:** what is stored about a user, and what must disappear on deletion.
- **Elements:** a finding is a box in pixels of the photo. `model_version` and `timings_ms` are kept so that results of
  different models can be told apart. The original file name is not stored, because it can contain personal data.
- **Alternatives:** findings as JSON inside the analysis are simpler to write, but counting them for the history and
  statistics is harder.
- **Implementation:** `accounts/models.py`, `analyses/models.py`. Standard Django tables are not shown.

## 7.7 States of an analysis

![state-analysis](../diagrams/export/state-analysis.png)

- **Purpose:** the contract between the worker, the API and the result screen.
- **Elements:** `rejected` means that the photo is unusable and the user can fix it; `failed` means our error.
- **Alternatives:** one common error state is simpler, but the user would not know whether to take a new photo.
- **Implementation:** `Analysis.Status`; each final state has a screen in `Result.tsx` and a test in the backend.

## 7.8 API

The implemented API is described in [src/backend/README.md](../src/backend/README.md), the internal `/detect` in
[08](08-prototype.md) §8.3.
