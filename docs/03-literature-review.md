# 3. Literature Review

## 3.1 Search protocol

| Item | Value |
|---|---|
| Databases | Original search (October 2026, DIP-4): Crossref, OpenAlex, PubMed/PMC, Google Scholar. Update search (19.12.2026, DIP-28): OpenAlex, title and abstract fields |
| Queries | Q1 `caries AND (photograph OR photographs OR "intraoral images" OR "intraoral photos") AND ("deep learning" OR "convolutional neural network" OR "artificial intelligence")`; Q2 `caries AND smartphone AND ("deep learning" OR "artificial intelligence" OR "neural network")`; Q3 `caries AND (YOLO OR "object detection")`; Q4 `caries AND ("large language model" OR ChatGPT OR Gemini OR GPT-4o)` |
| Period | 2016–2026. Core sources are from 2021–2026 because the field changes quickly; YOLO (2016), Schwendicke et al. (2020) and Zhang et al. (2020) are kept as foundational works |
| Inclusion | Peer-reviewed studies of caries detection or classification on photographs (intraoral camera, DSLR, smartphone); open datasets of intraoral photographs; evaluations of multimodal LLMs on dental photographs; works defining the methods the project uses; official reports on prevalence |
| Exclusion | Radiographs, panoramic images or CBCT only; no quantitative results; preprints, code deposits and book chapters without peer review; no English abstract; duplicates |
| Duplicates | Removed by DOI, then by normalised title |
| Quality appraisal | Peer-reviewed venue; size and source of the image set stated; reference standard described (who labelled the images); metrics defined; separate test set. Weaknesses are recorded in the "Relevance / limitation" column of 3.3 |
| Verification | Every DOI was resolved in Crossref (articles) or DataCite (dataset) on 19.12.2026; all resolved, and bibliographic data in 3.4 were taken from these records |

**Record counts of the update search (OpenAlex, 19.12.2026)**

| Query | 2016–2026 | 2021–2026 |
|---|---|---|
| Q1 photographs + AI | 190 | 187 |
| Q2 smartphone + AI | 70 | 69 |
| Q3 YOLO / object detection | 173 | 170 |
| Q4 LLMs | 90 | 88 |
| Union of Q1–Q4 after removing duplicates | — | 447 |

The original October selection screened results by title and abstract and kept 17 sources;
record counts of that search were not logged. The update search covered work published after
it: the 15 most relevant records per query Q1–Q3 published from 1.10.2026 were screened by
title and abstract. Three met the inclusion criteria and were added [18–20]. The others were
radiograph studies, other dental tasks, code or dataset deposits, preprints and book chapters.

Total: **20 sources**, of which **18 are peer-reviewed scientific publications** (15 of them
from 2021–2026) and 2 are an official report and technical documentation.

## 3.2 Critical review

### What is already known

**Photographs are a viable input for caries detection.** Kühnisch et al. [3] showed that a CNN
trained with transfer learning on 2,417 standardised intraoral photographs detects caries in
92.5% of cases against an expert reference. Zhang et al. [2] reached an image-level AUC of
85.7% on 3,932 photographs taken with *consumer* cameras, but box-level sensitivity was only
64.6%, i.e. the model finds that "something is wrong" in a photo more reliably than it
localises the lesion. The same gap exists for humans: in a community study of 600 children,
dentists who assessed smartphone photographs taken from five angles had 87.9% sensitivity at
the level of the person but only 50.3% at the level of the tooth (κ 0.624 vs 0.426) [19]. The
gap is therefore a limit of photographs, not only of models. This is why the project reports
both image-level and lesion-level metrics and asks for several views of the teeth.

