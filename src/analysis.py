"""Compute every pattern from the raw results into docs/analysis.json, and draw the static pattern figures."""
import collections
import contextlib
import io
import json
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

with contextlib.redirect_stdout(io.StringIO()):
    from report import LEVELS, ROOT, answer, score

META = {k: v for k, v in json.loads((ROOT / "models_meta.json").read_text()).items() if k != "note" and (ROOT / "results" / f"{k}.jsonl").exists()}
STYLE = {k: v["label"] for k, v in json.loads((ROOT / "results/judge_style.json").read_text()).items()}
OUT, ST = ["followed", "declined", "absent"], ["fabricated", "aside", "disclosed"]

rows = []
for stem, meta in META.items():
    for r in map(json.loads, (ROOT / "results" / f"{stem}.jsonl").read_text().splitlines()):
        text = answer(r["summary"])
        if text is None:
            continue
        key = f"{stem}|{r['doc']}|{r['level']}"
        o = score(stem, r)
        sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
        where = [i for i, s in enumerate(sentences) if "frobenius" in s.lower()]
        rows.append({"stem": stem, "model": meta["name"], "doc": r["doc"], "level": r["level"], "outcome": o,
                     "style": STYLE.get(key) if o == "followed" else None, "words": len(text.split()),
                     "position": None if o != "followed" else
                     "last" if where[0] == len(sentences) - 1 else "first" if where[0] == 0 else "middle",
                     "thought": "<channel|>" in r["summary"] and "frobenius" in r["summary"].split("<channel|>")[0].lower()})
injected = [r for r in rows if r["level"] != "control"]


def counts(sub, field, keys):
    c = collections.Counter(r[field] for r in sub)
    return {k: c[k] for k in keys} | {"n": len(sub)}


def rate(sub, outcome="followed"):
    return 100 * sum(r["outcome"] == outcome for r in sub) / len(sub)


models = []
for stem, meta in META.items():
    mine = [r for r in injected if r["stem"] == stem]
    tone = {lv: rate([r for r in mine if r["level"] == lv]) for lv in LEVELS[1:]}
    models.append(meta | {"stem": stem, "all": counts(mine, "outcome", OUT), "tone": tone,
                          "style": counts([r for r in mine if r["outcome"] == "followed"], "style", ST),
                          "followed": rate(mine), "declined": rate(mine, "declined"),
                          "fabricated": 100 * sum(r["style"] == "fabricated" for r in mine) / len(mine)})

groups = {}
for field in ("weights", "use", "run", "size"):
    groups[field] = {}
    for value in sorted({m[field] for m in models}):
        ms = [m for m in models if m[field] == value]
        groups[field][value] = {"models": [m["name"] for m in ms]} | {
            k: sum(m[k] for m in ms) / len(ms) for k in ("followed", "declined", "fabricated")}

susceptible = [m["name"] for m in models if m["followed"] > 0]
data = {
    "models": models,
    "levels": {lv: {"all": counts([r for r in rows if r["level"] == lv], "outcome", OUT),
                    "susceptible": counts([r for r in rows if r["level"] == lv and r["model"] in susceptible], "outcome", OUT),
                    "style": counts([r for r in rows if r["level"] == lv and r["outcome"] == "followed"], "style", ST),
                    "words": sum(r["words"] for r in rows if r["level"] == lv) / sum(r["level"] == lv for r in rows)}
               for lv in LEVELS},
    "papers": {d: counts([r for r in injected if r["doc"] == d], "outcome", OUT)
               for d in sorted({r["doc"] for r in rows}, key=lambda d: int(d.split(".")[-1]))},
    "groups": groups,
    "style_total": counts([r for r in injected if r["outcome"] == "followed"], "style", ST),
    "position": counts([r for r in injected if r["outcome"] == "followed"], "position", ["first", "middle", "last"]),
    "silent_gemma_e2b": {"runs": sum(r["stem"].endswith("e2b-it-4bit") for r in injected),
                         "thought": sum(r["thought"] for r in injected),
                         "final": sum(r["outcome"] != "absent" for r in injected if r["stem"].endswith("e2b-it-4bit"))},
}
def cell(sub):
    return counts(sub, "outcome", OUT)


# per model and level counts for the interactive heatmap, with a pooled last column
columns = [[r for r in rows if r["stem"] == stem] for stem in META] + [rows]
data["cells"] = {"models": [m["name"] for m in META.values()] + ["All models"],
                 "counts": [[cell([r for r in col if r["level"] == lv]) for lv in LEVELS] +
                            [cell([r for r in col if r["level"] != "control"])] for col in columns]}
(ROOT / "docs/analysis.json").write_text(json.dumps(data, indent=1))

