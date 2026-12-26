# AI Usage Statement

The team uses an AI coding assistant (Claude Code by Anthropic) as a tool. This statement
describes what it was used for and what was done by the team. Key prompts are kept in
[ai-log.md](ai-log.md).

## Pre-defense 1 (October 2026)

### What the assistant was used for

- Drafting and structuring the text of the documentation in `docs/`.
- Searching for literature and cross-checking bibliographic data (DOIs).
- Generating PlantUML code for the diagrams and the markup of the clickable prototype.
- Helper scripts for the Git workflow (branch, commit, pull request).
- Consistency checks between documents (requirement IDs, references, deadlines).

### What was done by the team

- Choice of the topic, the scope and the target users.
- Interview with a dentist (in person, with the prototype) and interviews with four
  potential users; the notes in `docs/interviews/` are based on these conversations.
- Decisions on the architecture, technologies and evaluation approach.
- Review of every pull request by the other team member before merging.
- Verification of the literature sources and final responsibility for all content.

### Note on the commit history

The assistant automatically added itself as a co-author ("Co-authored-by: Claude") to two
commits (DIP-7 and DIP-11). The trailer was removed from the history on 21.10.2026; the
contributors list in the GitHub sidebar may still show it until GitHub refreshes its data.

## Capstone Project, PA1 (19.12.2026)

| Item | Value |
|---|---|
| Tool and version | Claude Code (Anthropic), model Claude Opus 5.5 |
| Used by | Әділдабек Н.Т., 19.12.2026, task DIP-28 |
| Parts of the work | Gap analysis of PA1 against the repository; drafts of [12-project-charter.md](12-project-charter.md), the measurable objectives in [01](01-project-proposal.md), the re-plan and risk R10 in [10](10-project-management.md), the README and the PA1 report; the update search and reference check in [03](03-literature-review.md) and [04](04-existing-systems.md); creation of the YouTrack task DIP-28, the branch and the pull request |

### How the output was verified

- Every DOI was resolved through the Crossref and DataCite APIs, and every URL was opened
  (HTTP 200) on 19.12.2026. Bibliographic data were copied from these records, not written
  from memory.
- The record counts in [03](03-literature-review.md) §3.1 come from the OpenAlex API and can
  be reproduced with the queries listed there.
- Facts about the three new sources [18–20] were taken from their abstracts. The team reads the
  full texts before they are used in the thesis.
- No data or experimental results were generated: no experiments have been run yet.

### What remains the team's responsibility

- The MVP, success criteria, research questions and the division of responsibilities in the
  charter are proposals. They become team decisions only after the other member's review of the
  pull request and the supervisor's confirmation (recorded in [11](11-supervisor-feedback.md)).
- Each member must be able to explain every part of the submission in the oral defence; a part
  that cannot be explained is graded 0 under the course rules.

## Capstone Project, PA2 and the prototype (22–26.12.2026)

| Item | Value |
|---|---|
| Tool and version | Claude Code (Anthropic), model Claude Opus 5.6 |
| Used by | Әділдабек Н.Т.: DIP-7, DIP-15, DIP-16, DIP-17, DIP-20, DIP-29. Файзрахман Ә.Қ.: DIP-18, DIP-31 |
| Parts of the work | **Code:** most of the code and tests of the dataset split, training, inference service, backend, deployment and web application was written with the assistant. **Documents:** drafts of all PA2 sections, diagrams, ADRs, estimates and the report. **Process:** pull request texts, YouTrack tasks, automated reviews of pull requests #22 and #25; the comments of Файзрахман Ә.Қ. in #16, #18, #19, #21 and #23 were also written with the assistant |
| Verification | Automated tests and CI, checks listed in [ai-log.md](ai-log.md) |

### Contribution of the members

Compiled on 26.12.2026 from the Git history, pull requests and project records; both members have to confirm it.

| Area | Әділдабек Н.Т. | Файзрахман Ә.Қ. |
|---|---|---|
| Topic, scope and target users | Chosen by both members | Chosen by both members |
| Research and documents (October 2026, with AI drafting) | Proposal, literature review, technology comparison, requirements, architecture | Relevance evidence, notes of five interviews, comparison of systems, prototype, verification plan |
| Implementation (with AI) | Tasks for dataset split, training, inference service, backend and deployment | Web application: main scenario, history and deletion |
| Work outside the assistant | Started the training in Colab with own account and Google Drive; approved the merge of #22 and #25; contact with the supervisor | Reported the random failure of the smoke test; merged #15, #16, #18–#21 and #23 |

Effort hours, risk probabilities and costs, the proposed LLM baseline and the AI risk level are proposals of the assistant. They become
team decisions after the review by both members and the answers of the supervisor ([11](11-supervisor-feedback.md)). Each member must be able to
explain the code and documents of their own tasks without the assistant.