**Smartphone images are harder.** The systematic review by Moharrami et al. [1] (19 studies)
reports F1 of 68.3–95.4% for professional cameras but only 42.8–80% for smartphone cameras,
and notes that metrics are reported inconsistently. Krothapalli & Kapalavayi [12] reach the
same conclusion: saliva, lighting and camera angle degrade quality, and early (non-cavitated)
lesions remain difficult. Thanh et al. [4] confirm this numerically: YOLOv3 reached 87.4%
sensitivity for cavitated lesions on iPhone photos, but only 36.9% for visually non-cavitated
lesions. Kang & Kim [10] show that self-taken smartphone images are feasible for a screening
aid (sensitivity ≥ 86%) but that inter-examiner agreement between dentists was only
κ = 0.36–0.41, so the "ground truth" itself is uncertain. The most recent smartphone study,
Lan et al. [18], is the closest to our use case: it trained a detector on 463 photographs of
children's teeth taken by parents under non-standardised conditions and frames the output as
*referral triage*, not diagnosis. On a later hold-out set it reached mAP@50 85.4%
(sensitivity 80.9%, specificity 91.0%) and 80.9% on low-quality images. However, the hold-out
came from the same platform, and the authors themselves call for external validation. We
follow the same "screening, then referral" framing and add the cross-dataset test they lack.

**One-stage detectors dominate recent work.** YOLO [14] frames detection as a single
regression problem and is fast enough for interactive use. Recent caries studies use YOLO
variants: YOLOX in ToothNet (F1 0.81 at tooth level, better than a dentist with one year of
experience) [5]; YOLOv8s as the best of five models (mAP@0.5 = 0.841) on the open dataset of
6,313 images [6]; YOLOv12x vs YOLOv8x with ICDAS classes (mAP@0.5 0.762 vs 0.736) [9];
WaveViT-YOLO on the same open dataset (mAP@0.5 0.814) [11]; ArchCaries-YOLO26 with two custom
modules for tooth-arch context and box refinement (mAP@50 0.951 on a public dataset, 0.920 on
a clinical one) [20]. Two observations matter for the project. First, accuracy figures are not
comparable across studies because the datasets and splits differ, so a fair comparison needs
our own baseline on our own split. Second, [11] reports that its pre-processing stage adds
~235 ms per image on CPU, making the pipeline not real-time, and custom modules such as those
in [20] are harder to export and serve. **Architecture and serving decisions matter, not only
accuracy.** We therefore start with a standard Ultralytics YOLO model that exports to ONNX,
and consider newer variants only if NFR-7 is not met.

**Open datasets now exist.** Until 2025 almost all work used private clinic data. The dataset
of Faizan Ahmed et al. [6] (6,313 images, CC BY 4.0) and AlphaDent [7] (1,320 DSLR
photographs, instance segmentation, 9 classes, open licence) make reproducible work possible
without collecting patient photos. Limitations: [6] was captured with a single mobile device
in one region and age group (10–24 years); [7] uses DSLR images, which differ from smartphone
photos.

**Multimodal LLMs are not a replacement for a trained detector.** Khalid et al. [8] compared
ChatGPT-4o and Gemini 2.5 Flash with a YOLOv5s-based CNN on intraoral images: the CNN reached
F1 88.0%, Gemini 74.3%, ChatGPT-4o 68.7%, and the difference was significant. The study used
only 22 images, so the effect size is uncertain, but the direction is clear. This motivates
the project design: the detector finds lesions, the LLM only explains the result. It also
makes the LLM a natural **baseline**: it is what a patient can already use, and our test set
is about 40 times larger than in [8].

**Context and constraints.** The WHO Global Oral Health Status Report [15, 16] identifies
untreated caries as the leading oral condition worldwide (oral diseases affect close to
3.5 billion people). Schwendicke et al. [13] list the reasons AI has not reached routine
dental practice: limited data, weak methodological standards, unclear practical value, and
ethics/responsibility. The project addresses the first two by using open data and
standardised metrics, and the last one by positioning the system as screening, not
diagnosis.

### Limitations the project takes into account

