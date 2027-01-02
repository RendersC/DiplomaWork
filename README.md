# CariesScan — Web Platform for Dental Caries Screening from Photographs

Diploma project, School of Software Engineering, Astana IT University (2026–2027).

**Topic:** Development of a Web Platform for Dental Caries Screening from Dental Photographs
with a Neural Network Inference Service and an Investigation into Its Performance and
Detection Quality.

A user uploads a photograph of their teeth. A neural network inference service detects
regions with visual signs of caries and marks them on the image; a multimodal large language
model explains the result in plain language and suggests whether to see a dentist. The
platform keeps the history of analyses. It is a **screening tool, not a diagnostic device**.

## Problem, users, expected outcomes

- **Problem.** Early caries often goes unnoticed until a dental visit, and many people visit a
  dentist only when pain appears. There is no simple, freely available tool that lets a person
  check a photo of their teeth and understand whether a visit is needed.
- **Target users.** Patients (primary), dental clinics that want a pre-visit view of a
  patient's teeth, school oral-health prevention programmes.
- **Expected outcomes.** A working web platform with a separate inference service; a caries
  detection model trained on open labelled datasets; an experimental evaluation of detection
  quality (precision, recall, F1, mAP) against a multimodal LLM baseline and of platform
  performance under load.

Full statement: [docs/01-project-proposal.md](docs/01-project-proposal.md).

## Team

