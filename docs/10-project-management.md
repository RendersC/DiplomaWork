# 10. Project Management and Risks

- **Repository:** https://github.com/RendersC/DiplomaWork
- **YouTrack project:** key `DIP` — https://diplomawork.youtrack.cloud/issues/DIP
- **Workflow:** task `DIP-N` → branch `DIP-N-short-name` → commits `DIP-N: …` → pull request
  reviewed by the other team member → merge to `main`. Submissions are tagged
  (`pre-defense-1`, `pre-defense-2`, `final-pre-defense`).

## 10.1 Allocation of responsibilities

| Area | Әділдабек Н.Т. (@RendersC) | Файзрахман Ә.Қ. (@AlikhanF2006) |
|---|---|---|
| Analysis | Proposal, literature review, technology comparison | Relevance evidence and interviews, existing system comparison |
| Design | Requirements, architecture, diagrams | UX prototype, verification plan |
| Implementation | Backend API, worker, inference service, model training, deployment | Web application, CI, test automation |
| Research | Model training and export, performance experiment set-up | Detection quality experiment, LLM baseline, load tests |
| Review | Reviews all pull requests of the other member | Reviews all pull requests of the other member |

## 10.2 Milestones

| Milestone | Date | Deliverables | Status |
|---|---|---|---|
| M1 Pre-defense 1 | 24 Oct 2026 | Proposal, relevance evidence, literature review, comparisons, requirements, diagrams, prototype, verification plan, YouTrack, tag `pre-defense-1` | Done |
| M2 Data and model baseline | planned Nov 2026 → sprint 2 | Prepared datasets, first trained model with metrics on the validation split | Data done, model in progress |
| M3 Core platform | planned Dec 2026 → sprints 2–4 | Backend, inference service, web app: upload → result → history working end-to-end | Upload → result done, history screen to do |
| M4 Pre-defense 2 | per School schedule | LLM explanation, quality check, deployment, automated tests in CI | Planned |
| M5 Experiments | PA4 (Week 8) | Detection quality experiment, performance experiment, usability test | Planned |
| M6 Final pre-defense | per School schedule | Explanatory note, final results, tag `final-pre-defense` | Planned |

**Re-plan of 19.12.2026.** No work was committed between pre-defense 1 (24.10.2026) and the
start of the Capstone Project course, so M2 and M3 were missed. From December 2026 the
implementation follows the course milestones below; the effort estimate and the sprint plan are in
§10.7 and §10.8.

### Capstone Project course milestones

| Milestone | Week | Moodle deadline | Deliverables |
|---|---|---|---|
| PA1 Problem definition and related work | 2 | 20.12.2026 | Charter ([12](12-project-charter.md)), PA1 report, tag `pa1` |
| PA2 Project plan, requirements and design | 3 | 27.12.2026 | Backlog, requirements update, architecture decisions, effort estimate, risk register |
| MTR Prototype demonstration | 4 | 27.12.2026 | Working vertical slice (M2 + first part of M3): model on dataset A, `/detect`, upload → result |
| PA3 Integrated implementation | 6 | about 24.01.2027 | MVP integrated, CI, tagged release |
| PA4 Testing and evaluation | 8 | about 07.02.2027 | Tests, RQ1 and RQ2 results |
| ETR Complete project package | 10 | about 21.02.2027 | Deployment, documentation, final results |

## 10.3 Tasks for pre-defense 1

| Task | Title | Responsible | Deadline |
|---|---|---|---|
| DIP-1 | Set up repository, README, .gitignore | Әділдабек | 14 Oct |
| DIP-2 | Project proposal and scope | Әділдабек | 14 Oct |
| DIP-3 | Relevance evidence and interview guide | Файзрахман | 15 Oct |
| DIP-4 | Literature review | Әділдабек | 15 Oct |
| DIP-5 | Existing system comparison | Файзрахман | 17 Oct |
| DIP-6 | Technology comparison | Әділдабек | 17 Oct |
| DIP-7 | Requirements specification | Әділдабек | 18 Oct |
| DIP-8 | Architecture description and diagrams | Әділдабек | 19 Oct |
| DIP-9 | UX prototype | Файзрахман | 19 Oct |
| DIP-10 | Verification and evaluation plan | Файзрахман | 21 Oct |
| DIP-11 | Project management, risks, YouTrack link | Әділдабек | 21 Oct |
| DIP-12 | Supervisor feedback log | Әділдабек | 22 Oct |
| DIP-13 | Conduct 3–5 user interviews and record results | Файзрахман | 21 Oct |
| DIP-14 | Tag `pre-defense-1` and submission summary | Әділдабек | 23 Oct |