| Limitation found in the literature | How the project responds |
|---|---|
| Lesion-level performance is much lower than image-level, for models [2] and for dentists [19] | Report both image-level and box-level metrics; photo tips ask for several views |
| Smartphone images give lower F1 than professional cameras [1, 12] | Photo quality check before inference; report results per image source and on a low-quality subset, as in [18] |
| Early lesions are poorly detected [4, 12] | Present results as "signs of caries", not as staging; no diagnostic claims |
| Inconsistent metrics across studies [1] | Fixed metric set: precision, recall, F1, mAP@0.5, mAP@0.5:0.95 |
| Results are not comparable across datasets and splits [6, 9, 11, 20] | Own baseline on our own frozen split; published numbers used only as context |
| Low inter-examiner agreement [10, 19] | Use dentist-verified open labels; discuss label uncertainty in results |
| Heavy pipelines and custom modules are slow or hard to serve [11, 20] | Measure end-to-end latency; export the model to ONNX; keep pre-processing light |
| LLMs underperform trained CNNs, but evidence is small [8] | LLM used for explanation; compared as a baseline on a large test set, not used for detection |
| Single-device, single-region data and internal-only validation [6, 18] | Combine two datasets [6, 7]; report cross-dataset results |

### Research gap

Existing studies optimise model accuracy on fixed test sets. Even the study closest to our use
case [18] evaluates accuracy only. They rarely deliver the model as a working software system
and do not report system-level properties: end-to-end latency, throughput under load, failure
behaviour when the photo is unusable, or how a free general-purpose LLM compares on the same
data. This project combines a trained detector with a multimodal LLM in one platform and
evaluates **both detection quality (RQ1) and system performance (RQ2)**, which matches the
Software Engineering focus of the diploma. Research questions and baselines:
[12-project-charter.md](12-project-charter.md) §12.8.

## 3.3 Analysis table

| # | Source | Year | Data | Method | Key result | Relevance / limitation |
|---|---|---|---|---|---|---|
| 1 | Moharrami et al., *Oral Diseases* | 2023 | 19 studies | Systematic review (QUADAS-2) | F1 42.8–80% smartphone vs 68.3–95.4% professional | Sets expectations; metrics inconsistent |
| 2 | Zhang et al., *Oral Diseases* | 2020 | 3,932 consumer-camera photos | SSD-based ConvNet, hard negative mining | AUC 85.7%; box sensitivity 64.6% | Image vs lesion level gap |
| 3 | Kühnisch et al., *J Dent Res* | 2021 | 2,417 photos | CNN, transfer learning | 92.5% correct detection | Standardised photos, not smartphone |
| 4 | Thanh et al., *Applied Sciences* | 2022 | 1,902 iPhone photos | Faster R-CNN, YOLOv3, RetinaNet, SSD | YOLOv3 sens. 87.4% cavitated, 36.9% non-cavitated | Smartphone; early lesions hard |
| 5 | Xiong et al., *BMC Oral Health* | 2024 | 1,020 photos | ToothNet (YOLOX) | Tooth-level F1 0.81 > 1-year dentist | Detector beats junior clinician |
| 6 | Faizan Ahmed et al., *Scientific Data* | 2025 | 6,313 photos (open, CC BY 4.0) | YOLOv5/8/11, SSD, Faster R-CNN | YOLOv8s mAP@0.5 0.841 | **Training data**; single device |
| 7 | Sosnin et al., *Computer Optics* (AlphaDent) | 2025 | 1,320 DSLR photos (open) | Instance segmentation | High-quality predictions; code open | **Second dataset**; DSLR domain |
| 8 | Khalid et al., *BMC Oral Health* | 2026 | 22 images | GPT-4o, Gemini 2.5 Flash vs YOLOv5s | CNN F1 88.0% vs Gemini 74.3% vs GPT-4o 68.7% | **LLM baseline**; small sample |
| 9 | Tao et al., *BMC Oral Health* | 2026 | 1,606 photos | YOLOv12x vs YOLOv8x, ICDAS | mAP@0.5 0.762 vs 0.736; blur robustness | Newer YOLO helps; blur matters |
| 10 | Kang & Kim, *Frontiers in Oral Health* | 2026 | 70 adults, self-taken photos | YOLOv6-L6 | Sens. ≥ 86%, spec. > 97% | Self-screening feasible; κ 0.36–0.41 |
| 11 | Neji et al., *Applied Sciences* | 2026 | Open dataset [6] | WaveViT-YOLO (YOLOv9m) | mAP@0.5 0.814; 262 ms/image end-to-end | Latency of pre-processing |
| 12 | Krothapalli & Kapalavayi, *J Global Oral Health* | 2025 | Review | Systematic review, smartphone | Good for cavities, weak for early lesions | Screening use-case |
| 13 | Schwendicke et al., *J Dent Res* | 2020 | — | Narrative review | Barriers: data, rigour, value, ethics | Foundational context |
| 14 | Redmon et al., *CVPR* | 2016 | — | YOLO | One-stage real-time detection | Foundational method |
| 15 | Jain et al., *Oral Diseases* | 2023 | WHO data | Report analysis | ~3.5 bn people with oral disease | Problem relevance |
| 16 | WHO, Global Oral Health Status Report | 2022 | Global data | Official report | Untreated caries leading condition | Problem relevance |
| 17 | Ultralytics YOLO and ONNX Runtime documentation | 2026 | — | Technical docs | Training, export, inference APIs | Implementation reference |
| 18 | Lan et al., *International Dental Journal* | 2026 | 463 smartphone photos of children (5,279 teeth), non-standardised | MS-PANet detector vs other detectors and human raters | Hold-out mAP@50 85.4% (low-quality 80.9%); sens. 80.9%, spec. 91.0% | **Closest use case** (referral triage); internal validation only |
| 19 | Naqvi et al., *PLOS Global Public Health* | 2026 | 600 children, smartphone photos from 5 angles | Tele-dentistry vs clinical exam (no AI) | Person-level sens. 87.9%, tooth-level 50.3% | Human limit of photo-based screening; multi-view photos |
| 20 | Guo et al., *Frontiers in Medicine* | 2026 | Public and clinical intraoral photo datasets | ArchCaries-YOLO26 (custom modules) | mAP@50 0.951 public, 0.920 clinical | Newest YOLO; custom modules harder to serve |

