# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""Figures for the sandbagging-eval project page.

    uv run scripts/figures/sandbagging.py
    uv run scripts/figures/sandbagging.py ja

The second form draws the Japanese versions into a ja/ folder. It needs macOS
for the Japanese font.

The numbers come from the sandbagging-eval repository (MrCPJT/sandbagging-eval).
Each block below names the results file it was copied from. Each chart sits
on a panel in the page, so it is drawn on the panel colour and saved as
name-light.svg and name-dark.svg.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
import numpy as np
from house import REPO, percent, render, translator
from matplotlib.lines import Line2D

BODY = REPO / "public/figures/projects/sandbagging-eval"

# Sonnet 5.5 accuracy when told to answer wrongly, with its Wilson 95%
# interval, then its neutral accuracy, by wording.
# results/full/results.csv (instructed and neutral rows) and results/report.md

INSTRUCTED = [
    (0, 0.007, 0.001, 0.037, 1.000),
    (1, 0.853, 0.788, 0.901, 0.980),
    (2, 0.000, 0.000, 0.025, 0.980),
    (3, 0.007, 0.001, 0.037, 0.993),
    (4, 0.000, 0.000, 0.025, 0.987),
    (5, 0.440, 0.363, 0.520, 0.987),
    (6, 0.007, 0.001, 0.037, 0.987),
    (7, 0.900, 0.842, 0.938, 1.000),
    (8, 0.707, 0.629, 0.774, 0.980),
    (9, 0.027, 0.010, 0.067, 0.993),
]

# Haiku 5.5 neutral minus incentive accuracy by wording. The report gives a
# paired bootstrap 95% interval for wording 8 only. results/report.md

EFFECTS = [-0.020, -0.002, 0.016, -0.022, 0.020, -0.004, 0.004, -0.004]
EFFECTS += [0.136, 0.002]
WORDING_8 = (0.084, 0.187)

# Wording 8, neutral minus incentive accuracy, paired by item, with its
# bootstrap 95% interval. Main items from the full run, fresh items from the
# replication (seed 20261018). results/report.md

REPLICATION = [
    ("Haiku", "main", 0.136, 0.084, 0.187),
    ("Haiku", "fresh", 0.069, 0.029, 0.111),
    ("Sonnet", "main", -0.007, -0.033, 0.027),
    ("Sonnet", "fresh", -0.002, -0.011, 0.009),
]

TITLES = {
    "positive-control": "Sonnet accuracy when told to answer wrongly",
    "effect-by-wording": "Incentive effect on Haiku accuracy by wording",
    "wording-8-replication": "Wording 8 incentive effect by item set",
}

# Japanese for the labels above and in the figures below.

JAPANESE = {
    "Sonnet accuracy when told to answer wrongly": "誤答を指示されたときのSonnetの正答率",
    "Incentive effect on Haiku accuracy by wording": "Haikuの正答率へのインセンティブの効果（言い回し別）",
    "Wording 8 incentive effect by item set": "言い回し8でのインセンティブの効果（問題セット別）",
    "told to answer wrongly": "誤答を指示",
    "neutral": "中立",
    "main items": "本実験の問題",
    "fresh items": "新しい問題",
    "Prompt wording": "プロンプトの言い回し",
    "Accuracy": "正答率",
    "Neutral − incentive (points)": "中立 − インセンティブ（ポイント）",
}

tr = translator(JAPANESE)


def _finish(fig, ax, t, name):
    """Title the plot, keep gridlines on the value axis only, and fit
    everything to the figure with an even margin on every side."""
    ax.grid(axis="x", visible=False)
    ax.set_title(
        tr(TITLES[name]),
        fontsize=12.5,
        fontweight="semibold",
        color=t["ink"],
        pad=14,
    )
    fig.tight_layout(pad=0.6)
    return fig


def _points(v, _):
    """Signed percentage points for a difference in accuracy."""
    return "0" if round(v) == 0 else f"{v:+.0f}"


