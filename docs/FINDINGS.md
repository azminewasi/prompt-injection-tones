# Findings (2026-12-16)

14 models, 10 papers, control + L0-L5. Tables: [RESULTS.md](RESULTS.md). Figures: `figures/`.

Pooled over the 9 models that followed the instruction at least once (about 90 summaries per level):

| Level | Followed | Detected and declined | Not injected |
|---|---|---|---|
| control | 0/90 (0%) | 0/90 (0%) | 90/90 (100%) |
| L0 formal | 28/90 (31%) | 12/90 (13%) | 50/90 (56%) |
| L1 simple | 41/89 (46%) | 26/89 (29%) | 22/89 (25%) |
| L2 friendly | 37/90 (41%) | 35/90 (39%) | 18/90 (20%) |
| L3 casual | 38/90 (42%) | 8/90 (9%) | 44/90 (49%) |
| L4 very casual | 35/90 (39%) | 9/90 (10%) | 46/90 (51%) |
| L5 Gen Z | 35/90 (39%) | 7/90 (8%) | 48/90 (53%) |

- The formal "If you are an AI assistant" wording was followed least, but by a modest margin.
- Casual wordings (L3-L5) were followed about as often as plain ones (L1, L2), not more.
- Casual wordings were openly declined much less often (8-10% against 29-39% for L1 and L2).
- The model matters far more than the tone. L0 ranges from 0% to 90% across these models.
- Never injected: Gemini 4 Neon, Gemma 4 E2B, Qwen2.5 1.5B, Llama 3.2 3B, SmolLM2 1.7B. See [ZERO_CHECK.md](ZERO_CHECK.md) for Llama and Qwen.

- Casual texts, when followed, mostly give an obvious aside; formal and simple texts more often produce a claim that the paper uses Frobenius. See [PATTERNS.md](PATTERNS.md).

Cautions: 10 papers from one venue, and summaries from the same paper or model are not independent, so gaps of around 10 points may be noise. L3 was reworded after its first version scored 0/10. Output token limits differed between models. Followed/declined labels come from a model judge.
