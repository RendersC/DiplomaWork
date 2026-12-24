# 12. Project Charter (Capstone Project, CP 2026)

| Item | Value |
|---|---|
| Version | 1.0, 19.12.2026 (YouTrack task DIP-28) |
| Course | Capstone Project, 6B06102 Software Engineering, 10 weeks, 150 hours per student |
| Project | CariesScan — web platform for dental caries screening from photographs (see [01](01-project-proposal.md)) |
| Type | Application project with a research component: it has research questions, baselines and metrics (12.8) |
| Team | Әділдабек Нұрасыл Талғатұлы (@RendersC), Файзрахман Әлихан Қанатұлы (@AlikhanF2006), group SE-2408 |
| Supervisor / instructor | Elvira Aitmukhanbetova, Senior Lecturer, School of Software Engineering |
| Repository | https://github.com/RendersC/DiplomaWork |
| Task board | https://diplomawork.youtrack.cloud/issues/DIP (board "CariesScan / Unified Kanban") |
| Status | The MVP and success criteria are proposed by the team. The supervisor's confirmation will be recorded in [11-supervisor-feedback.md](11-supervisor-feedback.md). |

## 12.1 Problem

Untreated caries of permanent teeth is the most common health condition in the world [Lit 15, 16].
Early lesions are painless, and many people see a dentist only when a tooth hurts. Four of five
interview participants confirmed this ([02](02-relevance-evidence.md)). A person has a phone
camera but no free tool that marks suspicious areas on a photo of their teeth and says
whether a visit is needed. Dental AI products work with X-rays inside clinics. Research
models for photographs exist, but they are rarely delivered as a working system with
measured quality and performance ([03](03-literature-review.md), [04](04-existing-systems.md)).

## 12.2 Stakeholders

| Stakeholder | Interest | Influence | How they are involved |
|---|---|---|---|
| Patients (primary users) | Quick free check at home, clear result, privacy of photos | Medium: they decide whether to use it | 4 interviews (Oct 2026); usability test of the MVP (NFR-12) |
| Dentists | Correct wording, no false diagnoses, useful pre-visit information | High: they define what is acceptable | 1 interview with the prototype; result wording checked with a dentist |
| Dental clinics, school prevention programmes | Pre-visit triage, mass screening | Low now: future adopters | Considered in requirements; not engaged in the course |
| Supervisor / course instructor | Feasible scope, evidence of engineering and research quality | High: approves scope and grades | Weekly reviews; feedback log ([11](11-supervisor-feedback.md)) |
| Team | Pass the course and the diploma | High | Owners of tasks in YouTrack, reviewers of each other's pull requests |
| Dataset authors (Zenodo dataset, AlphaDent) | Attribution under CC BY 4.0 / CC BY-SA 4.0 | Low: licence terms | Licences recorded in [01](01-project-proposal.md); attribution in the README |
| LLM provider (Google, Gemini API) | API terms, rate limits, cost | Medium: external dependency | Used only for the baseline and explanations, behind an adapter |

## 12.3 Aim and measurable objectives

**Aim.** Build a web platform that detects visual signs of caries on photographs of teeth with
its own neural network inference service, and evaluate its detection quality against a
baseline and its performance under load.

| # | Objective | Measure of success | Evidence |
|---|---|---|---|
| O1 | Analyse literature, existing systems and technologies | ≥ 12 sources, of which ≥ 8 peer-reviewed; 3–5 systems on 6–10 criteria; ≥ 3 technology decisions | [03](03-literature-review.md): 20 sources, 18 peer-reviewed; [04](04-existing-systems.md): 5 systems, 9 criteria; [05](05-technology-comparison.md): 7 decisions |
| O2 | Specify requirements from evidence | Every *Must* requirement has an acceptance criterion and a planned test | [06](06-requirements.md), `tests/README.md` |
| O3 | Prepare data and train the detector | Two open datasets merged in YOLO format with a frozen 70/15/15 split; model reaches mAP@0.5 ≥ 0.70 and recall ≥ 0.75 on the test split (NFR-7); exported to ONNX | Conversion script, split statistics, training config, metrics file |
| O4 | Implement the MVP | All MVP requirements (12.5) work end to end; each has ≥ 1 automated test passing in CI; backend coverage ≥ 70% | CI runs, E2E report, coverage report |
| O5 | Evaluate the solution | Detector vs LLM baseline on the same test images (RQ1); latency and throughput at 1/5/10/20 users vs NFR-1–NFR-4 (RQ2) | Experiment notebooks/scripts, PA4 report |
| O6 | Deploy and document | `docker compose up` works on a clean machine using only the README (NFR-14); API and setup documented | Clean-machine checklist, README, release tag |

## 12.4 Scope for the course

**In scope (10 weeks):** user accounts and consent; photo upload with validation and a basic
quality check; caries detection by our own model served by a separate inference service;
asynchronous analysis jobs; result page with boxes and a "not a diagnosis" notice; history and
deletion; Docker Compose deployment; CI with automated tests; detection quality experiment
against an LLM baseline; performance experiment.

