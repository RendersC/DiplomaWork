# AI Prompt Log

The Capstone Project rules require key prompts to be kept in the repository. Each entry gives
the date, tool, the prompt (original language, quoted as written; file paths shortened), what
the assistant produced and how the output was checked. The policy and the summary of AI use
are in [ai-usage.md](ai-usage.md).

Prompts used for the pre-defense 1 materials (October 2026) were not logged at the time; that
use is described in [ai-usage.md](ai-usage.md). Logging starts with PA1.

## 19.12.2026 — PA1 (DIP-28)

Tool: Claude Code (Anthropic), model Claude Opus 5.5. User: Әділдабек Н.Т.

### Prompt 1 — reading the course requirements

> кароче у нас дипломная работа все в этой папке прочти редми файл, https://lms.astanait.edu.kz/
> вот отслюда если в что бери документы и тд отсюда, и у нас тут "Методические указания к
> выполнению ДП(Р).pdf" вот док дипломки прочти, "PA1 Problem Definition and Related Work.docx"
> и вот первый ассаймент | Ознакомься

Translation: "Our diploma work is in this folder, read the README. Take documents from the LMS
if needed. Read the diploma guidelines PDF and the first assignment (PA1). Get familiar with
them."

Output: a summary of the guidelines, the course syllabus (read from the LMS) and PA1; the
Moodle deadlines; a table of what PA1 requires against what the repository already has (missing:
charter, MVP for the course, measurable success criteria, explicit research questions, tag
`pa1`, prompt log, Word report).

Checked by: the team, against the PA1 assignment text and the syllabus.

### Prompt 2 — preparing PA1

> Да делай все что надо

Translation: "Yes, do everything that is needed" (answer to the assistant's proposal to write
the charter with the MVP, success criteria and research questions, `docs/ai-log.md`, the Word
report of at most 10 pages, and the tag `pa1`).

Output:
- YouTrack task DIP-28 and branch `DIP-28-pa1`.
- [12-project-charter.md](12-project-charter.md); measurable objectives in [01](01-project-proposal.md);
  RQ labels in [09](09-verification-plan.md); re-plan, course tasks and risk R10 in [10](10-project-management.md);
  README section on the course.
- [03](03-literature-review.md): search protocol, update search in OpenAlex, three new 2026
  sources [18–20], references in IEEE style; [04](04-existing-systems.md): corrected sources.
- [ai-usage.md](ai-usage.md) section for PA1 and this log.
- The PA1 report (Word).

Checked by: scripts that resolved every DOI in Crossref/DataCite and opened every URL
(19.12.2026); OpenAlex queries listed in 03 §3.1; review of the pull request by the other team
member before merging.

## 22.12.2026 — Project check, dataset split and training (DIP-15, DIP-16)

Tool: Claude Code (Anthropic), model Claude Opus 5.6. User: Әділдабек Н.Т.

### Prompt 1

> так проанализируй проект все ли нормально идет нету ли ошибок

Translation: "Analyse the project: is everything going well, are there any errors?"

Output: a list of inconsistencies between the documents and a plan until 27.12.2026.

### Prompt 2

> да начинай

Translation: "Yes, start" (answer to the proposal to begin with DIP-15 and DIP-16).

Output:
- `ml/dataset_a.py`, the frozen manifest `ml/splits/dataset_a_v1.csv`, `ml/train.py`,
  `ml/notebooks/train_colab.ipynb`, tests, `ml/README.md`.
- The finding that the published split of dataset A mixes patients, and the change in
  [09](09-verification-plan.md) §9.2 that follows from it.

Checked by: automated tests; file names of the whole archive (patient overlap); the 232 label
files of the published test part (invalid boxes); a trial run of training, ONNX export and
evaluation on 34 real photos. The full training had not been run at that point.

### Prompt 3

> да продолжай

Translation: "Yes, continue" (answer to the proposal to build the inference service and the backend and to correct the
documents).

Output: `src/inference` (DIP-20); `src/backend`, `docker-compose.yml`, `tests/smoke` (DIP-17); corrections of the
requirements (DIP-7).

Checked by: 14 tests of the inference service and a comparison with the Ultralytics library on 2 images; 23 backend tests;
the smoke test on the whole deployment in CI. The self-check comments in the pull requests were also written with the assistant.

## 24.12.2026 — Frontend skeleton (DIP-18)

Tool: Claude Code (Anthropic), model Claude Opus 5.6. User: Файзрахман Ә.Қ.

