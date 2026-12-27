# 11. Supervisor Feedback

Supervisor: Elvira Aitmukhanbetova, Senior Lecturer, School of Software Engineering.

Each comment received from the supervisor on a deliverable is recorded here together with the
team's decision and the change that addressed it (commit or pull request).

| # | Date | Deliverable | Supervisor comment | Decision | Change (PR / commit) | Status |
|---|---|---|---|---|---|---|
| 1 | 24.10.2026 | All pre-defense 1 deliverables (repository, YouTrack, report) | The deliverables were reviewed and accepted; no further changes requested for pre-defense 1. | Proceed with submission. | — | Closed |
| 2 | 24.10.2026 | UX prototype: user-flow figure in the report (Appendix B) | The prototype user-flow figure is not readable: it was rotated and scaled down to fit one page. | Split the flow into two figures (part 1: S1, S3; part 2: S2, S4, S5) shown without rotation; keep them in the repository. | `prototype/flow/user-flow-1.png`, `prototype/flow/user-flow-2.png` (DIP-12 pull request) | Done |

## Questions for the supervisor (PA2, state on 27.12.2026)

These questions have not been asked yet; they will be discussed at the next class. Answers and changes are added to the table above.

| # | Question | Where |
|---|---|---|
| Q1 | Is the MVP confirmed, with the LLM explanation after it? | [12](12-project-charter.md) §12.5 |
| Q2 | Are the priority changes accepted: FR-8 and NFR-5 to *Should*; new *Must* FR-17 and NFR-16? | [06](06-requirements.md) §6.3 |
| Q3 | Is the list of national requirements complete? Is "medium" the right AI risk level? Is registration as a medical device relevant? | [13](13-standards-check.md) §13.3 |
| Q4 | Can the LLM baseline be changed to `gemini-3.8-flash`? | [ADR 0005](adr/0005-llm-baseline-model.md) |

## Meetings

| Date | Format | Participants | Topics | Agreed actions |
|---|---|---|---|---|
| 24.10.2026 | Online call | Supervisor, team | Review of pre-defense 1 deliverables: repository, YouTrack project, report | Make the prototype user-flow figure readable (comment 2); submit pre-defense 1 |