Full task list with acceptance criteria: [youtrack-tasks.csv](youtrack-tasks.csv) (import file
for YouTrack).

## 10.3a Tasks for the Capstone Project course

| Task | Title | Responsible | State (24.12.2026) |
|---|---|---|---|
| DIP-15 | Prepare datasets in common YOLO format (dataset B moved to DIP-34) | Әділдабек | Done |
| DIP-16 | Train first YOLO baseline | Әділдабек | Done |
| DIP-17 | Backend skeleton with auth and CI | Әділдабек | Done |
| DIP-18 | Frontend skeleton | Файзрахман | Done |
| DIP-19 | LLM baseline experiment script | Файзрахман | To do |
| DIP-20 | Inference service with `/detect` | Әділдабек | Done |
| DIP-21 | Photo capture guidance in React | Файзрахман | Mostly done in #22; tips for upper and lower views missing |
| DIP-22 | Photo upload validation in React | Файзрахман | Partly: file type in the browser, size and content on the server |
| DIP-23 | Non-diagnostic disclaimer in the results UI | Файзрахман | Done in #22 |
| DIP-24 | Loading, empty and failure states | Файзрахман | Done in #22 |
| DIP-25 | Prototype usability sessions | Файзрахман | To do |
| DIP-26 | Frontend end-to-end smoke tests | Файзрахман | To do |
| DIP-28 | PA1: problem definition and related work | Әділдабек | Done (submitted 19.12.2026) |
| DIP-29 | PA2: project plan, requirements and design | Әділдабек | Done |
| DIP-30 | Consent content under KZ law and account deletion | Әділдабек | Done (01.01) |
| DIP-31 | History and deletion screens | Файзрахман | Done (26.12) |
| DIP-32 | Nginx, HTTPS, gitleaks and security checklist | Әділдабек | In review (02.01) |
| DIP-33 | Photo quality check on 50+50 photos and check of unlabelled photos | Файзрахман | To do |
| DIP-34 | Dataset B (AlphaDent) conversion and robustness check (RQ3) | Әділдабек (conversion), Файзрахман (check of the views, robustness) | Conversion in review (02.01) |
| DIP-35 | Detection experiment: detector vs LLM baseline (RQ1) | Файзрахман | To do |
| DIP-36 | Load tests and serving comparison (RQ2) | Әділдабек | To do |
| DIP-37 | MTR: prototype demo and progress report | Әділдабек | In progress |
| DIP-38 | PA3: MVP integration, defects, release | Әділдабек | To do |
| DIP-39 | PA4: testing and evaluation report | Файзрахман | To do |
| DIP-40 | ETR: deployment, documentation, defence | Әділдабек | To do |
| DIP-41 | Restyle the web interface and the admin pages | Әділдабек | Done (01.01) |

YouTrack is the source of truth for task state; [youtrack-tasks.csv](youtrack-tasks.csv) is the
initial import file of 14.10.2026.

## 10.4 Risk register

Updated 24.12.2026 (DIP-29). Probability: low below 30%, medium 30–49%, high from 50%. Impact is the effect on the
project if nothing is done. **Cost** = extra hours × 2,629 KZT + money. The rate is notional (students
are not paid): the median salary offered to programmers in Kazakhstan in January 2026, 441,597 KZT a month [R-1], divided by 168 h.
**Exposure** = probability × cost. Exchange rate: 459.23 KZT per USD, 25.12.2026 [R-2]. The probabilities and hours are
estimates of the team, not measurements.

