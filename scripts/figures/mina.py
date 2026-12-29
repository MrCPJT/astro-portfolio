# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""Figures for the Mina project page.

    uv run scripts/figures/mina.py
    uv run scripts/figures/mina.py ja

The second form draws the Japanese versions into a ja/ folder. It needs macOS
for the Japanese font.

The numbers come from the Mina repository (claude-lit-review). Each block
below names the results file it was copied from. Each chart sits on a panel
in the page, so it is drawn on the panel colour and saved as name-light.svg
and name-dark.svg.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
import numpy as np
from house import REPO, percent, render, translator
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyBboxPatch

BODY = REPO / "public/figures/projects/literature-review-pipeline"

# Macro F1 by pathogen: Haiku with its 95% interval, then Kimi-K2.5.
# eval/screen-agentslr/RESULTS.md

PATHOGENS = [
    ("Marburg", 0.76, 0.71, 0.81, 0.69),
    ("Ebola", 0.75, 0.73, 0.77, 0.79),
    ("Lassa", 0.81, 0.78, 0.85, 0.80),
    ("SARS", 0.76, 0.74, 0.78, 0.79),
    ("Zika", 0.72, 0.70, 0.74, 0.79),
    ("MERS", 0.81, 0.79, 0.82, 0.81),
    ("Nipah", 0.80, 0.76, 0.84, 0.72),
]

# Expert includes excluded in each pass, of 417, by abstracts a call.
# 15 holds the stored and the fresh passes. eval/screen-agentslr/RESULTS.md

BATCH_PASSES = [
    (5, [95, 97, 93]),
    (15, [100, 93, 93, 97, 99, 97]),
    (30, [108, 108, 116]),
    (60, [93, 101, 106]),
]
BATCH_FAILED = 30

# Share of the expert includes the stock search missed that each design
# recovers, median of three passes. eval/find-agentslr/RESULTS.md

QUERY_ARMS = [
    ("Rewrite each query\nthree ways", 40.6, True),
    ("PubMed with\nMeSH terms", 33.2, False),
    ("Same queries,\nten times deeper", 26.8, False),
    ("Plain PubMed", 6.5, False),
]
QUERY_BAR = 100 / 3

# Key papers left after each stage, four finished reviews.
# eval/end/RESULTS.md

FLOW = [
    ("Key\npapers", 67),
    ("Found by\nsearch", 49),
    ("Passed\nscreening", 46),
    ("Read", 19),
    ("Cited", 10),
]

# What each stage is scored against.

MEASURES = [
    ("Search", "key papers from\nheld-out surveys"),
    ("Screen", "16,242 abstracts\nlabelled by experts"),
    ("Read", "AgentSLR extraction\nlabels"),
    ("Write", "quote checks and\na verifier agent"),
]

TITLES = {
    "key-flow": "Key papers remaining after each stage",
    "query-arms": "Missed expert includes recovered by search design",
    "pathogens": "Screening macro F1 by pathogen",
    "batches": "Expert includes excluded by batch size",
}

# Japanese for every label above and in the figures below.

