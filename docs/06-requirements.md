# 6. Requirements Specification

Priorities (MoSCoW): **M** — must, **S** — should, **C** — could. Every *Must* requirement
has an acceptance criterion that can be checked by a test or a measurement (see
[09-verification-plan.md](09-verification-plan.md)).

Sources of requirements: literature review (L), existing system comparison (E), user
interviews (U, see [02-relevance-evidence.md](02-relevance-evidence.md) §2.4–2.5; D = dentist, P = patient),
team assumption (A).

## 6.1 Actors

- **Guest** — unregistered visitor.
- **Patient** — registered user who uploads photos.
- **Administrator** — manages users and monitors the system.
- **Inference service** and **LLM provider** — external/internal systems.

## 6.2 Functional requirements

| ID | Requirement | Priority | Source | Acceptance criterion |
|---|---|---|---|---|
| FR-1 | The user can register and log in with e-mail and password | M | A | A new account can log in; protected endpoints return 401 without a valid token |
| FR-2 | The user must accept terms and a disclaimer ("screening, not diagnosis") before the first analysis | M | L [13], E, U (D6, P1–P4) | Analysis endpoint returns 403 until consent is recorded; consent date and version stored; the consent screen states the operator, the data collected, how long photos are kept, that they are not used for training, and whether data go to third parties or abroad ([13](13-standards-check.md) §13.3) |
| FR-3 | The user can upload a JPEG/PNG photo of teeth up to 10 MB | M | E | Valid files are accepted; other formats and > 10 MB are rejected with a clear message |
| FR-4 | The system checks photo quality (resolution, blur, teeth visible) and rejects unusable photos with advice | M | L [1, 9, 12], U (D4, P2) | The upload screen shows tips for frontal, upper and lower views; on a test set of 50 unusable photos ≥ 80% are rejected; on 50 good photos ≤ 10% are rejected |
| FR-5 | The system detects caries regions and returns boxes with confidence scores | M | L [6] | Response contains a list of findings (box, class, confidence); model meets NFR-7 |
| FR-6 | The result page shows the photo with drawn boxes and a summary ("no signs found" / "signs found, see a dentist") | M | E, U (D5, P3, P4) | For a photo with findings, numbered boxes are drawn at the returned coordinates; summary text matches the findings; with 0 findings the text is "no visible signs on this photo; this does not replace a check-up" |
| FR-7 | The system generates a plain-language explanation and recommendation using a multimodal LLM | S | E, L [8] | Explanation is returned in ≤ 15 s in 95% of cases; if the LLM fails, the result is still shown without explanation |
| FR-8 | The LLM explanation must not contradict the detector (no new findings invented) | S (with FR-7) | L [8] | Explanation is generated from detector findings passed as facts; test cases with 0 findings never produce "caries found" |
| FR-9 | The user can view the history of their analyses | M | E | The list shows all user analyses with date, thumbnail and number of findings; other users' analyses are not visible |
| FR-10 | The user can delete an analysis and its photo | M | U (P1, P2) | After deletion the record and the stored image are removed |
| FR-11 | The user can download a result as PDF to show a dentist | C | U | PDF contains photo with boxes, findings and date |
| FR-12 | The administrator can view users, analyses statistics and failed jobs | S | A | Admin panel lists users and job statuses; non-admins get 403 |
| FR-13 | The interface is available in Russian and English | S | U | All UI strings switch language |
| FR-14 | The user can compare two analyses over time | C | E | Two selected analyses are shown side by side with finding counts |
| FR-15 | One analysis can include several photos (views) | C | U (D4) | Findings are shown for each photo of the analysis |
| FR-16 | A guest can analyse a photo without an account; the result is not saved | C | U (P1, P4) | The result is shown without login; no record or photo remains afterwards |
| FR-17 | The user can delete the account with all data | M | Law [13 §13.3] | After deletion the user cannot log in; the account, consents, analyses and photos are removed |

## 6.3 Non-functional requirements

| ID | Category | Requirement | Priority | Acceptance criterion / measurement |
|---|---|---|---|---|
| NFR-1 | Performance | Model inference per image on a 4-vCPU server | M | p95 ≤ 1 s over 200 test images |
| NFR-2 | Performance | End-to-end time from upload to result with boxes (without LLM text) | M | p95 ≤ 5 s at 10 concurrent users |
| NFR-3 | Scalability | Throughput | S | ≥ 20 analyses per minute on one server without errors |
| NFR-4 | Responsiveness | API endpoints other than upload respond fast while analyses run | M | p95 ≤ 300 ms for history requests during a load test |
| NFR-5 | Availability | The system degrades gracefully | S (with FR-7) | If the LLM is unavailable, detection results are still returned (fault-injection test) |
| NFR-6 | Reliability | Failed jobs are retried and reported | S | A job failing in the inference service is retried up to 2 times and then marked as failed with a user message |
| NFR-7 | Detection quality | Model quality on the held-out test split | M | mAP@0.5 ≥ 0.70 and recall ≥ 0.75 on the test split of the open dataset; the confidence threshold favours recall (D5, see [09](09-verification-plan.md) §9.3) |
| NFR-8 | Security | Passwords hashed, JWT with expiry, HTTPS only | M | Security checklist passed; no plain-text secrets in the repository |
| NFR-9 | Privacy | Photos are private; access only through time-limited links | M | Direct object URL without signature returns 403; signed link expires in ≤ 15 min |
| NFR-10 | Privacy | No personal data or secrets in Git | M | Repository scan (gitleaks) finds no secrets |
| NFR-11 | Usability | Mobile-first UI | M | Key scenarios work at 390 px width without horizontal scroll |
| NFR-12 | Usability | First analysis can be completed without instructions | S | ≥ 4 of 5 test users complete it in ≤ 3 min |
| NFR-13 | Maintainability | Automated tests | M | Backend test coverage ≥ 70%; tests run in CI on every pull request |
| NFR-14 | Portability | One-command deployment | M | `docker compose up` starts all services on a clean machine |
| NFR-15 | Ethics | Disclaimer on every result page | M | Result page contains the "not a diagnosis" notice |
| NFR-16 | Transparency | The user is told that the result is produced by AI, and what its measured quality and limits are | M | The consent and result screens say that AI is used; the consent screen shows recall and precision measured on the test split |