### Prompt 1 — React screens

> React [...] Залей что есть в ветку DIP-18-frontend-skeleton. Экраны: вход → согласие →
> загрузка фото → результат с рамками.

Translation: "React [...] Push what you have to the branch DIP-18-frontend-skeleton. Screens:
login → consent → photo upload → result with boxes." (a message of the other team member, passed
to the assistant)

Output: `src/frontend`, `.github/workflows/frontend.yml`, README changes.

Checked by: the assistant, with a browser script at 390 px width against the Docker Compose
deployment with the stub model (box coordinates compared with the API, also for a rotated photo;
the "no findings", "failed" and "processing" screens with mocked answers). Review by the team: in
the pull request.

## 24.12.2026 — PA2 (DIP-29) and the smoke test (DIP-17)

Tool: Claude Code (Anthropic), model Claude Opus 5.6. User: Әділдабек Н.Т.

### Prompt 1

> tests/smoke/smoke.py иногда падает на регистрации (у меня 7 отказов из 30). Случайный пароль получается слишком похожим
> на email. Сам backend исправен, поправить нужно только тест.

Translation: "tests/smoke/smoke.py sometimes fails at registration (7 refusals of 30 for me). The random password is too similar
to the e-mail. The backend is fine, only the test needs a fix." (a message of the other team member)

Output: the fix in pull request #23. Checked by: 10,000 generated pairs, none refused.

### Prompt 2

> Алиханау сообщение отправил, а училке все завтра покажу а остальное сам сделай

Translation: "I sent the message to Alikhan, tomorrow I will show everything to the teacher, do the rest yourself."

Output:
- An automated review of pull request #22, marked as such in the comment, and its merge.
- PA2: backlog and requirement changes in [06](06-requirements.md); [07](07-architecture.md) with four new and three updated diagrams;
  [ADRs](adr/README.md); [13](13-standards-check.md); effort estimate, sprint plan and risk register in
  [10](10-project-management.md); test mapping in `tests/README.md`; the PA2 report (Word); YouTrack tasks DIP-29–DIP-40.

Checked by: the texts of the three laws were read in Adilet; the prices, the exchange rate and the Gemini deprecation notice were read on the pages cited in the
documents; diagrams and test names were compared with the code; sums were calculated by a script.
**Not checked by a person yet:** effort, probabilities and costs of risks are proposals of the assistant and have to be reviewed by both members.

## 26.12.2026 — Contributions in PA2 (DIP-29) and review of pull request #25

Tool: Claude Code (Anthropic), model Claude Opus 5.6. User: Әділдабек Н.Т.

### Prompt 1

> сам распредели и напиши в док, а остальное сам проверь

Translation: "Distribute it [the contribution of the members] yourself and write it in the document, and check the rest yourself."

Output: the contribution table in [ai-usage.md](ai-usage.md) and in the PA2 report; an automated review and the merge of #25;
updated task states in [10](10-project-management.md).

Checked by: Git history and pull requests. Both members still have to confirm the table.

### Prompt 2

> PR 17 проверил и смерджил [...] Посчитай precision и recall по ракурсам на validation и допиши это ограничение в ml/README.md и отчёт.

Translation: "I checked and merged PR 17 [...] Calculate precision and recall for each view on validation and add this limitation to
ml/README.md and the report." (a message of the other team member)

Output: results of the first model and the limitation in the documents and the report; four random validation photos for the demo.
Checked by: counts from the manifest; one run of the model on the four photos. Metrics for each view are not done yet.

## 26.12.2026 — MTR report (DIP-37)

Tool: Claude Code (Anthropic), model Claude Opus 5.6. User: Әділдабек Н.Т.

Prompt: a message of the other team member, "Отчёт MTR уже пишешь?" ("Are you already writing the MTR report?"), after the
request of 24.12.2026 to do the rest. Output: the MTR report, the burndown chart and its script; an automated review and the merge of #26.
Checked by: dates of the merges and estimates in [10](10-project-management.md). Both members have to read the report.

### Prompt 2 (27.12.2026)

> 3 скачивай

Translation: "3: download" (the validation photos, to calculate metrics for each view). Output: `ml/eval_views.py` with tests,
`ml/metrics_val_views.json`, tables in [ml/README.md](../ml/README.md) and the MTR report.
Checked by: 3 tests; the total agrees with the independent Ultralytics result (0.707 / 0.938 and 0.709 / 0.940).
