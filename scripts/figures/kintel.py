# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""Figures for the kintel project page.

    uv run scripts/figures/kintel.py
    uv run scripts/figures/kintel.py ja

The second form draws the Japanese versions into a ja/ folder. It needs macOS
for the Japanese font.

The pipeline diagram needs no data. It shows the two halves of kintel, a
scheduled snapshot with no language model and a /catchup session, with the
manual Meta Kaggle load above them. The
diagram sits on a panel in the page, so it is drawn on the panel colour and
saved as name-light.svg and name-dark.svg.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
from house import REPO, render, translator
from matplotlib.patches import Rectangle

BODY = REPO / "public/figures/projects/kintel"

WIDTH, HEIGHT = 6.4, 4.05

# Box centres, widths and heights in inches. Model boxes take the accent.

BOXES = {
    "api": (0.7, 2.55, 1.05, 0.32, "Kaggle API"),
    "pages": (0.7, 2.1, 1.05, 0.32, "Notebook pages"),
    "meta": (2.3, 3.3, 1.0, 0.32, "Meta Kaggle"),
    "store": (2.3, 2.1, 1.0, 0.62, "SQLite store"),
    "bundles": (3.95, 2.1, 1.0, 0.32, "Bundles"),
    "report": (5.55, 2.1, 1.0, 0.42, "Report\n(fixed rules)"),
    "haiku": (2.08, 0.45, 1.0, 0.42, "Haiku\nsubagents"),
    "lineage": (3.3, 0.45, 0.8, 0.32, "Lineage"),
    "digest": (4.4, 0.45, 0.8, 0.32, "Digest"),
    "claude": (5.55, 0.45, 1.0, 0.42, "Claude\nbriefing"),
}
MODELS = {"haiku", "claude"}

# Arrows between box edges, as (from, side, offset, to, side, offset). The
# offset moves an end along its side so arrows into one box stay apart.

ARROWS = [
    ("api", "e", 0, "store", "w", 0.2),
    ("pages", "e", 0, "store", "w", 0),
    ("meta", "s", 0, "store", "n", 0),
    ("store", "e", 0, "bundles", "w", 0),
    ("bundles", "e", 0, "report", "w", 0),
    ("store", "s", -0.35, "haiku", "n", -0.13),
    ("haiku", "n", 0.13, "store", "s", -0.09),
    ("store", "s", 0.35, "lineage", "n", 0),
    ("lineage", "e", 0, "digest", "w", 0),
    ("digest", "e", 0, "claude", "w", 0),
    ("report", "s", 0, "claude", "n", 0),
]

LANES = [
    (3.75, 0.18, "left", "By hand, once a competition has finished"),
    (2.8, WIDTH - 0.18, "right", "Every six hours, no language model"),
    (0.92, 0.18, "left", "/catchup session"),
]

# Dashed rules between the lanes.

DIVIDERS = (1.2, 3.02)

# Japanese for the labels above and in the figures below.

JAPANESE = {
    "Notebook pages": "ノートブック",
    "SQLite store": "SQLiteの\nストア",
    "Bundles": "バンドル",
    "Report\n(fixed rules)": "レポート\n（固定ルール）",
    "Haiku\nsubagents": "Haikuの\nエージェント",
    "Lineage": "系譜",
    "Digest": "ダイジェスト",
    "Claude\nbriefing": "Claudeの\nブリーフィング",
    "By hand, once a competition has finished": "コンペティションの終了後に手動で",
    "Every six hours, no language model": "6時間ごと、言語モデルなし",
    "/catchup session": "/catchupセッション",
    "posts": "投稿",
    "claims": "主張",
}

tr = translator(JAPANESE)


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
    """The manual load, the scheduled snapshot and the on-demand session."""
    fig = plt.figure(figsize=(WIDTH, HEIGHT))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, WIDTH)
    ax.set_ylim(0, HEIGHT)
    ax.axis("off")

    for y, x, ha, label in LANES:
        ax.text(
            x,
            y,
            tr(label),
            ha=ha,
            va="center",
            fontsize=9.5,
            fontweight="semibold",
            color=t["muted"],
        )
    for y in DIVIDERS:
        ax.plot(
            [0.18, WIDTH - 0.18],
            [y, y],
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
            tr(label),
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

    # Labels on the arrows between the store and the subagents.

    for x, y, label, ha in (
        (1.9, 0.92, "posts", "right"),
        (2.26, 0.92, "claims", "left"),
    ):
        ax.text(
            x,
            y,
            tr(label),
            ha=ha,
            va="center",
            fontsize=8.5,
            color=t["muted"],
            bbox={"fc": t["bg"], "ec": "none", "pad": 1},
        )
    return fig


if __name__ == "__main__":
    render({"pipeline": pipeline}, BODY, surface="card")