## 3.4 References (IEEE)

1. M. Moharrami, J. Farmer, S. Singhal, E. Watson, et al., "Detecting dental caries on oral photographs using artificial intelligence: A systematic review," *Oral Diseases*, vol. 30, no. 4, pp. 1765–1783, 2023, doi: 10.1111/odi.14659.
2. X. Zhang, Y. Liang, W. Li, C. Liu, et al., "Development and evaluation of deep learning for screening dental caries from oral photographs," *Oral Diseases*, vol. 28, no. 1, pp. 173–181, 2020, doi: 10.1111/odi.13735.
3. J. Kühnisch, O. Meyer, M. Hesenius, R. Hickel, and V. Gruhn, "Caries detection on intraoral images using artificial intelligence," *Journal of Dental Research*, vol. 101, no. 2, pp. 158–165, 2021, doi: 10.1177/00220345211032524.
4. M. T. G. Thanh, N. Van Toan, V. T. N. Ngoc, N. T. Tra, et al., "Deep learning application in dental caries detection using intraoral photos taken by smartphones," *Applied Sciences*, vol. 12, no. 11, Art. no. 5504, 2022, doi: 10.3390/app12115504.
5. Y. Xiong, H. Zhang, S. Zhou, M. Lu, et al., "Simultaneous detection of dental caries and fissure sealant in intraoral photos by deep learning: A pilot study," *BMC Oral Health*, vol. 24, Art. no. 553, 2024, doi: 10.1186/s12903-024-04254-1.
6. S. M. Faizan Ahmed, M. H. Ghori, A. Khalid, A. Nooruddin, et al., "Annotated intraoral image dataset for dental caries detection," *Scientific Data*, vol. 12, Art. no. 1297, 2025, doi: 10.1038/s41597-025-05647-9. Dataset: doi: 10.5281/zenodo.14827784.
7. E. Sosnin, Y. Vasil'ev, R. Solovyev, A. Stempkovskiy, et al., "AlphaDent: A dataset for automated tooth pathology detection," *Computer Optics*, 2025, doi: 10.18287/coj1802. Dataset: https://github.com/ZFTurbo/AlphaDent.
8. A. Khalid, A. Nooruddin, N. Naved, S. M. F. Ahmed, et al., "Assessing diagnostic performance of multimodal LLMs and a custom convolutional neural network in tooth-level caries detection and localization," *BMC Oral Health*, vol. 26, Art. no. 1376, 2026, doi: 10.1186/s12903-026-08590-2.
9. R. Tao, M. Zhang, Y. Sun, F. Wang, et al., "Deep learning-based classification of dental caries from intraoral photographs using ICDAS criteria," *BMC Oral Health*, vol. 26, Art. no. 2307, 2026, doi: 10.1186/s12903-026-09688-3.
10. J.-Y. Kang and H.-K. Kim, "Feasibility of multi-class dental caries detection using deep learning–based smartphone images: A pilot prospective study," *Frontiers in Oral Health*, vol. 7, Art. no. 1805448, 2026, doi: 10.3389/froh.2026.1805448.
11. I. Neji, I. Filali, and R. Ejbali, "WaveViT-YOLO: A hybrid architecture for dental caries detection in intraoral photographs," *Applied Sciences*, vol. 16, no. 16, Art. no. 8257, 2026, doi: 10.3390/app16168257.
12. N. Krothapalli and N. Cherukumalli Kapalavayi, "Deep learning in dental diagnostics: Caries detection through smartphone photographs – A systematic review," *Journal of Global Oral Health*, vol. 8, pp. 91–97, 2025, doi: 10.25259/jgoh_30_2025.
13. F. Schwendicke, W. Samek, and J. Krois, "Artificial intelligence in dentistry: Chances and challenges," *Journal of Dental Research*, vol. 99, no. 7, pp. 769–774, 2020, doi: 10.1177/0022034520915714.
14. J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, "You only look once: Unified, real-time object detection," in *Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR)*, 2016, pp. 779–788, doi: 10.1109/CVPR.2016.91.
15. N. Jain, U. Dutt, I. Radenkov, and S. Jain, "WHO's global oral health status report 2022: Actions, discussion and implementation," *Oral Diseases*, vol. 30, no. 2, pp. 73–79, 2023, doi: 10.1111/odi.14516.
16. World Health Organization, *Global Oral Health Status Report: Towards Universal Health Coverage for Oral Health by 2030*. Geneva, Switzerland: WHO, 2022. [Online]. Available: https://www.who.int/publications/i/item/9789240061484
17. Ultralytics, "Ultralytics YOLO documentation," and ONNX Runtime, "ONNX Runtime documentation." [Online]. Available: https://docs.ultralytics.com and https://onnxruntime.ai/docs (accessed Dec. 19, 2026).
18. H. Lan, Y. Li, P. Wu, J. Guo, T. Qin, J. Zou, et al., "Deep learning-based referral triage for childhood caries screening using smartphone photographs," *International Dental Journal*, vol. 77, no. 1, Art. no. 111272, 2026, doi: 10.1016/j.identj.2026.111272.
19. S. K. Naqvi, Y. Ali, M. Rathi, Z. Ali, M. Sajid, S. Imran, et al., "Diagnostic accuracy of smartphone-based tele dentistry: Individual- and tooth-level findings from a community study," *PLOS Global Public Health*, vol. 6, no. 11, Art. no. e0005913, 2026, doi: 10.1371/journal.pgph.0005913.
20. Z. Guo, S. Wu, P. Zhang, D. Xue, and Z. Chen, "ArchCaries-YOLO26: A dentition-aware framework for automated detection of primary and permanent tooth caries in intraoral photographs," *Frontiers in Medicine*, vol. 13, Art. no. 1955589, 2026, doi: 10.3389/fmed.2026.1955589.

Years are the year of first publication as recorded in Crossref (online-first articles may
appear in a later printed issue).