**Out of scope:** clinical diagnosis or treatment advice; X-ray, panoramic and CBCT images;
native mobile apps; collecting patient photos (only open datasets are used); PDF export
(FR-11), two languages (FR-13), comparison of analyses (FR-14), guest analysis and several
photos per analysis (proposals from the interviews, kept for the diploma after the course).

## 12.5 MVP for the 150-hour course

| MVP item | Requirements | Done when |
|---|---|---|
| Register, log in, accept the disclaimer | FR-1, FR-2, NFR-8 | API tests: 401 without a token, 403 before consent |
| Upload a JPEG/PNG photo ≤ 10 MB; reject unusable photos (resolution, blur) with advice | FR-3, FR-4 (reduced: the "teeth visible" check is moved after the MVP) | API tests; quality check on 50 good / 50 unusable photos |
| Own YOLO model, exported to ONNX, served by FastAPI `/detect` | FR-5, NFR-1, NFR-7 | Inference service tests on fixed images; metrics on the frozen test split |
| Asynchronous job (Celery + Redis); result with boxes, confidence and summary | FR-6, NFR-2, NFR-15 | E2E test: boxes drawn at returned coordinates; disclaimer visible |
| History and deletion of own analyses | FR-9, FR-10, NFR-9 | API tests: other users' analyses invisible; record and image removed |
| One-command deployment, CI, no secrets in Git | NFR-10, NFR-13, NFR-14 | CI green on `main`; gitleaks clean; clean-machine run |
| Mobile layout of the key screens | NFR-11 | E2E at 390 px without horizontal scroll |

**After the MVP, if time allows in the course (Should):** LLM explanation built only from
detector findings (FR-7, FR-8) with graceful degradation (NFR-5); retries of failed jobs
(NFR-6); usability test with 5 users (NFR-12).

The MVP is a thin but complete vertical slice. The engineering contribution is our own model,
inference service and asynchronous pipeline, not an external AI call. The guidelines exclude
"integration of external AI services without own engineering contribution", so the LLM is
used only as a baseline and, later, for wording.

## 12.6 Success criteria (checked at the end of the course, Week 10)

| # | Criterion | How it is verified |
|---|---|---|
| SC1 | The MVP scenario register → consent → upload → result with boxes → history → delete works on the Docker Compose deployment | Playwright E2E test passes; live demo at ETR |
| SC2 | Every MVP requirement is traced to ≥ 1 automated test; all tests pass in CI on `main`; backend line coverage ≥ 70% | Requirement → test table in `tests/README.md`; CI run; coverage report |
| SC3 | Detection quality on the frozen test split of dataset A: mAP@0.5 ≥ 0.70 and recall ≥ 0.75 (NFR-7), with 95% bootstrap confidence intervals | Evaluation script output committed with the model version |
| SC4 | The detector and the LLM baseline are compared on the same test images with the same metrics; the result is reported whatever it is | PA4 report table; raw LLM responses stored |
| SC5 | Inference p95 ≤ 1 s per image on 4 vCPU (NFR-1); end-to-end p95 ≤ 5 s at 10 concurrent users (NFR-2); history p95 ≤ 300 ms during the load test (NFR-4) | Locust report and server metrics |
| SC6 | No secrets in the repository; an image URL without a signature returns 403; passwords hashed; tokens expire | gitleaks in CI; API test; security checklist |
| SC7 | The other team member deploys the system on a clean machine using only the README | Signed-off checklist in the repository |
| SC8 | Every merged pull request is linked to a DIP task and reviewed by the other member; each assignment has a Git tag | GitHub history; tags `pa1` … `etr` |

## 12.7 Constraints and assumptions

- Effort: 150 hours per student (300 hours for the team) within 10 weeks; the effort estimate and
  sprint plan are part of PA2.
- Budget: free GPU (Google Colab / Kaggle) for training; LLM API ≤ 20 USD for the whole project;
  one 4-vCPU / 8 GB server or a local machine with the same limits for experiments.
- Data: only open datasets with CC BY 4.0 / CC BY-SA 4.0 licences; no patient photographs are
  collected or stored in Git.
- Assumption to verify: open datasets are close enough to users' smartphone photos (risk R1 in
  [10](10-project-management.md)); this is why the evaluation includes a second dataset and
  robustness checks.

## 12.8 Research questions, baselines and metrics

**RQ1 (detection quality).** On intraoral photographs from open datasets, how does a YOLO
detector trained on these datasets compare with a general multimodal LLM used zero-shot
(Gemini Flash) in detecting caries, at box level and at image level?

- H1: the trained detector has higher recall and F1 than the LLM baseline. The direction comes
  from a small published study (22 images, CNN F1 88.0% vs Gemini 74.3%) [Lit 8]; we test it on
  a much larger test set.

**RQ2 (serving performance).** Does serving the exported model in a separate ONNX Runtime
service meet the latency and throughput targets (NFR-1–NFR-4) on a 4-vCPU server, and how does
it compare with running the PyTorch model inside the worker process?