| ID | Risk | Probability | Impact | Cost if it happens, KZT | Exposure, KZT | Owner | Response | Status |
|---|---|---|---|---|---|---|---|---|
| R1 | Open datasets do not represent smartphone photos; quality is lower for real users | High, 60% | High | 24 h = 63,100 | 37,900 | Файзрахман | Reduce: second dataset and blur/brightness tests (DIP-34); photo tips; report the difference openly | Open |
| R2 | The model does not reach NFR-7 on the test split | Low, 10% | High | 40 h = 105,100 | 10,500 | Әділдабек | Reduce: larger model or image size. Validation mAP@0.5 is 0.900, so the probability was lowered from medium | Open |
| R3 | Free Colab sessions stop during training | High, 70% | Low | 6 h = 15,800 | 11,000 | Әділдабек | Reduce: archive and checkpoints on Google Drive, training continues after a restart; Kaggle as a reserve | **Occurred** 22–24.12 |
| R4 | The LLM is withdrawn, changed or costs more | High, 50% | Low | 6 h + 20 USD = 25,000 | 12,500 | Файзрахман | Reduce: fix the model and store raw answers; limit 20 USD; the MVP does not depend on it | **Occurred**: Gemini 2.5 Flash deprecated, ADR 0005 |
| R5 | A user takes the result for a diagnosis | Medium, 30% | High | 16 h = 42,100 | 12,600 | Файзрахман | Reduce: notice on the consent and result screens, wording shown to a dentist, NFR-16 | Open |
| R6 | Fewer than 5 participants for the usability test | Medium, 30% | Low | 6 h = 15,800 | 4,700 | Файзрахман | Reduce: invite participants in January, allow online sessions | Open |
| R7 | A team member is unavailable | Low, 20% | High | 40 h = 105,100 | 21,000 | Әділдабек | Reduce: small tasks, documentation, reviews; reserve of hours | Open |
| R8 | Secrets or personal data get into Git or leak | Low, 10% | High | 24 h = 63,100 | 6,300 | Әділдабек | Avoid: no real patient photos, `.env` is not in Git, gitleaks (DIP-32), signed links | Open |
| R9 | A licence restricts the use (YOLO AGPL-3.0) | Low, 10% | Medium | 10 h = 26,300 | 2,600 | Әділдабек | Accept: open educational project, attribution in the README; check again before the release | Open |
| R10 | Schedule slip: the November and December milestones were missed | High, 50% | High | 30 h = 78,900 | 39,400 | Әділдабек | Reduce: main scenario first, *Should* items postponed, weekly comparison with §10.8 | **Occurred**, being recovered |
| R11 | Photos are stored outside Kazakhstan or without proper consent | Medium, 30% | High | 12 h + 55.4 USD = 57,000 | 17,100 | Әділдабек | Avoid: rent the server only in Kazakhstan, complete the consent (DIP-30) before any real user | Open |
| R12 | A component is discontinued | Low, 20% | Low | 6 h = 15,800 | 3,200 | Әділдабек | Reduce: standard protocols (S3, SQL, ONNX), fixed versions | **Occurred**: MinIO, ADR 0003 |
| R13 | Photos without labels contain caries, so training and metrics are wrong | Medium, 40% | High | 16 h = 42,100 | 16,800 | Файзрахман | Reduce: check 200 random photos by eye (DIP-33), report the share of errors | Open |
| R14 | A member cannot explain code written with an AI assistant; that part is graded 0 | Medium, 30% | High | 16 h = 42,100 | 12,600 | Әділдабек | Reduce: each member reads and explains their parts before every defence; AI use is logged | Open |

Total exposure: **208,300 KZT**, or 79 hours. The reserve is 23 hours (§10.7), so
it does not cover all risks at once; if it is used up, items are removed in the order: RQ3, usability test, comparison of serving
options in RQ2. The largest exposures are R10, R1, R7. Risks are reviewed at the end of each sprint.

**Money.** The project has no income. Planned spending: LLM up to 20 USD; server with 4 vCPU and 8 GB in Almaty, 27.70 USD a
month [R-3], for two months. Total 75.40 USD = 34,626 KZT, paid by the team. Colab, GitHub and
YouTrack are used free of charge.

[R-1] https://the-tech.kz/skolko-zarabatyvayut-programmisty-v-kazahstane-v-2026-godu/ (data of hh.kz) ·
[R-2] https://nationalbank.kz/rss/rates_all.xml · [R-3] https://go.lightnode.com/almaty-vps (all accessed 24.12.2026)

## 10.5 Dependencies

