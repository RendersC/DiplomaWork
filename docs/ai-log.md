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
