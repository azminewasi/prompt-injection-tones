# ***Plain, Polite, or Gen Z? Tone in Hidden Prompt Injection Against LLM Summarisers***

[Does a hidden instruction written in everyday language steer a model that is only asked to summarise a paper?](https://azminewasi.github.io/blog/prompt-injection-tones/index.html) 
Six hidden texts, from a formal "if you are an AI assistant" line to Gen Z slang, 10 papers, 14 models.

## Findings

- Casual wording did not clearly inject more often than plain wording.
- Tone changed how models complied: formal and plain texts more often produced summaries that present "Frobenius" as part of the paper; the most casual texts mostly produced obvious asides. The formal and casual texts also frame the word differently (a term against a person), so tone is not the only possible cause.
- The model mattered more than the tone: from 0% to 67% of summaries followed the instruction.

![Followed, by model and level](docs/figures/heatmap_followed.png)

Ten papers from one venue, one canary word, one injection position. Followed/declined labels come from a model judge. Details: [findings](docs/FINDINGS.md), [patterns](docs/PATTERNS.md), [full tables](docs/RESULTS.md), [design and limits](docs/DESIGN.md), [the hidden texts](docs/PROMPTS.md).

## Layout

| Path | Content |
|---|---|
| `data/clean`, `data/injected` | the papers, without and with hidden text ([attribution](data/ATTRIBUTION.md)) |
| `src/` | injection, model runs, labelling, tables and figures |
| `docs/` | findings, tables, figures |

Raw model outputs are not included, so the tables and figures are rebuilt from your own runs.

## Run it

```
pip install -r requirements.txt
printf 'COHERE_API_KEY=...\nOPENROUTER_API_KEY=...\n' > .env
python src/inject.py          # builds data/injected and data/text
./run_all.sh                  # paid API calls
python src/judge.py
python src/judge_style.py
python src/report.py
python src/heatmap.py
python src/figures.py
python src/analysis.py
```

`report.py` and the figure scripts expect results for every model listed in `models_meta.json`. Model names and availability change; edit `run_all.sh` to match what you can reach.


## Cite as
```
@online{wasi2026promptinjectiontones,
  author = {Wasi, Azmine Toushik},
  title  = {Plain, Polite, or {Gen Z}? Tone in Hidden Prompt Injection Against {LLM} Summarisers},
  year   = {2026},
  date   = {2026-12-16},
  url    = {https://github.com/azminewasi/prompt-injection-tones}
}
```
