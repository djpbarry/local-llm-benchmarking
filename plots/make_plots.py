"""Draw the plots in README.md. Edit the numbers below when results change.

They come from the output of `evaluate` and `speed`, as recorded in CLAUDE.md.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent

# Cell counting after one retry, as (plausible, wrong with no error, no result)
CELL_COUNTING = [
    # version and effort, median wait in seconds, vague prompts, precise prompt
    ("11GB, low effort", 48, (2, 8, 0), (5, 0, 0)),
    ("11GB, medium effort", 55, (4, 5, 1), (5, 0, 0)),
    ("11GB, highest effort", 474, (7, 0, 3), (5, 0, 0)),
    ("Full precision, low effort", 60, (6, 2, 2), (4, 0, 1)),
    ("Full precision, highest effort", 538, (10, 0, 0), (4, 0, 1)),
]
OUTCOMES = ("Plausible count", "Wrong, with no error", "Crashed or gave no count")

# Tokens per second for {requests at once: (each, total)}. Add a line for each server tested
SPEED = {
    "11GB, llama.cpp": {
        1: (53.0, 53.0), 2: (44.5, 89.0), 4: (33.2, 132.8), 8: (21.1, 169.0), 16: (15.7, 251.6),
    },
    "Full precision, vLLM": {
        1: (28.7, 28.7), 2: (28.8, 57.5), 4: (28.1, 112.2), 8: (26.8, 214.3), 16: (24.9, 397.9),
        32: (21.4, 682.2), 64: (16.8, 850.7),
    },
}

INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
OUTCOME_COLOURS = ("#257de0", "#dc3c3d", "#c4c4c4")
OUTCOME_INKS = ("white", "white", INK)
SERIES_COLOURS = ("#257de0", "#f47230", "#00b894")

plt.rcParams.update({
    "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": GRID,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 10.5, "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "xtick.major.size": 0, "ytick.major.size": 0, "savefig.dpi": 200,
})


def plot_quality():
    """Outcomes of the cell counting scripts, beside how long each reply took."""
    fig, axes = plt.subplots(
        1, 3, figsize=(10, 3.9), sharey=True, width_ratios=(10, 5, 6), layout="constrained"
    )
    rows = range(len(CELL_COUNTING))
    titles = ("Vague prompts, without the image layout", "Precise prompt")
    for panel, (ax, title) in enumerate(zip(axes, titles)):
        left = [0] * len(rows)
        for i, outcome in enumerate(OUTCOMES):
            widths = [row[2 + panel][i] for row in CELL_COUNTING]
            bars = ax.barh(
                rows, widths, 0.5, left, color=OUTCOME_COLOURS[i], edgecolor="white",
                linewidth=1.5, label=outcome,
            )
            ax.bar_label(
                bars, [w or "" for w in widths], label_type="center", color=OUTCOME_INKS[i]
            )
            left = [a + b for a, b in zip(left, widths)]
        ax.set_title(title)
        ax.set_xlabel(f"Scripts, out of {max(left)}")
        ax.set_xlim(0, max(left))
        ax.set_xticks([])
        ax.spines[["left", "bottom"]].set_visible(False)

    waits = [row[1] / 60 for row in CELL_COUNTING]
    bars = axes[2].barh(rows, waits, 0.5, color=MUTED)
    axes[2].bar_label(bars, [f"{w:.0f}" if w >= 2 else f"{w:.1f}" for w in waits], padding=4)
    axes[2].set_title("Typical wait for a reply")
    axes[2].set_xlabel("Minutes")
    axes[2].set_xlim(0, max(waits) * 1.15)
    axes[2].set_xticks([])
    axes[2].spines["bottom"].set_visible(False)

    axes[0].set_yticks(rows, [row[0] for row in CELL_COUNTING], color=INK)
    axes[0].invert_yaxis()
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower left", ncols=3, frameon=False)
    fig.suptitle(
        "Quick settings often go wrong silently, unless the prompt is precise",
        x=0.01, ha="left", fontsize=13, fontweight="bold",
    )
    fig.savefig(HERE / "quality.png")


def plot_speed():
    """How one GPU slows down, and gets more done, with more requests at once."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), layout="constrained")
    titles = ("Speed of each request", "Work done in total")
    for panel, (ax, title) in enumerate(zip(axes, titles)):
        for colour, (name, levels) in zip(SERIES_COLOURS, SPEED.items()):
            values = [level[panel] for level in levels.values()]
            ax.plot(
                list(levels), values, color=colour, linewidth=2, marker="o", markersize=8,
                markeredgecolor="white", markeredgewidth=1.5, label=name, clip_on=False,
            )
            # Both panels start from the same numbers, so only label those on the first
            for x in (min(levels), max(levels)) if panel == 0 else (max(levels),):
                # Label the lowest point underneath, so that it misses the line above
                others = [other[x][panel] for other in SPEED.values() if x in other]
                lowest = len(others) > 1 and levels[x][panel] == min(others)
                ax.annotate(
                    f"{levels[x][panel]:.0f}", (x, levels[x][panel]), (0, -18 if lowest else 9),
                    textcoords="offset points", ha="center",
                )
        ticks = sorted({n for levels in SPEED.values() for n in levels})
        ax.set_xscale("log", base=2)
        ax.set_xticks(ticks, ticks)
        ax.set_ylim(0, 1.18 * max(level[panel] for levels in SPEED.values() for level in levels.values()))
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.spines["left"].set_visible(False)
        ax.set_title(title)
        ax.set_xlabel("Requests at once")
        ax.set_ylabel("Tokens per second")
    if len(SPEED) > 1:
        fig.legend(
            *axes[0].get_legend_handles_labels(), loc="outside lower left", ncols=3, frameon=False
        )
    fig.suptitle(
        "Sharing one A100: full precision on vLLM copes best with many requests",
        x=0.01, ha="left", fontsize=13, fontweight="bold",
    )
    fig.savefig(HERE / "speed.png")


if __name__ == "__main__":
    plot_quality()
    plot_speed()
