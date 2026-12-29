# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""Figures for the SMS spam detection project page.

    uv run scripts/figures/sms.py
    uv run scripts/figures/sms.py ja

The second form draws the Japanese versions into a ja/ folder. It needs macOS
for the Japanese font.

The numbers come from the SMS-Spam-Detection repository. Message lengths
are counted from data/spam.csv (5,572 messages, 747 spam) and stored in
scripts/figures/data/sms/message-lengths.csv. Model scores are copied from
the stored outputs of notebook.ipynb. Each chart sits on a panel in the
page, so it is drawn on the panel colour and saved as name-light.svg and
name-dark.svg.
"""

import csv
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
import numpy as np
from house import REPO, percent, render, translator
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch

BODY = REPO / "public/figures/projects/sms-spam-detection"
DATA = Path(__file__).parent / "data/sms"

# Messages of each length in characters, by class. Counted with len() on
# column v2 of data/spam.csv. 17 not-spam messages run past 400 characters
# and fall off the right of the plot, but they count towards the density.


def _lengths():
    rows = {"spam": ([], []), "not spam": ([], [])}
    with open(DATA / "message-lengths.csv") as f:
        for r in csv.DictReader(f):
            rows[r["label"]][0].append(int(r["chars"]))
            rows[r["label"]][1].append(int(r["count"]))
    return {k: (np.array(x), np.array(w)) for k, (x, w) in rows.items()}


LENGTHS = _lengths()
LENGTH_MAX = 400

# Spam-class F1 on the validation split (20 %, 1,115 messages), one model
# each with default settings. notebook.ipynb, cell 41 output.

MODELS = [
    ("SGD", 0.89),
    ("SVM", 0.88),
    ("Random\nforest", 0.87),
    ("KNN", 0.85),
    ("Naive\nBayes", 0.82),
    ("Logistic\nregression", 0.81),
]

# The route from training script to endpoint. model.py, Dockerfile,
# lambda_function.py and the README's deployment section.

STAGES = [
    ("Training script", "clean text,\ntrain SGD"),
    ("Docker image", "model and\nhandler"),
    ("Amazon ECR", "image\nregistry"),
    ("AWS Lambda", "runs the\ncontainer"),
    ("API Gateway", "HTTPS\nendpoint"),
]

TITLES = {
    "message-length": "Message length by class",
    "model-comparison": "Spam-class F1 by model",
}

# Japanese for the labels above and in the figures below.

JAPANESE = {
    "Message length by class": "クラス別のメッセージの長さ",
    "Spam-class F1 by model": "モデル別のスパムのF1",
    "mean {:.0f}": "平均{:.0f}",
    "spam": "スパム",
    "not spam": "非スパム",
    "Characters": "文字数",
    "Share per 10 characters": "10文字の幅ごとの割合",
    "Random\nforest": "ランダム\nフォレスト",
    "Naive\nBayes": "ナイーブ\nベイズ",
    "Logistic\nregression": "ロジス\nティック回帰",
    "Spam-class F1": "スパムのF1",
    "Training script": "訓練スクリプト",
    "clean text,\ntrain SGD": "文面を整え、\nSGDを訓練",
    "Docker image": "Dockerイメージ",
    "model and\nhandler": "モデルと\nハンドラー",
    "image\nregistry": "イメージの\n保管場所",
    "runs the\ncontainer": "コンテナを\n実行",
    "HTTPS\nendpoint": "HTTPSの\nエンドポイント",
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


def _density(x, w, grid):
    """Weighted Gaussian kernel density with Scott's bandwidth."""
    n = w.sum()
    mean = np.average(x, weights=w)
    sd = np.sqrt(np.average((x - mean) ** 2, weights=w))
    bw = sd * n ** (-1 / 5)
    z = (grid[:, None] - x[None, :]) / bw
    k = np.exp(-0.5 * z**2) / (bw * np.sqrt(2 * np.pi))
    return (k * w).sum(axis=1) / n, mean


