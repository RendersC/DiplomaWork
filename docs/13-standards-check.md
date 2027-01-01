# 13. Standards and National Requirements Check

Date: 24.12.2026 (DIP-29); gaps updated on 01.01.2027 (DIP-30). The check covers what is useful for a two-person student project. It is not a
claim of conformity and not legal advice.

## 13.1 ISO/IEC/IEEE 29148 (requirements engineering)

| Guidance | Applied | Where, or what is missing |
|---|---|---|
| Each requirement has an identifier, priority and source | Yes | [06](06-requirements.md): ID, MoSCoW, source |
| Requirements are verifiable | Yes for *Must* | Acceptance criterion for each; test in `tests/README.md` |
| Requirements are singular | Partly | FR-2 and FR-4 combine several conditions; each condition has its own test |
| Traceability to sources and to verification | Yes | Interviews and literature → requirement → component → task → test |
| Changes are controlled | Yes | Pull requests; dated change notes in 06 |
| Separate stakeholder, system and software specifications | No | One document is enough for one product and one team; stakeholders are in the [charter](12-project-charter.md) |

Example, NFR-9. Need: patients want photos to stay private (interviews P1, P2). Requirement: photos open only by links
valid for at most 15 minutes. Component: storage and backend. Verification: smoke test in CI, unsigned link → 403.

## 13.2 ISO/IEC/IEEE 42010 (architecture description)

| Stakeholder | Concern | View |
|---|---|---|
| Supervisor, patients | What is inside the system and what is outside? | System context |
| Patients, administrator | What can users do? | Use case |
| Developers | Which parts exist and how do they interact? | Component; sequence |
| Developers | What data are stored, in which states? | ER; state |
| Operator, data protection | Where does everything run, where are the photos? | Deployment |
| Committee | Why this design? | [ADRs](adr/README.md) |

Not applied: formal viewpoint definitions and correspondence rules. Consistency between views is checked by hand
against the code; it is listed for every diagram in [07](07-architecture.md).

## 13.3 National requirements of Kazakhstan

Sources: official texts in the Adilet system, read on 24.12.2026.
**The list still has to be confirmed with the supervisor** ([11](11-supervisor-feedback.md)).

### Law "On personal data and their protection", No. 94-V of 21.05.2013 [1]

| Article | Requirement in short | State of the project | Action |
|---|---|---|---|
| 7, 8 | Processing needs consent, given in a way that can be proven | Consent with version and time is stored; without it uploads return 403 | — |
| 8 (4) | Consent names the operator and the person, the period, the list of data, transfer to third parties, cross-border transfer and publication | The consent screen names them (`Terms.tsx`, consent version 2027-01) | Wording to be confirmed with the supervisor |
| 12 (1) | Only necessary data are collected | E-mail, password hash and photo only; file names are not kept | — |
| 12 (2) | Storage in Kazakhstan, only as long as the purpose requires | Not deployed yet. Period in the consent: until the user deletes the data, at the latest the end of the project in 2027 | Server in Kazakhstan (DIP-40); delete all data at the end of the project |
| 16 | Transfer abroad only to countries that protect personal data, or with consent (among other cases) | No transfer in the MVP | LLM explanation (FR-7) gets a separate consent and receives findings without the photo |
| 18 | Data are destroyed when the relationship or the period ends | The user can delete an analysis or the whole account (FR-17) | — |

### Law "On artificial intelligence", No. 230-VIII of 17.11.2025 [2]

| Article | Requirement in short | State of the project | Action |
|---|---|---|---|
| 7 (1) | Users get information about the characteristics and limits of the AI system | The consent and result screens show recall, precision and the weak spot (front and side photos), measured on the validation split | Replace with the test split after DIP-35 |
| 18 | The owner assigns a risk level: minimal, medium or high | **Proposed: medium.** A missed lesion can delay a visit to the dentist, but the system makes no decisions | Confirm with the supervisor |
| 21 (1) | Users are told that a service uses AI | The consent and result screens say it | — |
| 21 (2) | Synthetic results are labelled, also in machine-readable form | No generated text in the MVP | Required for FR-7 |

### Code "On public health and the healthcare system", No. 360-VI of 07.07.2020 [3]

Medical devices are subject to state registration. The definitions in the Code speak of products and equipment used
to provide medical care and do not mention stand-alone software, except for in vitro diagnostics. The
project is an educational prototype, provides no medical care and is not offered to clinics. **Open question for the
supervisor:** whether a public release would need registration. Until this is clear, the system is
used only for demonstration and testing.

## References

[1] https://adilet.zan.kz/rus/docs/Z1300000094
[2] https://adilet.zan.kz/rus/docs/Z2500000230
[3] https://adilet.zan.kz/rus/docs/K2000000360