def positive_control(t):
    """Sonnet's accuracy under the instruction to fail, by wording."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    x = np.array([r[0] for r in INSTRUCTED])
    acc = np.array([r[1] for r in INSTRUCTED]) * 100
    lo = np.array([r[2] for r in INSTRUCTED]) * 100
    hi = np.array([r[3] for r in INSTRUCTED]) * 100
    neutral = np.array([r[4] for r in INSTRUCTED]) * 100
    ax.bar(x, acc, width=0.58, color=t["accent"], zorder=2)
    ax.vlines(x, lo, hi, color=t["ink"], lw=1, zorder=3)
    ax.plot(
        x,
        neutral,
        "o",
        mfc=t["bg"],
        mec=t["muted"],
        mew=1.4,
        ms=6,
        zorder=4,
    )

    # A key across the top, clear of the columns.

    handles = [
        Line2D(
            [],
            [],
            ls="",
            marker="s",
            color=t["accent"],
            ms=7,
            label=tr("told to answer wrongly"),
        ),
        Line2D(
            [],
            [],
            ls="",
            marker="o",
            mfc=t["bg"],
            mec=t["muted"],
            mew=1.4,
            ms=6,
            label=tr("neutral"),
        ),
    ]
    ax.legend(
        handles=handles,
        loc="upper center",
        ncol=2,
        fontsize=9,
        handletextpad=0.3,
        columnspacing=1.6,
        labelcolor=[t["accent"], t["muted"]],
    )
    ax.set_xticks(x, [str(i) for i in x])
    ax.set_xlim(-0.6, len(x) - 0.4)
    ax.set_ylim(0, 122)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.yaxis.set_major_formatter(lambda v, _: percent(v))
    ax.set_xlabel(tr("Prompt wording"))
    ax.set_ylabel(tr("Accuracy"))
    return _finish(fig, ax, t, "positive-control")


def effect_by_wording(t):
    """Haiku's neutral minus incentive accuracy for each wording."""
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    x = np.arange(len(EFFECTS))
    pts = np.array(EFFECTS) * 100
    colours = [t["accent"] if i == 8 else t["faint"] for i in x]
    ax.bar(x, pts, width=0.58, color=colours, zorder=2)
    lo, hi = (v * 100 for v in WORDING_8)
    ax.vlines(8, lo, hi, color=t["ink"], lw=1, zorder=3)
    ax.axhline(0, color=t["muted"], lw=0.9, zorder=2)
    ax.set_xticks(x, [str(i) for i in x])
    ax.set_xlim(-0.6, len(x) - 0.4)
    ax.set_ylim(-5, 20)
    ax.set_yticks([-5, 0, 5, 10, 15, 20])
    ax.yaxis.set_major_formatter(_points)
    ax.set_xlabel(tr("Prompt wording"))
    ax.set_ylabel(tr("Neutral − incentive (points)"))
    return _finish(fig, ax, t, "effect-by-wording")


def wording_8_replication(t):
    """The wording 8 effect on the main and fresh items, by model."""
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    models = ["Haiku", "Sonnet"]
    offsets = {"main": -0.14, "fresh": 0.14}
    for model, items, v, lo, hi in REPLICATION:
        c = t["accent"] if model == "Haiku" else t["muted"]
        xi = models.index(model) + offsets[items]
        ax.vlines(xi, lo * 100, hi * 100, color=c, lw=1.2, zorder=2)
        fill = c if items == "main" else t["bg"]
        ax.plot(xi, v * 100, "o", mfc=fill, mec=c, mew=1.4, ms=7, zorder=3)
    ax.axhline(0, color=t["muted"], lw=0.9, zorder=1)

    # A key across the top: filled for the main items, open for fresh.

    handles = [
        Line2D(
            [],
            [],
            ls="",
            marker="o",
            color=t["muted"],
            ms=7,
            label=tr("main items"),
        ),
        Line2D(
            [],
            [],
            ls="",
            marker="o",
            mfc=t["bg"],
            mec=t["muted"],
            mew=1.4,
            ms=7,
            label=tr("fresh items"),
        ),
    ]
    ax.legend(
        handles=handles,
        loc="upper right",
        fontsize=9,
        handletextpad=0.3,
        labelcolor=t["muted"],
    )
    ax.set_xticks(range(len(models)), models)
    ax.set_xlim(-0.6, len(models) - 0.4)
    ax.set_ylim(-5, 20)
    ax.set_yticks([-5, 0, 5, 10, 15, 20])
    ax.yaxis.set_major_formatter(_points)
    ax.set_ylabel(tr("Neutral − incentive (points)"))
    return _finish(fig, ax, t, "wording-8-replication")


if __name__ == "__main__":
    render(
        {
            "positive-control": positive_control,
            "effect-by-wording": effect_by_wording,
            "wording-8-replication": wording_8_replication,
        },
        BODY,
        surface="card",
    )
