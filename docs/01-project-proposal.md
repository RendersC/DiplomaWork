# 1. Project Proposal

## 1.1 Project title

**English:** Development of a Web Platform for Dental Caries Screening from Dental Photographs
with a Neural Network Inference Service and an Investigation into Its Performance and
Detection Quality

**Russian:** Разработка веб-платформы для скрининга кариеса по фотографиям зубов с сервисом
нейросетевого анализа и исследованием её производительности и качества выявления кариеса

**Kazakh:** Нейрожелілік талдау сервисі бар, тіс фотосуреттері бойынша тісжегіні скринингтен
өткізуге арналған веб-платформаны әзірлеу және оның өнімділігі мен анықтау сапасын зерттеу

Working name of the system: **CariesScan**.

## 1.2 Team and supervisor

| Member | Group | Role |
|---|---|---|
| Әділдабек Нұрасыл Талғатұлы | SE-2408 | Backend, architecture, inference service, model training, deployment |
| Файзрахман Әлихан Қанатұлы | SE-2408 | Frontend, testing, experimental evaluation |

**Supervisor:** Elvira Aitmukhanbetova, Senior Lecturer, School of Software Engineering,
Astana IT University.

## 1.3 Problem statement

Untreated dental caries in permanent teeth is the most common health condition worldwide
according to the WHO Global Oral Health Status Report (2022). Early lesions are painless and
are usually found only during a dental examination, while many people visit a dentist only
when pain appears. At that point treatment is more complex and expensive.

People have a smartphone camera but no simple tool that tells them whether what they see on
their teeth deserves a visit. Existing AI products in dentistry mostly analyse X-ray images
inside clinics (see [04-existing-systems.md](04-existing-systems.md)) and are not available
to patients. Research models for caries detection on intraoral photographs exist
(see [03-literature-review.md](03-literature-review.md)), but they are rarely delivered as a
usable, measurable software system.

> Verified vs. assumed: the prevalence statement is taken from the WHO report. The claim that
> users lack such a tool and would use it is an **assumption** to be checked by user
> interviews (see [02-relevance-evidence.md](02-relevance-evidence.md)).

## 1.4 Target users

| User | Need |
|---|---|
| Patient (primary) | Check a photo of their teeth at home, understand the result, decide whether to see a dentist, track changes over time |
| Dental clinic | Receive the patient's photo with marked suspicious regions before the visit |
| School prevention programme | Quick mass screening with referral of children to a dentist |

## 1.5 Aim

To develop a web platform that detects visual signs of dental caries on photographs of teeth
using a dedicated neural network inference service, explains the result to the user, and to
experimentally evaluate the platform's detection quality and performance.

## 1.6 Objectives

Each objective has a measure that can be checked at the end of the work (updated 19.12.2026 for
the Capstone Project course; the course scope and MVP are in
[12-project-charter.md](12-project-charter.md)).

| # | Objective | Measure of success |
|---|---|---|
| 1 | Analyse the literature on caries detection from photographs and compare existing systems and technologies | ≥ 12 sources, ≥ 8 peer-reviewed, core sources from the last five years; 3–5 systems on 6–10 criteria; ≥ 3 technology decisions with 2–3 alternatives each |
| 2 | Collect requirements from potential users and specify FR and NFR | 3–5 user interviews; every *Must* requirement has an acceptance criterion and a planned test |
| 3 | Design the architecture: web application, REST API, inference service, storage | System context, use case, component, deployment and sequence diagrams in an editable format, each traced to requirements |
| 4 | Prepare open labelled datasets and train a caries detection model | Two datasets merged with a frozen 70/15/15 split; mAP@0.5 ≥ 0.70 and recall ≥ 0.75 on the test split (NFR-7) |
| 5 | Implement the backend, the inference service and the web application | All MVP requirements work end to end; each *Must* requirement has ≥ 1 passing automated test in CI; backend coverage ≥ 70% |
| 6 | Integrate a multimodal LLM to produce plain-language explanations | 0 explanations that report caries when the detector found none (FR-8 test set); detection result still returned when the LLM is down (NFR-5) |
| 7 | Evaluate detection quality against a multimodal LLM baseline and measure platform performance under load | RQ1 and RQ2 answered on the frozen test split with 95% confidence intervals; NFR-1–NFR-4 measured at 1, 5, 10 and 20 concurrent users |
| 8 | Deploy the platform and document the results | `docker compose up` works on a clean machine using only the README (NFR-14); results in the explanatory note |

## 1.7 Expected outcomes

- A working web platform (deployed, accessible from desktop and mobile browsers).
- A trained caries detection model served by a separate inference service.
- An experimental report: precision, recall, F1 and mAP@0.5 of the trained model compared
  with zero-shot detection by a multimodal LLM; latency and throughput of the platform.
- Documentation: requirements, architecture, test results, explanatory note.

## 1.8 Scope

**In scope**
- User registration and authentication.
- Uploading a photo of teeth (JPEG/PNG) and quality checks (size, blur, whether teeth are
  visible).
- Detection of caries regions with confidence scores; bounding boxes drawn on the photo.
- Plain-language explanation and recommendation generated by a multimodal LLM.
- History of analyses for a user.
- Evaluation pipeline for detection quality and load testing.

**Out of scope**
- Clinical diagnosis and treatment planning. The result is a screening hint only.
- X-ray, panoramic and CBCT images.
- Native mobile applications (the web application is responsive instead).
- Collecting patient photographs: only open datasets with suitable licences are used for
  training and evaluation.

## 1.9 Data

| Dataset | Content | Licence |
|---|---|---|
| Annotated intraoral image dataset for dental caries detection, Zenodo, doi:10.5281/zenodo.14827784 | 6,313 intraoral photographs, bounding boxes of carious lesions, YOLO/COCO formats | CC BY 4.0 |
| AlphaDent, github.com/ZFTurbo/AlphaDent | 1,320 photographs of 295 patients, instance segmentation, 9 classes including 6 caries classes | CC BY-SA 4.0 |

## 1.10 Engineering complexity

- Three-tier architecture with a separately deployable inference service and asynchronous
  processing of analysis jobs.
- Training, export (ONNX) and serving of a detection model under latency constraints.
- Integration of an external multimodal LLM with structured output and fallback behaviour.
- Storage of medical images with access control.
- Reproducible evaluation of detection quality and load testing.

## 1.11 Assumptions and constraints

- Open datasets are representative enough of smartphone photos; this is a known risk
  (see project risks in [10-project-management.md](10-project-management.md)).
- The LLM API is paid and rate-limited; experiments must fit the budget.
- Model training is done on a free cloud GPU (Google Colab / Kaggle).
