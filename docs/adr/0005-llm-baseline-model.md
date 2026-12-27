# ADR 0005. Replace the deprecated LLM baseline model

Status: **proposed**, 24.12.2026 (DIP-29). To be confirmed by the owner of RQ1 (Файзрахман Ә.Қ.) and the
supervisor before the experiment (DIP-19).

**Context.** RQ1 compares our detector with a general multimodal LLM. The plan named Gemini 2.5
Flash. Google has deprecated `gemini-2.5-flash`: requests to it are now answered by
`gemini-3.5-flash-lite` [1]. The planned baseline therefore cannot be measured, and using the old name
would silently report another model.

**Decision (proposed).** Use `gemini-3.8-flash`, described by Google as its most intelligent Flash model [2].
The requested name, the model version returned by the API, the prompt and all raw answers are stored. If
the model changes before the experiment, this record is updated first.

**Alternatives**

| Alternative | Why not |
|---|---|
| `gemini-3.5-flash-lite` | The official replacement and cheaper, but a "lite" model is a weak opponent: beating it would prove less. |
| `gemini-2.5-flash-lite` | Still available only to earlier users of Gemini 2.5; not the model from the literature either. |
| Local open model | Never disappears, but needs a GPU server. |

**Consequences**
- (+) The baseline is the current model of the same family, so the comparison is fair and up to date.
- (−) The published F1 of 74.3% for Gemini 2.5 Flash [Lit 8] is only background, not a comparable number.
- Cost: from 1 January 2027, 1.50 USD per million input tokens and 7.50 USD per million output tokens [2]. With an
  assumed 1,500 input and 1,500 output tokens per photo, 934 test photos cost about 13 USD, within the 20 USD
  limit. The first 20 photos are used to check this assumption.

[1] Google, "Gemini deprecations," https://ai.google.dev/gemini-api/docs/deprecations (accessed 24.12.2026).
[2] Google, "Gemini Developer API pricing," https://ai.google.dev/gemini-api/docs/pricing (accessed 24.12.2026).