| Member | GitHub | Responsibility |
|---|---|---|
| Әділдабек Нұрасыл Талғатұлы (SE-2408) | [@RendersC](https://github.com/RendersC) | Backend, architecture, inference service, model training, deployment |
| Файзрахман Әлихан Қанатұлы (SE-2408) | [@AlikhanF2006](https://github.com/AlikhanF2006) | Frontend, testing, experimental evaluation |

**Supervisor:** Elvira Aitmukhanbetova, Senior Lecturer, School of Software Engineering.

## Scope and status

**In scope:** photo upload, caries region detection, result visualisation, LLM explanation,
analysis history, user accounts, evaluation of detection quality and performance.
**Out of scope:** clinical diagnosis, X-ray / CBCT analysis, treatment planning, mobile apps.

**Current status (02.01.2027):** the main scenario works end to end: register → consent → photo
upload → result with boxes, plus history, deletion of an analysis or the whole
account, and HTTPS. The first detector is trained; metrics on the
validation split and their limits are in [ml/README.md](ml/README.md). On front-view photos the
detector is weak: only 24 of 885 front photos in the training split have caries labels. Not done yet:
final evaluation on the test split, LLM explanation, deployment on a server.

## Capstone Project course (CP 2026)

The diploma project is developed within the 10-week Capstone Project course. Each assignment
is submitted with a Git tag on `main`; the state of the project at the start of the course is
the tag `pre-defense-1` (see [prior-work snapshot](docs/12-project-charter.md#129-prior-work-snapshot-state-at-the-start-of-the-course)).

| Assignment | Week | Tag | Main evidence |
|---|---|---|---|
| PA1 Problem definition and related work | 2 | `pa1` | [12 Charter](docs/12-project-charter.md), [03 Literature review](docs/03-literature-review.md), [04](docs/04-existing-systems.md), [05](docs/05-technology-comparison.md) |
| PA2 Project plan, requirements and design | 3 | `pa2` | [06 Requirements](docs/06-requirements.md), [07 Architecture](docs/07-architecture.md), [ADRs](docs/adr/README.md), [10 Plan and risks](docs/10-project-management.md), [13 Standards check](docs/13-standards-check.md), [tests](tests/README.md) |
| MTR Prototype demonstration | 4 | `mtr` | planned |
| PA3 Integrated implementation | 6 | `pa3` | planned |
| PA4 Testing and evaluation | 8 | `pa4` | planned |
| ETR Complete project package | 10 | `etr` | planned |

## Selected technologies

| Layer | Technology |
|---|---|
| Detection model | Ultralytics YOLO (v8/11), exported to ONNX |
| Inference service | FastAPI + ONNX Runtime |
| Backend | Python, Django + Django REST Framework, JWT |
| Background jobs | Celery + Redis |
| Storage | PostgreSQL; SeaweedFS (S3-compatible) for photos |
| Frontend | React + TypeScript (Vite) |
| Explanations / LLM baseline | Gemini Flash via an adapter (after the MVP; see [ADR 0005](docs/adr/0005-llm-baseline-model.md)) |
| Deployment | Docker Compose, Nginx |

Justification: [docs/05-technology-comparison.md](docs/05-technology-comparison.md).

## Links

- YouTrack project: https://diplomawork.youtrack.cloud/issues/DIP
- Documentation: [docs/](docs/)
  - [01 Proposal](docs/01-project-proposal.md) · [02 Relevance evidence](docs/02-relevance-evidence.md) · [03 Literature review](docs/03-literature-review.md)
  - [04 Existing systems](docs/04-existing-systems.md) · [05 Technology comparison](docs/05-technology-comparison.md) · [06 Requirements](docs/06-requirements.md)
  - [07 Architecture](docs/07-architecture.md) · [08 Prototype](docs/08-prototype.md) · [09 Verification plan](docs/09-verification-plan.md)
  - [10 Project management and risks](docs/10-project-management.md) · [11 Supervisor feedback](docs/11-supervisor-feedback.md) · [12 Project charter](docs/12-project-charter.md)
  - [13 Standards check](docs/13-standards-check.md) · [14 Security checklist](docs/14-security-checklist.md) · [Architecture decisions](docs/adr/README.md)
- Diagrams: [diagrams/](diagrams/)
- Prototype: [prototype/](prototype/)

## Data attribution

The detector is trained on "Annotated intraoral image dataset for dental caries detection" by
S. M. Faizan Ahmed et al., [doi:10.5281/zenodo.14827784](https://doi.org/10.5281/zenodo.14827784),
CC BY 4.0. "AlphaDent" by E. Sosnin et al.,
[doi:10.5281/zenodo.16582489](https://doi.org/10.5281/zenodo.16582489), CC BY 4.0, is used for the external check and for
the next training. Splits and changes: [ml/README.md](ml/README.md).

## Repository structure

```
docs/          proposal, charter, literature review, comparisons, requirements, verification plan
diagrams/src   editable diagram sources (PlantUML)
diagrams/export  rendered diagrams (PNG/SVG)
prototype/     UI mockups of key user scenarios
ml/            dataset split, training and evaluation of the detector
src/backend    Django REST API and Celery worker
src/frontend   React web application
src/inference  neural network inference service (FastAPI + ONNX Runtime)
tests/         automated tests and test materials
config/        configuration examples (.env.example)
```

## Setup, execution and testing

Needs Docker and a trained model in `models/best.onnx` (not in Git, see [ml/](ml/)).

```
cp config/.env.example .env      # then replace the "change-me" values
docker compose up --build        # https://localhost
python tests/smoke/smoke.py prototype/assets/sample-teeth.jpg   # needs: pip install requests
```

Without a certificate of your own a self-signed one is created, so the browser shows a warning on `localhost`.
If port 80 or 443 is busy, change `HTTP_PORT`, `HTTPS_PORT` and `S3_PUBLIC_ENDPOINT` in `.env`, and give the smoke
test the new address as the second argument. Development of the web application:
[src/frontend/README.md](src/frontend/README.md).

Tests of the components: [src/backend/README.md](src/backend/README.md),
[src/inference/README.md](src/inference/README.md).

## Workflow

Each work item is a YouTrack task `DIP-N`. Branch: `DIP-N-short-name`, commit message:
`DIP-N: description`. Changes go to `main` only through a pull request reviewed by the other
team member. Each pre-defense submission is tagged (`pre-defense-1`, `pre-defense-2`,
`final-pre-defense`). Secrets, API keys and personal data are never committed.