JAPANESE = {
    "Key papers remaining after each stage": "各段階の後に残った重要論文",
    "Missed expert includes recovered by search design": (
        "見逃された採用論文の回収率（検索設計別）"
    ),
    "Screening macro F1 by pathogen": "病原体別のスクリーニングのマクロF1",
    "Expert includes excluded by batch size": (
        "専門家が採用した論文の除外数（バッチサイズ別）"
    ),
    "Key\npapers": "重要論文",
    "Found by\nsearch": "検索で\n発見",
    "Passed\nscreening": "スクリーニング\n通過",
    "Read": "読解",
    "Cited": "引用",
    "Key papers left": "残った重要論文（本）",
    "Rewrite each query\nthree ways": "各クエリを\n3通りに書き換え",
    "PubMed with\nMeSH terms": "MeSH用語を\n使ったPubMed",
    "Same queries,\nten times deeper": "同じクエリで\n10倍深く検索",
    "Plain PubMed": "通常のPubMed",
    "Missed includes recovered": "回収した割合",
    "Marburg": "マールブルグ",
    "Ebola": "エボラ",
    "Lassa": "ラッサ",
    "Zika": "ジカ",
    "Nipah": "ニパ",
    "best published": "公表済みの最良モデル",
    "Macro F1": "マクロF1",
    "Abstracts a call": "1回の呼び出しで処理する抄録（件）",
    "Expert includes excluded": "除外された採用論文（本）",
    "Search": "検索",
    "Screen": "スクリーニング",
    "Write": "執筆",
    "key papers from\nheld-out surveys": "評価用に伏せた\nサーベイの重要論文",
    "16,242 abstracts\nlabelled by experts": "専門家がラベル付け\nした抄録16,242件",
    "AgentSLR extraction\nlabels": "AgentSLRの\n抽出ラベル",
    "quote checks and\na verifier agent": "抜粋の照合と\n検証エージェント",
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


def key_flow(t):
    """Key papers still in the pipeline after each stage."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    labels = [tr(s[0]) for s in FLOW]
    left = np.array([s[1] for s in FLOW])
    lost = np.concatenate([[0], left[:-1] - left[1:]])
    x = np.arange(len(FLOW))
    last = len(FLOW) - 1
    for i in range(len(FLOW)):
        ax.bar(
            x[i],
            left[i],
            width=0.58,
            color=t["accent"] if i == last else t["faint"],
        )

        # What the stage lost, as a dashed outline on top.

        if lost[i]:
            ax.bar(
                x[i],
                lost[i],
                bottom=left[i],
                width=0.58,
                color="none",
                edgecolor=t["faint"],
                lw=1,
                ls=(0, (2, 2)),
            )
            small = lost[i] < 6
            ax.text(
                x[i],
                left[i] + (lost[i] + 1 if small else lost[i] / 2),
                f"−{lost[i]}",
                ha="center",
                va="bottom" if small else "center",
                fontsize=9,
                color=t["muted"],
            )
        ax.text(
            x[i],
            left[i] - 1.5,
            str(left[i]),
            ha="center",
            va="top",
            fontsize=10,
            fontweight="medium",
            color=t["bg"] if i == last else t["ink"],
        )
    ax.set_ylim(0, 72)
    ax.set_yticks([0, 20, 40, 60])
    ax.set_xticks(x, labels)
    ax.set_xlim(-0.55, len(FLOW) - 0.45)
    ax.set_ylabel(tr("Key papers left"))
    return _finish(fig, ax, t, "key-flow")


def query_arms(t):
    """Share of the missed expert includes each search design recovers."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    labels = [tr(a[0]) for a in QUERY_ARMS]
    values = np.array([a[1] for a in QUERY_ARMS])
    win = [a[2] for a in QUERY_ARMS]
    x = np.arange(len(QUERY_ARMS))
    for xi, v, w in zip(x, values, win):
        ax.bar(xi, v, width=0.55, color=t["accent"] if w else t["faint"])
        ax.text(
            xi,
            v + 1.2,
            percent(v, 1),
            ha="center",
            va="bottom",
            fontsize=9.5,
            color=t["ink"] if w else t["muted"],
            fontweight="semibold" if w else "normal",
            bbox={"fc": t["bg"], "ec": "none", "pad": 1},
            zorder=4,
        )
    ax.axhline(QUERY_BAR, color=t["ink"], ls=(0, (3, 3)), lw=0.9, zorder=1)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 50)
    ax.set_xlim(-0.6, len(QUERY_ARMS) - 0.4)
    ax.set_yticks([0, 10, 20, 30, 40, 50])
    ax.yaxis.set_major_formatter(lambda v, _: percent(v))
    ax.set_ylabel(tr("Missed includes recovered"))
    return _finish(fig, ax, t, "query-arms")