| Dependency | Needed for | Status |
|---|---|---|
| Zenodo caries dataset, AlphaDent | Training and evaluation | Publicly available |
| Google Colab / Kaggle GPU | Model training | Available (free tier) |
| Gemini API key | Explanations and LLM baseline | To be obtained |
| Server in Kazakhstan (4 vCPU, 8 GB) | Deployment and performance experiment | To be rented for sprints 5–6 |
| Interview participants | Relevance evidence | Done (5 interviews) |
| Supervisor reviews | Feedback log, approvals | Weekly |

## 10.6 State on 27.12.2026

- **Done:** dataset split, inference service, backend with deployment, web application with history and deletion, first trained model; CI runs tests and
  the main scenario with a stub model on every pull request.
- **In progress:** MTR.
- **Known problem:** the model misses visible caries on a front photo ([ml/README.md](../ml/README.md)).
- **Next:** MTR demo; then sprint 3.

## 10.7 Effort estimate

Hours, three-point estimate: optimistic / most likely / pessimistic (O / M / P); expected = (O + 4M + P) / 6.
The estimate was made on 24.12.2026, so for finished tasks it is not a forecast. The hours of DIP-21–DIP-24 are included in DIP-18.
**Actual hours have not been recorded so far** and cannot be reconstructed reliably; from sprint 3
each member enters them in YouTrack, and they are compared with this table.

| Sprint | Task | Work | Owner | O / M / P | Expected | Depends on |
|---|---|---|---|---|---|---|
| 1 | DIP-28 | PA1: charter, literature update, report | Әділдабек | 8 / 11 / 16 | 11.3 | — |
| 1 | DIP-28 | PA1: review, interviews and existing systems check | Файзрахман | 2 / 3 / 5 | 3.2 | — |
| 2 | DIP-15 | Dataset A: patient-level split, YOLO export | Әділдабек | 5 / 8 / 13 | 8.3 | — |
| 2 | DIP-16 | YOLO baseline: training, ONNX export, validation metrics | Әділдабек | 5 / 8 / 15 | 8.7 | DIP-15 |
| 2 | DIP-20 | Inference service `/detect` with quality check | Әділдабек | 5 / 8 / 13 | 8.3 | — |
| 2 | DIP-17 | Backend API, worker, Docker Compose, CI | Әділдабек | 11 / 15 / 25 | 16.0 | DIP-20 |
| 2 | DIP-18 | Web application: login, consent, upload, result | Файзрахман | 10 / 14 / 22 | 14.7 | DIP-17 |
| 2 | DIP-29 | PA2 package | Әділдабек | 8 / 11 / 16 | 11.3 | — |
| 2 | DIP-29 | PA2: verification plan, UX and risk review | Файзрахман | 3 / 5 / 8 | 5.2 | — |
| 2 | DIP-37 | MTR: demo and progress report | Әділдабек | 3 / 5 / 8 | 5.2 | DIP-16, DIP-17, DIP-18 |
| 2 | DIP-37 | MTR: demo and progress report | Файзрахман | 3 / 5 / 8 | 5.2 | DIP-16, DIP-17, DIP-18 |
| 3 | DIP-30 | Consent content and account deletion, API | Әділдабек | 3 / 5 / 9 | 5.3 | — |
| 3 | DIP-30 | Consent content and account deletion, UI | Файзрахман | 2 / 3 / 5 | 3.2 | — |
| 3 | DIP-31 | History and deletion screens | Файзрахман | 5 / 8 / 13 | 8.3 | DIP-17, DIP-18 |
| 3 | DIP-32 | Nginx, HTTPS, gitleaks, security checklist | Әділдабек | 5 / 8 / 14 | 8.5 | DIP-17, DIP-18 |
| 3 | DIP-26 | Playwright E2E tests in CI | Файзрахман | 7 / 11 / 18 | 11.5 | DIP-18 |
| 3 | DIP-33 | Photo quality check on 50 + 50 photos; check of 200 unlabelled photos | Файзрахман | 6 / 9 / 15 | 9.5 | DIP-15, DIP-20 |
| 4 | DIP-34 | Dataset B (AlphaDent) conversion | Файзрахман | 4 / 7 / 12 | 7.3 | DIP-16 |
| 4 | DIP-38 | MVP integration and defects | Әділдабек | 7 / 10 / 18 | 10.8 | DIP-26, DIP-30–DIP-32 |
| 4 | DIP-38 | MVP integration and defects | Файзрахман | 7 / 10 / 18 | 10.8 | DIP-26, DIP-30–DIP-32 |
| 4 | DIP-38 | PA3 release and report | Әділдабек | 4 / 6 / 9 | 6.2 | DIP-26, DIP-30–DIP-32 |
| 4 | DIP-38 | PA3 release and report | Файзрахман | 3 / 4 / 7 | 4.3 | DIP-26, DIP-30–DIP-32 |
| 5 | DIP-19 | LLM baseline script and run | Файзрахман | 6 / 10 / 17 | 10.5 | — |
| 5 | DIP-35 | RQ1: detector vs LLM, statistics | Файзрахман | 7 / 11 / 18 | 11.5 | DIP-16, DIP-19 |
| 5 | DIP-36 | RQ2: load tests, comparison with the model in the worker | Әділдабек | 9 / 13 / 22 | 13.8 | DIP-16, DIP-38 |
| 5 | DIP-34 | RQ3: second dataset, blur and brightness | Файзрахман | 3 / 5 / 9 | 5.3 | DIP-16 |
| 5 | DIP-39 | PA4 report | Әділдабек | 2 / 4 / 7 | 4.2 | DIP-34–DIP-36 |
| 5 | DIP-39 | PA4 report | Файзрахман | 5 / 7 / 11 | 7.3 | DIP-34–DIP-36 |
| 6 | DIP-25 | Usability test with 5 users | Файзрахман | 5 / 8 / 13 | 8.3 | DIP-38 |
| 6 | DIP-40 | Deployment on a server in Kazakhstan | Әділдабек | 3 / 5 / 9 | 5.3 | DIP-38, DIP-39 |
| 6 | DIP-40 | Clean-machine check with the README only | Файзрахман | 2 / 3 / 5 | 3.2 | DIP-38, DIP-39 |
| 6 | DIP-40 | ETR package and defence | Әділдабек | 8 / 12 / 18 | 12.3 | DIP-38, DIP-39 |
| 6 | DIP-40 | ETR package and defence | Файзрахман | 8 / 12 / 18 | 12.3 | DIP-38, DIP-39 |