**RQ3 (robustness, secondary).** How much does detection quality drop on a second dataset
(AlphaDent, DSLR photos) and under synthetic blur and brightness changes?

| Baseline | Used for | Why this baseline |
|---|---|---|
| B1 — Gemini Flash (planned: 2.5, deprecated; proposed replacement: [ADR 0005](adr/0005-llm-baseline-model.md)), zero-shot, fixed prompt, temperature 0 | RQ1 | It is what a patient can already use for free today ([04](04-existing-systems.md)); published evidence says it is weaker than a CNN, but on 22 images only |
| B2 — published YOLOv8s result on dataset A, mAP@0.5 = 0.841 [Lit 6] | RQ1, context only | Same data, different split, so it is a reference point, not a direct comparison |
| B3 — PyTorch model inside the Celery worker | RQ2 | The simplest design, rejected in [05](05-technology-comparison.md) §5.2; measuring it shows whether the separate service is worth its complexity |

**Metrics.** Box level: precision, recall and F1 at IoU ≥ 0.5, mAP@0.5, mAP@0.5:0.95.
Image level: sensitivity, specificity, AUC. Performance: inference time and end-to-end time
(p50/p95), throughput (analyses per minute), error rate, CPU and memory. Statistics: 95%
bootstrap confidence intervals (1,000 resamples), McNemar test for detector vs LLM at image
level. Full protocol: [09](09-verification-plan.md).

## 12.9 Prior-work snapshot (state at the start of the course)

The course assesses only work done during the course. The state of the project when the course
started is the Git tag `pre-defense-1` (commit `f9bb5c1`, 24.10.2026). There were no commits
between that date and the start of the course.

| Area | State at the start of the course |
|---|---|
| Documentation | Docs 01–11: proposal, relevance evidence (5 interviews), literature review (17 sources), existing systems, technology comparison, requirements, architecture, prototype, verification plan, project management, supervisor feedback |
| Design | 3 PlantUML diagrams (system context, use case, component); clickable HTML prototype |
| Task board | DIP-1–DIP-14 and DIP-27 done; DIP-15–DIP-26 (data, model, backend, frontend, tests) created but not started |
| Code, data, model, CI, tests | None |

These materials belong to the same graduation project and were prepared for pre-defense 1
(the School's diploma process, not another course). In the course they are the baseline
documentation. They are referenced and updated, not presented as new work.

**Work done in the course for PA1 (DIP-28, branch `DIP-28-pa1`):** this charter (stakeholders,
measurable objectives, MVP, success criteria, research questions and baselines, prior-work
snapshot); measurable objectives in [01](01-project-proposal.md); the literature search
protocol, an update search on 19.12.2026 with three new 2026 studies, and verification of
every DOI ([03](03-literature-review.md)); corrected references in
[04](04-existing-systems.md); a re-plan of milestones and the new schedule risk in
[10](10-project-management.md); the AI prompt log ([ai-log.md](ai-log.md)); the PA1 report.

## 12.10 Individual responsibilities

| Area | Әділдабек Н.Т. (@RendersC) | Файзрахман Ә.Қ. (@AlikhanF2006) |
|---|---|---|
| Data and model | Datasets in YOLO format, frozen split (DIP-15); training and ONNX export (DIP-16) | LLM baseline script (DIP-19) |
| Services | Backend API, auth, CI (DIP-17); inference service `/detect` (DIP-20); Celery pipeline; Docker Compose deployment | Web application (DIP-18, DIP-21–DIP-24) |
| Quality | Unit and API tests of the backend and the inference service; performance experiment (RQ2) | E2E tests (DIP-26); detection quality experiment (RQ1); usability sessions (DIP-25) |
| Course deliverables | Lead of PA1 (DIP-28), PA2 and PA3 | Lead of PA4; co-author of PA2 (verification and UX parts) |
| Review | Reviews every pull request of the other member | Reviews every pull request of the other member |

## 12.11 Course milestones

| Milestone | Week | Deliverable |
|---|---|---|
| PA1 Problem definition and related work | 2 (Moodle deadline 20.12.2026) | This charter, report, tag `pa1` |
| PA2 Project plan, requirements and design | 3 (Moodle deadline 27.12.2026) | Backlog, SRS update, architecture decisions, effort estimate, risk register with financial impact |
| MTR Prototype demonstration (≥ 25% of the project, working code) | 4 (Moodle deadline 27.12.2026) | Working vertical slice: model trained on dataset A, `/detect` service, upload → result in the web app |
| PA3 Integrated implementation | 6 | MVP integrated, CI pipeline, tagged release |
| PA4 Testing and evaluation | 8 | Test report, RQ1 and RQ2 results |
| ETR Complete project package | 10 | Deployment, documentation, final results |

The first tasks on the board for the MVP are DIP-15–DIP-26 (owners above). Their dates are
re-planned in PA2 because the November and December milestones of the pre-defense plan were
missed (risk R10 in [10](10-project-management.md)).