def pathogens(t):
    """Mina's screener against the paper's best model, by pathogen."""
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    rows = sorted(PATHOGENS, key=lambda p: p[4] - p[1])
    names = [tr(p[0]) for p in rows]
    f1 = np.array([p[1] for p in rows])
    lo = np.array([p[2] for p in rows])
    hi = np.array([p[3] for p in rows])
    best = np.array([p[4] for p in rows])
    x = np.arange(len(rows))
    key = t["accent"]
    # A tie sets the two markers side by side so that both show.

    tie = np.where(f1 == best, 0.1, 0.0)
    for xi, a, b in zip(x, f1, best):
        if a == b:
            continue
        ax.plot(
            [xi, xi],
            [a, b],
            color=t["faint"],
            lw=2.2,
            zorder=1,
            solid_capstyle="round",
        )
    ax.vlines(x - tie, lo, hi, color=key, lw=1, alpha=0.55, zorder=2)
    ax.plot(x - tie, f1, "o", color=key, ms=7, zorder=4)
    ax.plot(
        x + tie, best, "o", mfc=t["bg"], mec=t["muted"], mew=1.4, ms=7, zorder=3
    )

    # A key across the top, clear of the columns.

    handles = [
        Line2D([], [], ls="", marker="o", color=key, ms=7, label="Mina"),
        Line2D(
            [],
            [],
            ls="",
            marker="o",
            mfc=t["bg"],
            mec=t["muted"],
            mew=1.4,
            ms=7,
            label=tr("best published"),
        ),
    ]
    ax.legend(
        handles=handles,
        loc="upper center",
        ncol=2,
        frameon=False,
        fontsize=9,
        handletextpad=0.3,
        columnspacing=1.6,
        labelcolor=[key, t["muted"]],
    )
    ax.set_xticks(x, names)
    ax.set_ylim(0.66, 0.905)
    ax.set_xlim(-0.5, len(rows) - 0.5)
    ax.set_yticks([0.68, 0.72, 0.76, 0.80, 0.84, 0.88])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.2f}")
    ax.set_ylabel(tr("Macro F1"))
    return _finish(fig, ax, t, "pathogens")


def _spread(values, step=0.09):
    """Offsets that set tied values side by side, centred on zero."""
    offsets = np.zeros(len(values))
    for v in set(values):
        tied = [i for i, w in enumerate(values) if w == v]
        for k, i in enumerate(tied):
            offsets[i] = (k - (len(tied) - 1) / 2) * step
    return offsets


def batches(t):
    """Expert includes excluded in each pass, by abstracts a call."""
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    for x, (size, passes) in enumerate(BATCH_PASSES):
        c = t["accent"] if size == BATCH_FAILED else t["muted"]
        ax.plot(x + _spread(passes), passes, "o", color=c, ms=6, zorder=3)
        mean = float(np.mean(passes))
        ax.plot([x - 0.2, x + 0.2], [mean, mean], color=c, lw=1.6, zorder=2)
    ax.axhline(
        float(np.mean(BATCH_PASSES[1][1])),
        color=t["muted"],
        ls=(0, (3, 3)),
        lw=0.9,
        zorder=1,
    )
    ax.set_xticks(range(len(BATCH_PASSES)), [str(b[0]) for b in BATCH_PASSES])
    ax.set_xlim(-0.6, len(BATCH_PASSES) - 0.4)
    ax.set_ylim(88, 120)
    ax.set_xlabel(tr("Abstracts a call"))
    ax.set_ylabel(tr("Expert includes excluded"))
    return _finish(fig, ax, t, "batches")


def _agent(ax, x, y, t):
    """A small agent's head: a rounded screen, two eyes and an antenna."""
    line = t["accent"]
    w, h = 0.34, 0.26
    ax.plot([x, x], [y + h / 2, y + h / 2 + 0.08], color=line, lw=1.3, zorder=3)
    ax.add_patch(Circle((x, y + h / 2 + 0.1), 0.028, color=line, zorder=3))
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=0.07",
            fc=t["bg"],
            ec=line,
            lw=1.4,
            zorder=3,
        )
    )
    for dx in (-0.065, 0.065):
        ax.add_patch(
            FancyBboxPatch(
                (x + dx - 0.022, y - 0.035),
                0.044,
                0.07,
                boxstyle="round,pad=0,rounding_size=0.02",
                fc=line,
                ec="none",
                zorder=4,
            )
        )


def measures(t):
    """The four stages on a line, each with what it is scored against."""
    width = 6.4
    fig = plt.figure(figsize=(width, 2.0))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, width)
    ax.set_ylim(0, 2.0)
    ax.axis("off")
    margin = 0.8
    xs = np.linspace(margin, width - margin, len(MEASURES))
    y = 1.1
    ax.plot([xs[0], xs[-1]], [y, y], color=t["faint"], lw=1.2, zorder=1)
    for x, (stage, how) in zip(xs, MEASURES):
        _agent(ax, x, y, t)
        ax.text(
            x,
            y + 0.36,
            tr(stage),
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="semibold",
            color=t["ink"],
        )
        ax.text(
            x,
            y - 0.27,
            tr(how),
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
            "key-flow": key_flow,
            "query-arms": query_arms,
            "pathogens": pathogens,
            "batches": batches,
            "measures": measures,
        },
        BODY,
        surface="card",
    )