**Changes of 22.12.2026.** Interview results (02 §2.5) were added to FR-2, FR-4, FR-6, FR-10 and
NFR-7, and as new *Could* requirements FR-15 and FR-16. FR-8 and NFR-5 changed from *Must* to
*Should*: they only make sense together with the LLM explanation (FR-7), which is a *Should*
and comes after the MVP. The changes need the supervisor's confirmation ([11](11-supervisor-feedback.md)).

**Changes of 24.12.2026.** The check of national requirements ([13](13-standards-check.md) §13.3) extended FR-2 and added
FR-17 and NFR-16. These changes also need the supervisor's confirmation.

## 6.4 Constraints

- Only open datasets with licences allowing research use are used for training.
- Budget for the LLM API: free tier / ≤ 20 USD for the whole project.
- Model training only on free cloud GPUs (Google Colab / Kaggle).
- Personal data are stored in Kazakhstan ([13](13-standards-check.md) §13.3).
- The system is not a medical device and must not present diagnoses.

## 6.5 Traceability (requirements → components)

| Requirement | Component |
|---|---|
| FR-1, FR-2, FR-9, FR-10, FR-12, FR-17 | Backend API (Django) |
| FR-3, FR-4 | Backend API + Inference service (quality check) |
| FR-5, NFR-1, NFR-7 | Inference service (YOLO/ONNX) |
| FR-6, FR-13, NFR-11, NFR-15, NFR-16 | Web application (React) |
| FR-7, FR-8, NFR-5 | Worker + LLM adapter |
| NFR-2, NFR-3, NFR-4, NFR-6 | Worker queue (Celery/Redis) |
| NFR-9 | Photo storage (SeaweedFS, S3) + Backend |

## 6.6 Product backlog

Ordered by priority: first what the main scenario cannot work without, then legal and quality requirements,
then experiments, then *Should* and *Could*. Estimates per task and sprints are in
[10](10-project-management.md) §10.7. Tests are listed in [tests/README.md](../tests/README.md).
State on 24.12.2026.

| Rank | Item | Requirements | Task | Sprint | State |
|---|---|---|---|---|---|
| 1 | Dataset A with a patient-level split | NFR-7 | DIP-15 | 2 | Done |
| 2 | Trained detector exported to ONNX | FR-5, NFR-7 | DIP-16 | 2 | Done; weak on front photos |
| 3 | Inference service with a photo quality check | FR-4, FR-5, NFR-1 | DIP-20 | 2 | Done; threshold provisional |
| 4 | Accounts, consent, upload, background analysis, history and deletion (API), deployment | FR-1, FR-2, FR-3, FR-9, FR-10, NFR-4, NFR-6, NFR-9, NFR-13, NFR-14 | DIP-17 | 2 | Done |
| 5 | Screens: login, consent, upload, result | FR-1, FR-2, FR-3, FR-6, NFR-11, NFR-15 | DIP-18 | 2 | Done |
| 6 | Consent content, information about AI, account deletion | FR-2, FR-17, NFR-16 | DIP-30 | 3 | Done (01.01); NFR-16 shows validation numbers until DIP-35 |
| 7 | History and deletion screens | FR-9, FR-10 | DIP-31 | 3 | Done (26.12) |
| 8 | HTTPS, secret scan, security checklist | NFR-8, NFR-10, NFR-14 | DIP-32 | 3 | In review (02.01) |
| 9 | E2E tests of the main scenarios | FR-6, NFR-11, NFR-15 | DIP-26 | 3 | To do |
| 10 | Quality check on 50 + 50 photos; check of unlabelled photos | FR-4, NFR-7 | DIP-33 | 3 | To do |
| 11 | Detector against the LLM baseline | NFR-7 | DIP-19, DIP-35 | 5 | To do |
| 12 | Load tests | NFR-1, NFR-2, NFR-3, NFR-4 | DIP-36 | 5 | To do |
| 13 | Second dataset and robustness | NFR-7 | DIP-34 | 4, 5 | To do |
| 14 | Usability test | NFR-12 | DIP-25 | 6 | To do |
| 15 | LLM explanation | FR-7, FR-8, NFR-5 | — | After the MVP | Not planned in the course |
| 16 | Statistics for the administrator, two languages | FR-12, FR-13 | — | After the MVP | FR-12 partly: list of users and job statuses |
| 17 | PDF, comparison, several photos, guest analysis | FR-11, FR-14, FR-15, FR-16 | — | After the course | Not planned |