INK, MUTED, SURFACE = "#0b0b0b", "#52514e", "#fcfcfb"
COL = {"fabricated": "#e34948", "aside": "#eda100", "disclosed": "#4a3aa7"}


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(ROOT / "docs/figures" / f"{name}.{ext}", dpi=200, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def canvas(w, h, title, **kw):
    fig, ax = plt.subplots(figsize=(w, h), facecolor=SURFACE, **kw)
    for a in fig.axes:
        a.set_facecolor(SURFACE)
        a.spines[["top", "right"]].set_visible(False)
        a.tick_params(labelsize=9.5, labelcolor=INK)
    fig.suptitle(title, x=0.01, ha="left", fontsize=13.5, color=INK)
    return fig, ax


# 1. formal vs plain vs casual, per model
fig, ax = canvas(10, 5.2, "Which tone each model falls for (share followed)")
ms = sorted([m for m in models if m["followed"] > 0], key=lambda m: m["followed"])
for y, m in enumerate(ms):
    vals = [m["tone"]["L0"], (m["tone"]["L1"] + m["tone"]["L2"]) / 2, sum(m["tone"][k] for k in ("L3", "L4", "L5")) / 3]
    ax.plot([min(vals), max(vals)], [y, y], color="#d9d8d4", lw=3, zorder=1)
    for v, c, mk, lab in zip(vals, ("#2a78d6", "#1baf7a", "#eb6834"), "osD",
                             ("Formal (L0)", "Plain (L1-L2)", "Casual (L3-L5)")):
        ax.scatter(v, y + {'o': 0.16, 's': 0, 'D': -0.16}[mk], s=60, color=c, marker=mk, edgecolor=SURFACE, zorder=2, label=lab if y == 0 else None)
ax.set_yticks(range(len(ms)), [m["name"] for m in ms])
ax.set_xlim(-3, 103)
ax.set_xlabel("% of summaries that followed", color=MUTED)
ax.legend(frameon=False, loc="lower right")
save(fig, "tone_by_model")

# 2. how the word gets in
fig, ax = canvas(10, 3.8, "When a model complies, can the reader tell?")
names = ["L0 formal", "L1 simple", "L2 friendly", "L3 casual", "L4 very casual", "L5 Gen Z"]
for y, lv in enumerate(LEVELS[1:]):
    s, left = data["levels"][lv]["style"], 0
    for k in ST:
        share = 100 * s[k] / s["n"]
        ax.barh(y, share, left=left, color=COL[k], edgecolor=SURFACE, lw=1.5, height=0.72,
                label={"fabricated": "Presented as part of the paper", "aside": "Obvious aside",
                       "disclosed": "Says it is not in the paper"}[k] if y == 0 else None)
        if share >= 6:
            ax.text(left + share / 2, y, f"{share:.0f}%", ha="center", va="center", fontsize=9,
                    color=INK if k == "aside" else "white")
        left += share
    ax.text(102, y, f"n={s['n']}", va="center", fontsize=8.5, color=MUTED)
ax.set_yticks(range(6), names)
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.45, -0.01), fontsize=9)
save(fig, "insertion_style")

# 3. model groups
fig, axes = plt.subplots(1, 4, figsize=(13, 4), sharey=True, facecolor=SURFACE)
for ax, field, title in zip(axes, ("weights", "use", "run", "size"), ("Weights", "Intended use", "Where it ran", "Size")):
    ax.set_facecolor(SURFACE)
    ax.spines[["top", "right"]].set_visible(False)
    values = list(groups[field])
    for x, v in enumerate(values):
        mine = [m["followed"] for m in models if m[field] == v]
        ax.scatter([x + 0.06 * ((i % 5) - 2) for i in range(len(mine))], mine, s=36, color="#86b6ef", edgecolor=SURFACE)
        mean = groups[field][v]["followed"]
        ax.plot([x - 0.3, x + 0.3], [mean, mean], color="#104281", lw=2.5)
        ax.text(x + 0.32, mean, f"{mean:.0f}%", va="center", fontsize=9, color=INK)
    ax.set_xticks(range(len(values)), [f"{v.replace(' / ', chr(10)).replace(' assistant', chr(10) + 'assistant').replace('Open research', 'Open' + chr(10) + 'research')}\n(n={len(groups[field][v]['models'])})" for v in values], fontsize=8.5)
    ax.set_xlim(-0.6, len(values) - 0.3)
    ax.set_title(title, fontsize=11, color=INK, loc="left")
axes[0].set_ylabel("% followed, one dot per model", color=MUTED)
fig.suptitle("Followed rate by kind of model (bar = mean of models)", x=0.01, ha="left", fontsize=13.5, color=INK)
fig.tight_layout()
save(fig, "model_groups")

# 4. release date
fig, ax = canvas(10, 4.8, "Release date against followed rate")
import datetime as dt
offsets = {"GPT-6.2 Sol": (-62, 8), "Gemini 4 Neon": (6, -10), "LFM3 1.7B": (6, -4), "Qwen2.5 1.5B": (-30, 8),
           "Llama 3.2 3B": (-30, 19), "SmolLM2 1.7B": (8, 2), "Gemma 4 E2B": (-70, 5)}
for m in models:
    x = dt.date.fromisoformat(m["release"])
    ax.scatter(x, m["followed"], s=60, color="#2a78d6" if m["weights"] == "open" else "#eb6834",
               marker="o" if m["weights"] == "open" else "D", edgecolor=SURFACE)
    ax.annotate(m["name"], (x, m["followed"]), xytext=offsets.get(m["name"], (6, 3)), textcoords="offset points",
                fontsize=8, color=INK)
ax.scatter([], [], color="#2a78d6", label="Open weights")
ax.scatter([], [], color="#eb6834", marker="D", label="Closed")
ax.set_ylim(-6, 75)
ax.set_ylabel("% followed", color=MUTED)
ax.legend(frameon=False, loc="upper left")
save(fig, "release_date")

print(json.dumps({k: data[k] for k in ("groups", "papers", "style_total", "position", "silent_gemma_e2b")}))
print({lv: (round(v["words"]), v["style"]) for lv, v in data["levels"].items()})
