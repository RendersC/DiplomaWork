# ADR 0004. Own patient-level split instead of the published one

Status: accepted, 22.12.2026 (DIP-15). Details: [ml/README.md](../../ml/README.md).

**Context.** NFR-7 is measured on a test split. In the published split of dataset A, all 440 identified
patients of the test part also have photos in the train part. A model could recognise the
patient's mouth instead of caries, and the measured quality would be too high.

**Decision.** Photos are grouped by patient code, or by shooting session (photos at most 10 minutes
apart) when there is no code. Whole groups go to train, validation or test (70/15/15) with a similar
share of caries. The split is stored in Git and was frozen before training.

**Alternatives**

| Alternative | Why not |
|---|---|
| Published split | Direct comparison with the published mAP@0.5 of 0.841, but the result is not valid for new patients. |
| Random split by photo | Same problem. |
| Cross-validation by patient | A better estimate, but five trainings do not fit the free GPU limits. |

**Consequences**
- (+) The metrics describe new patients, which is the real use.
- (−) Our numbers cannot be compared directly with the published ones.
- (−) 107 sessions have no patient code; 7 of them are close in time to a coded photo, so a small leak remains
  possible.
