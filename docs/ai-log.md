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

After the merge the assistant also created the tag `pa1`, uploaded the report and the repository
link to Moodle at the user's request, and closed DIP-28.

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