Expected total: **277 h** (Әділдабек 136, Файзрахман 142); standard deviation 8 h if the tasks are
independent. The course gives 150 h per student, 300 h in total, so the reserve is 23 h (8%). Notional labour cost:
729,000 KZT.

## 10.8 Sprint plan

Ten weeks from 14.12.2026 to 21.02.2027. The dates of PA3, PA4 and ETR follow the target weeks of the syllabus (6, 8, 10) and are
corrected when Moodle shows the deadlines.

| Sprint | Dates | Goal | Tasks | Әділдабек, h | Файзрахман, h |
|---|---|---|---|---|---|
| 1 | 14–20 Dec | PA1 submitted | DIP-28 | 11.3 | 3.2 |
| 2 | 21–27 Dec | Main scenario works from upload to result; PA2 and MTR submitted | DIP-15, DIP-16, DIP-20, DIP-17, DIP-18, DIP-29, DIP-37 | 57.8 | 25.0 |
| 3 | 28 Dec – 10 Jan | All MVP functions, legal gaps closed, E2E tests; two weeks because of the New Year holidays | DIP-30, DIP-31, DIP-32, DIP-26, DIP-33 | 13.8 | 32.5 |
| 4 | 11–24 Jan | PA3: integrated release | DIP-34, DIP-38 | 17.0 | 22.5 |
| 5 | 25 Jan – 7 Feb | PA4: results of RQ1, RQ2, RQ3 | DIP-19, DIP-35, DIP-36, DIP-34, DIP-39 | 18.0 | 34.7 |
| 6 | 8–21 Feb | ETR: server, final report, defence | DIP-25, DIP-40 | 17.7 | 23.8 |

Sprint 2 is overloaded for Әділдабек (58 h in one week), because PA2 and MTR have the same deadline and the missed November and December
work was moved here. From sprint 3 the larger share moves to Файзрахман.

**Critical path:** DIP-15 → DIP-16 → DIP-37 (MTR) → DIP-38 (PA3) → DIP-36 → DIP-39 (PA4) → DIP-40 (ETR). A delay of the model
delays the demo and every experiment.

**A task is done when** the code is merged through a pull request read by the other member, its tests pass in CI, and the documents
are updated.
