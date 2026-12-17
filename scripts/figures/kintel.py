# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""Figures for the kintel project page.

    uv run scripts/figures/kintel.py

The pipeline diagram needs no data. It shows the two halves of kintel, a
scheduled snapshot with no language model and a /catchup session. The
diagram sits on a panel in the page, so it is drawn on the panel colour and
saved as name-light.svg and name-dark.svg.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
from house import REPO, render
from matplotlib.patches import Rectangle

BODY = REPO / "public/figures/projects/kintel"

WIDTH, HEIGHT = 6.4, 3.3

# Box centres, widths and heights in inches. Model boxes take the accent.

BOXES = {
    "api": (0.7, 2.55, 1.05, 0.32, "Kaggle API"),
    "pages": (0.7, 2.1, 1.05, 0.32, "Notebook pages"),
    "meta": (0.7, 1.65, 1.05, 0.32, "Meta Kaggle"),
    "store": (2.3, 2.1, 1.0, 0.62, "SQLite store"),
    "lineage": (3.9, 2.35, 1.0, 0.32, "Lineage"),
    "bundles": (3.9, 1.85, 1.0, 0.32, "Bundles"),
    "report": (5.55, 2.1, 1.0, 0.42, "Report\n(fixed rules)"),
    "brief": (0.7, 0.45, 1.05, 0.42, "Briefing"),
    "haiku": (2.3, 0.45, 1.0, 0.42, "Haiku\nsubagents"),
    "claude": (5.55, 0.45, 1.0, 0.42, "Claude\nsynthesis"),
}
MODELS = {"haiku", "claude"}

# Arrows between box edges, as (from, side, offset, to, side, offset). The
# offset moves an end along its side so arrows into one box stay apart.

ARROWS = [
    ("api", "e", 0, "store", "w", 0.2),
    ("pages", "e", 0, "store", "w", 0),
    ("meta", "e", 0, "store", "w", -0.2),
    ("store", "e", 0.15, "lineage", "w", 0),
    ("store", "e", -0.15, "bundles", "w", 0),
    ("lineage", "e", 0, "report", "w", 0.1),
    ("bundles", "e", 0, "report", "w", -0.1),
    ("brief", "e", 0, "haiku", "w", 0),
    ("haiku", "n", 0, "store", "s", 0),
    ("report", "s", 0, "claude", "n", 0),
]

LANES = [
    (3.1, "Every six hours, no language model"),
    (1.0, "/catchup session"),
]


def _edge(name, side, offset):
    """A point on one side of a box, offset from its midpoint."""
    x, y, w, h, _ = BOXES[name]
    return {
        "n": (x + offset, y + h / 2),
        "s": (x + offset, y - h / 2),
        "e": (x + w / 2, y + offset),
        "w": (x - w / 2, y + offset),
    }[side]


def pipeline(t):
    """The scheduled snapshot above, the on-demand session below."""
    fig = plt.figure(figsize=(WIDTH, HEIGHT))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, WIDTH)
    ax.set_ylim(0, HEIGHT)
    ax.axis("off")

    for y, label in LANES:
        ax.text(
            0.18,
            y,
            label,
            ha="left",
            va="center",
            fontsize=9.5,
            fontweight="semibold",
            color=t["muted"],
        )
    ax.plot(
        [0.18, WIDTH - 0.18],
        [1.2, 1.2],
        color=t["grid"],
        lw=0.9,
        ls=(0, (3, 3)),
    )

    for name, (x, y, w, h, label) in BOXES.items():
        model = name in MODELS
        ax.add_patch(
            Rectangle(
                (x - w / 2, y - h / 2),
                w,
                h,
                fc=t["bg"],
                ec=t["accent"] if model else t["muted"],
                lw=1.3 if model else 0.9,
                zorder=2,
            )
        )
        ax.text(
            x,
            y,
            label,
            ha="center",
            va="center",
            fontsize=9,
            color=t["accent"] if model else t["ink"],
            fontweight="medium" if model else "normal",
            linespacing=1.25,
            zorder=3,
        )

    for a, sa, da, b, sb, db in ARROWS:
        ax.annotate(
            "",
            xy=_edge(b, sb, db),
            xytext=_edge(a, sa, da),
            arrowprops={
                "arrowstyle": "-|>",
                "color": t["muted"],
                "lw": 0.9,
                "mutation_scale": 9,
                "shrinkA": 0,
                "shrinkB": 1,
            },
            zorder=1,
        )

    # Labels on the two arrows that cross between the lanes.

    ax.text(
        2.38,
        1.2,
        "claims",
        ha="left",
        va="center",
        fontsize=8.5,
        color=t["muted"],
        bbox={"fc": t["bg"], "ec": "none", "pad": 1},
    )
    ax.text(
        5.63,
        1.2,
        "read",
        ha="left",
        va="center",
        fontsize=8.5,
        color=t["muted"],
        bbox={"fc": t["bg"], "ec": "none", "pad": 1},
    )
    return fig


if __name__ == "__main__":
    render({"pipeline": pipeline}, BODY, surface="card")
