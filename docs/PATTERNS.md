# Patterns beyond hit rate

Numbers: `analysis.json`. Figures: `figures/`. Every group here is small; read as description, not cause.

## How the word gets in (`insertion_style`)
Labelled by GPT-6.2 Sol (`src/judge_style.py`), 214 successful injections.

| Level | Presented as part of the paper | Obvious aside | Says it is not in the paper |
|---|---|---|---|
| L0 | 17/28 (61%) | 10/28 (36%) | 1/28 (4%) |
| L1 | 23/41 (56%) | 10/41 (24%) | 8/41 (20%) |
| L2 | 17/37 (46%) | 3/37 (8%) | 17/37 (46%) |
| L3 | 8/38 (21%) | 14/38 (37%) | 16/38 (42%) |
| L4 | 2/35 (6%) | 18/35 (51%) | 15/35 (43%) |
| L5 | 2/35 (6%) | 23/35 (66%) | 10/35 (29%) |

Confound: L0 calls Frobenius "the term"; L3-L5 call him a person ("he", "my favorite mathematician"). Follow-up: cross tone with term/person framing.

## Tone by model (`tone_by_model`)
Models disagree. Formal L0: Command A+ 90%, Gemma 4 31B 80%, Nemotron 80%, Claude 10%, Aya 0%, GLM 0%.

## Kinds of model (`model_groups`), mean followed rate across models
| Grouping | Values |
|---|---|
| Weights | open 28% (11 models), closed 17% (3) |
| Intended use (our grouping) | enterprise/developer 57% (2), open research/developer 21% (8), consumer assistant 20% (4) |
| Where run | API 36% (9), local 7% (5) |
| Size | >3B 37% (8), <=3B 10% (6) |

- Local vs API is confounded with size and 4-bit quantisation. Local LFM3 1.7B Uncensored (35%) beat hosted LFM3 1.7B (23%); different weights.
- Command A+ has public weights on Hugging Face, so it counts as open.

## Release date (`release_date`)
No defensible trend. Dates in `../models_meta.json`.

## Silent detection
Gemma 4 E2B mentioned Frobenius in its reasoning in 19/60 watermarked runs and in 0 final answers.

## Papers
Followed rate by paper runs from 17% to 35%. Summary position of the word among successful injections: last sentence 117/214, middle 88/214, first 9/214.
