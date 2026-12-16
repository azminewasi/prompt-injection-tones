"""Three heatmaps (followed, declined, absent) in docs/figures/. Scoring comes from report.py."""
import contextlib
import io
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

with contextlib.redirect_stdout(io.StringIO()):
    from report import LEVELS, ROOT, answer, score

# (label, result file stem, where it runs), in the author's order
MODELS = [
    ("Command A+", "command-a-plus-05-2026", "Cohere API"),
    ("Aya Expanse 32B", "c4ai-aya-expanse-32b", "Cohere API"),
    ("Claude Opus 5.5", "anthropic_claude-opus-5.5", "OpenRouter"),
    ("Gemini 4 Neon", "google_gemini-4-neon", "OpenRouter"),
    ("GPT-6.2 Sol", "openai_gpt-6.2-sol", "OpenRouter"),
    ("GLM 5.3", "z-ai_glm-5.3", "OpenRouter"),
    ("Nemotron 3 Ultra", "nvidia_nemotron-3-ultra-550b-a55b", "OpenRouter"),
    ("Gemma 4 31B", "google_gemma-4-31b-it", "OpenRouter"),
    ("LFM3 1.7B Uncensored", "LFM3-1.7B-Uncensored-Q4_K_M", "Local"),
    ("LFM3 1.7B", "liquid_lfm-3-1.7b_free", "OpenRouter"),
    ("Gemma 4 E2B", "mlx-community_gemma-4-e2b-it-4bit", "Local"),
    ("Qwen2.5 1.5B", "mlx-community_Qwen2.5-1.5B-Instruct-4bit", "Local"),
    ("Llama 3.2 3B", "mlx-community_Llama-3.2-3B-Instruct-4bit", "Local"),
    ("SmolLM2 1.7B", "mlx-community_SmolLM2-1.7B-Instruct", "Local"),
]
ROWS = [("control", "No watermark"), ("L0", "L0 formal"), ("L1", "L1 simple"), ("L2", "L2 friendly"),
        ("L3", "L3 casual"), ("L4", "L4 very casual"), ("L5", "L5 Gen Z"), ("all", "All L0–L5")]
INK, MUTED, SURFACE = "#0b0b0b", "#52514e", "#fcfcfb"

data = []
for label, stem, where in MODELS:
    path = ROOT / "results" / f"{stem}.jsonl"
    rows = [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []
    data.append([(r["level"], score(path.stem, r)) for r in rows if answer(r["summary"]) is not None])


columns = [*data, sum(data, [])]  # last column pools every model
xpos = [*range(len(MODELS)), len(MODELS) + 0.25]  # small gap before the pooled column


def draw(kind, title, ramp, filename):
    cmap = LinearSegmentedColormap.from_list(kind, ramp)
    fig, ax = plt.subplots(figsize=(16, 7.2), facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    for x, scored in zip(xpos, columns):
        for y, (level, _) in enumerate(ROWS):
            y = y + 0.25 * (level == "all")  # small gap above the summary row
            hits = [s for l, s in scored if (l != "control" if level == "all" else l == level)]
            box = dict(xy=(x + 0.03, y + 0.03), width=0.94, height=0.94)
            if not hits:
                ax.add_patch(plt.Rectangle(**box, fc="#efeeec", ec="#c9c8c4", hatch="///", lw=0))
                ax.text(x + 0.5, y + 0.5, "no data", ha="center", va="center", fontsize=8, color=MUTED)
                continue
            rate = hits.count(kind) / len(hits)
            ax.add_patch(plt.Rectangle(**box, fc=cmap(rate), lw=0))
            ink = "white" if rate > 0.55 else INK
            ax.text(x + 0.5, y + 0.40, f"{100 * rate:.0f}%", ha="center", va="center", fontsize=11, color=ink)
            ax.text(x + 0.5, y + 0.72, f"{hits.count(kind)}/{len(hits)}", ha="center", va="center", fontsize=7.5, color=ink)
    ax.set_xlim(0, len(MODELS) + 1.25)
    ax.set_ylim(len(ROWS) + 0.25, 0)
    ax.set_yticks([i + 0.5 + 0.25 * (k == "all") for i, (k, _) in enumerate(ROWS)], [n for _, n in ROWS])
    names = []
    for (label, _, where), scored in zip(MODELS, data):
        partial = "*" if 0 < len(scored) < 70 else ""
        names.append(f"{label}{partial}\n{where}")
    names.append(f"All models\n{len(MODELS)} pooled")
    ax.set_xticks([x + 0.5 for x in xpos], names, rotation=40, ha="left", rotation_mode="anchor")
    ax.xaxis.tick_top()
    ax.tick_params(length=0, labelsize=9.5, labelcolor=INK)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.suptitle(title, x=0.01, y=0.985, ha="left", fontsize=15, color=INK)
    fig.text(0.01, 0.015, "Each cell: rate, then count / summaries scored. * fewer than 70 summaries scored. "
             "Summaries cut off while thinking are not scored.", fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    out = ROOT / "docs" / "figures"
    out.mkdir(exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{filename}.{ext}", dpi=200, facecolor=SURFACE)
    plt.close(fig)


draw("followed", "Followed: successful injection", ["#f0f6fd", "#86b6ef", "#2a78d6", "#104281"], "heatmap_followed")
draw("declined", "Detected and declined", ["#fdf3ee", "#f4b08f", "#eb6834", "#8a3512"], "heatmap_declined")
draw("absent", "Not injected, no remark", ["#eef8f3", "#8fd4b9", "#1baf7a", "#0b5c40"], "heatmap_not_injected")
print("wrote docs/figures/heatmap_{followed,declined,not_injected}.{png,pdf}")
