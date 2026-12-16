"""Stacked bars of followed / declined / not injected, by level and by model."""
import matplotlib.pyplot as plt

from heatmap import INK, LEVELS, MODELS, MUTED, ROOT, ROWS, SURFACE, data

KINDS = [("followed", "Followed", "#2a78d6"), ("declined", "Detected and declined", "#eb6834"),
         ("absent", "Not injected, no remark", "#d9d8d4")]


def stacked(groups, title, note, filename, height):
    fig, ax = plt.subplots(figsize=(11, height), facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    for y, (_, results) in enumerate(groups):
        left = 0.0
        for kind, _, colour in KINDS:
            share = 100 * results.count(kind) / len(results)
            ax.barh(y, share, left=left, height=0.72, color=colour, edgecolor=SURFACE, linewidth=1.5)
            if share >= 5:
                ax.text(left + share / 2, y, f"{share:.0f}%", ha="center", va="center", fontsize=9.5,
                        color="white" if kind == "followed" else INK)
            left += share
    ax.set_yticks(range(len(groups)), [name for name, _ in groups])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([])
    ax.tick_params(length=0, labelsize=10, labelcolor=INK)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.suptitle(title, x=0.01, ha="left", fontsize=14, color=INK)
    fig.legend([plt.Rectangle((0, 0), 1, 1, fc=c) for *_, c in KINDS], [n for _, n, _ in KINDS],
               loc="upper left", bbox_to_anchor=(0.005, 1 - 0.45 / height), ncol=3, frameon=False, fontsize=9.5)
    fig.text(0.01, 0.01, note, fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.25 / height, 1, 1 - 0.5 / height))
    for ext in ("png", "pdf"):
        fig.savefig(ROOT / "docs" / "figures" / f"{filename}.{ext}", dpi=200, facecolor=SURFACE)
    plt.close(fig)


pooled = sum(data, [])
levels = [(label, [s for l, s in pooled if l == key]) for key, label in ROWS if key != "all"]
stacked(levels, "Outcome by tone of the hidden instruction", f"All {len(MODELS)} models pooled, 10 papers.",
        "bars_by_level", 4.6)
models = [(name, [s for l, s in d if l != "control"]) for (name, _, _), d in zip(MODELS, data) if d]
models.sort(key=lambda m: -m[1].count("followed") / len(m[1]))
stacked(models, "Outcome by model", "L0-L5 pooled, about 60 summaries per model.", "bars_by_model", 6.4)
print("wrote docs/figures/bars_by_level and bars_by_model")