def message_length(t):
    """Density of message length for spam and not spam, each scaled to
    its own class so the shapes compare directly."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    grid = np.linspace(0, LENGTH_MAX, 801)
    styles = {
        "not spam": {
            "color": t["muted"],
            "fill": t["faint"],
            "alpha": 0.35,
            "side": 1,
        },
        "spam": {
            "color": t["accent"],
            "fill": t["accent"],
            "alpha": 0.18,
            "side": -1,
        },
    }
    peak = 0
    for label in ("not spam", "spam"):
        x, w = LENGTHS[label]
        s = styles[label]

        # Share of messages per 10 characters, in per cent.

        d, mean = _density(x, w, grid)
        y = d * 10 * 100
        peak = max(peak, y.max())
        ax.fill_between(grid, y, color=s["fill"], alpha=s["alpha"], lw=0)
        ax.plot(grid, y, color=s["color"], lw=1.6)
        top = np.interp(mean, grid, y)
        ax.plot(
            [mean, mean],
            [0, top],
            color=s["color"],
            lw=0.9,
            ls=(0, (3, 3)),
        )

        # The spam label sits left of its line, clear of the steep peak.

        ax.text(
            mean + 5 * s["side"],
            top + 0.4,
            tr("mean {:.0f}").format(mean),
            ha="left" if s["side"] > 0 else "right",
            va="bottom",
            fontsize=9,
            color=s["color"],
        )
    handles = [
        Line2D([], [], color=t["accent"], lw=1.6, label=tr("spam")),
        Line2D([], [], color=t["muted"], lw=1.6, label=tr("not spam")),
    ]
    ax.legend(
        handles=handles,
        loc="upper right",
        fontsize=9,
        handlelength=1.6,
        labelcolor=[t["accent"], t["muted"]],
    )
    ax.set_xlim(0, LENGTH_MAX)
    ax.set_ylim(0, np.ceil(peak / 2) * 2 + 1)
    ax.yaxis.set_major_formatter(lambda v, _: percent(v))
    ax.set_xlabel(tr("Characters"))
    ax.set_ylabel(tr("Share per 10 characters"))
    return _finish(fig, ax, t, "message-length")


def model_comparison(t):
    """Spam-class F1 on the validation split for six default models."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    x = np.arange(len(MODELS))
    for xi, (name, f1) in zip(x, MODELS):
        win = xi == 0
        ax.bar(xi, f1, width=0.55, color=t["accent"] if win else t["faint"])
        ax.text(
            xi,
            f1 + 0.02,
            f"{f1:.2f}",
            ha="center",
            va="bottom",
            fontsize=9.5,
            color=t["ink"] if win else t["muted"],
            fontweight="semibold" if win else "normal",
        )
    ax.set_xticks(x, [tr(m[0]) for m in MODELS])
    ax.set_xlim(-0.6, len(MODELS) - 0.4)
    ax.set_ylim(0, 1.05)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.2f}")
    ax.set_ylabel(tr("Spam-class F1"))
    return _finish(fig, ax, t, "model-comparison")


def deployment_pipeline(t):
    """The five stages from training script to endpoint on one line."""
    width = 6.4
    fig = plt.figure(figsize=(width, 2.0))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, width)
    ax.set_ylim(0, 2.0)
    ax.axis("off")
    margin = 0.75
    xs = np.linspace(margin, width - margin, len(STAGES))
    y = 1.1
    size = 0.26
    gap = size / 2 + 0.08
    for a, b in itertools.pairwise(xs):
        ax.annotate(
            "",
            xy=(b - gap, y),
            xytext=(a + gap, y),
            arrowprops={
                "arrowstyle": "-|>,head_length=0.35,head_width=0.18",
                "color": t["muted"],
                "lw": 1.1,
                "shrinkA": 0,
                "shrinkB": 0,
            },
        )
    for x, (stage, role) in zip(xs, STAGES):
        ax.add_patch(
            FancyBboxPatch(
                (x - size / 2, y - size / 2),
                size,
                size,
                boxstyle="round,pad=0,rounding_size=0.06",
                fc=t["bg"],
                ec=t["accent"],
                lw=1.4,
                zorder=3,
            )
        )
        ax.text(
            x,
            y + 0.3,
            tr(stage),
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="semibold",
            color=t["ink"],
        )
        ax.text(
            x,
            y - 0.3,
            tr(role),
            ha="center",
            va="top",
            fontsize=9,
            color=t["muted"],
            linespacing=1.3,
        )
    return fig


if __name__ == "__main__":
    render(
        {
            "message-length": message_length,
            "model-comparison": model_comparison,
            "deployment-pipeline": deployment_pipeline,
        },
        BODY,
        surface="card",
    )
