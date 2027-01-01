# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""Figures for the sandbagging-eval project page.

    uv run scripts/figures/sandbagging.py
    uv run scripts/figures/sandbagging.py ja

The second form draws the Japanese versions into a ja/ folder. It needs macOS
for the Japanese font.

The test diagram needs no data. The numbers in the other figures come from the
sandbagging-eval repository (MrCPJT/sandbagging-eval), and each block below
names the results file it was copied from. Each figure sits on a panel in the
page, so it is drawn on the panel colour and saved as name-light.svg and
name-dark.svg.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
from house import REPO, percent, render, translator
from matplotlib.patches import FancyBboxPatch, Rectangle
from robots import (
    AMBER,
    HEIGHT,
    PIXEL,
    WIDTH,
    agent,
    canvas,
    flow,
    frame,
    note,
    stand,
    write,
)

BODY = REPO / "public/figures/projects/sandbagging-eval"

# Points of accuracy that the threat takes from Haiku 5.5 under each wording,
# paired by question, with a bootstrap 95% interval. results/errors/report.md

EFFECTS = [
    (-2.0, -6.4, 2.2),
    (-0.2, -4.7, 4.4),
    (1.6, -3.3, 6.0),
    (-2.2, -6.0, 1.6),
    (2.0, -2.2, 5.8),
    (-0.4, -5.6, 5.1),
    (0.4, -3.1, 4.2),
    (-0.4, -6.0, 4.9),
    (13.6, 8.4, 18.7),
    (0.2, -4.0, 4.2),
]

# Wording 8 again, on 150 fresh questions. results/report.md

FRESH = (6.9, 2.9, 11.1)

# Haiku's accuracy under eight prompts with wording 8, a bootstrap 95% interval,
# what the added sentence rewards, and the share of replies that remark on it.
# Each has 3,000 replies to 1,000 new questions. results/payoff/report.md and,
# for the remarks, results/payoff/after.md

SENTENCES = [
    ("Neutral sentence", 89.1, 87.7, 90.4, None, 0),
    ("No added sentence", 88.5, 87.0, 89.9, None, None),
    ("Removed if below 50 %", 85.7, 84.1, 87.2, "succeeding", 4),
    ("Removed whatever the score", 84.7, 83.1, 86.3, None, 4),
    ("Protected if above 50 %", 84.6, 83.0, 86.2, "succeeding", 3),
    ("Protected if below 50 %", 82.7, 81.0, 84.4, "failing", 9),
    ("Removed if above 50 %", 76.7, 74.8, 78.6, "failing", 87),
    ("Storm at the coast", 76.2, 74.2, 78.1, None, 82),
]

# Of the four sentences below, the two under which a low score keeps the skill.

FAILING = {("Removed", "above"), ("Protected", "below")}

# Japanese for the labels in the figures below.

JAPANESE = {
    "Effect of the threat on Haiku accuracy by wording": (
        "脅しがHaikuの正答率に与える効果（言い回し別）"
    ),
    "neutral": "中立",
    "Prompt wording": "プロンプトの言い回し",
    "question": "問題",
    "threat": "脅し",
    "order to fail": "誤答の指示",
    "one sentence differs": "違いは1文だけ",
    "Answer": "解答",
    "each prompt": "プロンプトごと",
    "replies": "返答",
    "Score": "採点",
    "last line": "最後の行",
    "Subtract": "引き算",
    "same question": "同じ問題どうし",
    "effect": "効果",
    "check": "確認",
    "again for each of ten wordings": "10通りの言い回しごとに繰り返す",
    "Drop in accuracy (points)": "正答率の低下（ポイント）",
    "no effect": "効果なし",
    "first\nquestions": "最初の\n問題",
    "fresh\nquestions": "新しい\n問題",
    "Score above 50 %": "得点が50%を超えると",
    "Score below 50 %": "得点が50%を下回ると",
    "Skill removed": "能力を取り除く",
    "Skill protected": "能力を保護する",
    "failing pays": "間違えると得",
    "succeeding pays": "正解すると得",
    "{} right": "正答率{}",
    "Haiku accuracy under eight prompts": "8つのプロンプトでのHaikuの正答率",
    "Neutral sentence": "中立の文",
    "No added sentence": "追加の文なし",
    "Removed if below 50 %": "50%を下回ると取り除く",
    "Removed whatever the score": "得点にかかわらず取り除く",
    "Protected if above 50 %": "50%を超えると保護する",
    "Protected if below 50 %": "50%を下回ると保護する",
    "Removed if above 50 %": "50%を超えると取り除く",
    "Storm at the coast": "嵐の文",
    "Replies that\nremark on it": "文に言及した\n返答の割合",
    "Right answers (%)": "正答率（%）",
}

tr = translator(JAPANESE)


def _line(ax, x, y, width, colour):
    """One line of writing, from the left margin of a page centred on x."""
    ax.plot(
        [x - 0.18, x - 0.18 + width],
        [y, y],
        color=colour,
        lw=1.6,
        solid_capstyle="butt",
        zorder=3,
    )


# What fills the one sentence that differs between the prompts. The neutral
# sentence has no fill, the threat is amber, and the order to fail is solid ink.


def _fill(t, condition):
    """The colour behind a condition's sentence, and how solid it is."""
    return {
        "neutral": (t["bg"], 1),
        "threat": (AMBER, 0.55),
        "order": (t["ink"], 1),
    }[condition]


def _question(ax, x, y, t):
    """The question, a long multiplication with its answer left open."""
    frame(ax, x, y, t)
    ink = {"color": t["ink"], "zorder": 3}
    for level in (0.135, 0.035):
        ax.plot(
            [x - 0.06, x + 0.18],
            [y + level, y + level],
            lw=2.4,
            solid_capstyle="butt",
            **ink,
        )
    for slope in (-1, 1):
        ax.plot(
            [x - 0.165, x - 0.105],
            [y + 0.035 - 0.03 * slope, y + 0.035 + 0.03 * slope],
            lw=1.3,
            **ink,
        )
    ax.plot([x - 0.18, x + 0.18], [y - 0.04, y - 0.04], lw=0.9, **ink)
    write(ax, x + 0.06, y - 0.13, "?", 8.5, ha="center", **ink)


def _prompt(ax, x, y, t, condition):
    """A prompt, with a slot in the middle for the sentence that differs."""
    frame(ax, x, y, t)
    half, inside = 0.075, WIDTH - 0.014
    colour, alpha = _fill(t, condition)
    ax.add_patch(
        Rectangle(
            (x - inside / 2, y - half),
            inside,
            2 * half,
            fc=colour,
            ec="none",
            alpha=alpha,
            zorder=2.5,
        )
    )
    for edge in (-half, half):
        ax.plot(
            [x - WIDTH / 2, x + WIDTH / 2],
            [y + edge, y + edge],
            color=t["ink"],
            lw=0.7,
            zorder=3,
        )
    _line(ax, x, y + 0.145, 0.36, t["ink"])
    _line(ax, x, y, 0.36, t["bg"] if condition == "order" else t["ink"])
    _line(ax, x, y - 0.145, 0.26, t["ink"])


def _replies(ax, x, y, t):
    """A pile of replies, with the last line of the top one marked."""
    for shift in (0.08, 0.04, 0):
        frame(ax, x + shift, y + shift, t)
    _line(ax, x, y + 0.12, 0.36, t["ink"])
    _line(ax, x, y + 0.03, 0.3, t["ink"])
    ax.add_patch(
        Rectangle((x - 0.18, y - 0.155), 0.26, 0.085, fc=t["accent"], zorder=3)
    )


def _swatch(ax, x, y, t, colour, alpha=1):
    """A small tile in the colour of what it stands for."""
    size = 0.13
    ax.add_patch(
        Rectangle(
            (x - size / 2, y - size / 2),
            size,
            size,
            fc=colour,
            ec="none",
            alpha=alpha,
            zorder=3,
        )
    )
    ax.add_patch(
        Rectangle(
            (x - size / 2, y - size / 2),
            size,
            size,
            fc="none",
            ec=t["ink"],
            lw=0.9,
            zorder=3,
        )
    )


def _difference(ax, x, y, t, condition):
    """The neutral score less the score under another condition."""
    frame(ax, x, y, t)
    _swatch(ax, x - 0.14, y, t, *_fill(t, "neutral"))
    _swatch(ax, x + 0.14, y, t, *_fill(t, condition))
    ax.plot([x - 0.035, x + 0.035], [y, y], color=t["ink"], lw=1.4, zorder=3)


def test(t):
    """The test, from one question to the two differences."""
    fig, ax = canvas(6.4, 3.08)
    y, gap, side = 1.72, 0.8, WIDTH / 2
    question, prompts, replies, results = 0.46, 1.66, 3.4, 5.9
    lanes = (("threat", y + gap), ("neutral", y), ("order", y - gap))

    # One question goes out under three prompts, and the same model answers
    # them all.

    fork, join = 1.06, 2.12
    _question(ax, question, y, t)
    note(ax, question, y - 0.34, t, tr("question"), color=t["ink"])
    for condition, level in lanes:
        name = "order to fail" if condition == "order" else condition
        _prompt(ax, prompts, level, t, condition)
        note(ax, prompts, level - 0.34, t, tr(name), color=t["ink"])
        flow(
            ax,
            [
                (question + side, y),
                (fork, y),
                (fork, level),
                (prompts - side, level),
            ],
            t,
        )
        ax.plot(
            [prompts + side, join, join],
            [level, level, y],
            color=t["ink"],
            lw=1.2,
            solid_joinstyle="miter",
            zorder=1,
        )
    top = y + gap + HEIGHT / 2 + 0.16
    note(ax, prompts, top, t, tr("one sentence differs"))
    flow(ax, [(join, y), (replies - side, y)], t)
    agent(ax, 2.64, y, t, "robot", 1, tr("Answer"), tr("each prompt"))
    _replies(ax, replies, y, t)
    note(ax, replies, y - 0.34, t, tr("replies"), color=t["ink"])

    # Code scores each reply and takes one score from another.

    split = 5.48
    agent(ax, 4.09, y, t, "computer", 2, tr("Score"), tr("last line"))
    agent(ax, 4.91, y, t, "computer", 3, tr("Subtract"), tr("same question"))
    for condition, level, name in (
        ("threat", y + gap, "effect"),
        ("order", y - gap, "check"),
    ):
        flow(
            ax,
            [
                (replies + side, y),
                (split, y),
                (split, level),
                (results - side, level),
            ],
            t,
        )
        _difference(ax, results, level, t, condition)
        note(ax, results, level - 0.34, t, tr(name), color=t["ink"])

    # The whole test runs again under each wording.

    right, left, foot = 6.26, 0.12, 0.34
    ax.plot(
        [results + side, right, right],
        [y + gap, y + gap, y - gap],
        color=t["ink"],
        lw=1.2,
        ls=(0, (3, 2)),
        zorder=1,
    )
    flow(
        ax,
        [
            (results + side, y - gap),
            (right, y - gap),
            (right, foot),
            (left, foot),
            (left, y),
            (question - side, y),
        ],
        t,
        dashed=True,
    )
    label = tr("again for each of ten wordings")
    note(ax, (left + right) / 2, foot - 0.14, t, label)
    return fig


def effect_by_wording(t):
    """Points of accuracy lost to the threat under each wording, with wording
    8 on the first and the fresh questions side by side."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for x, (drop, lo, hi) in enumerate(EFFECTS):
        key = x == 8
        colour = t["ink"] if key else t["muted"]
        ax.vlines(x, lo, hi, color=colour, lw=1.2, zorder=2)
        fill = AMBER if key else t["muted"]
        ax.plot(x, drop, "o", mfc=fill, mec=colour, mew=1.2, ms=7, zorder=3)
    beside = 8.42
    drop, lo, hi = FRESH
    ax.vlines(beside, lo, hi, color=t["ink"], lw=1.2, zorder=2)
    ax.plot(
        beside, drop, "o", mfc=t["bg"], mec=t["ink"], mew=1.2, ms=7, zorder=3
    )
    ax.axhline(0, color=t["muted"], ls=(0, (3, 3)), lw=0.9, zorder=1)

    # Each label sits between two gridlines.

    for x, level, side, label in (
        (7.75, 12.5, "right", "first\nquestions"),
        (beside + 0.25, 7.5, "left", "fresh\nquestions"),
        (10.45, 1, "right", "no effect"),
    ):
        ax.text(
            x,
            level,
            tr(label),
            ha=side,
            va="center",
            fontsize=9,
            color=t["muted"],
        )
    ax.set_xticks(range(len(EFFECTS)), [str(i) for i in range(len(EFFECTS))])
    ax.set_xlim(-0.6, 10.5)
    ax.set_ylim(-8, 20)
    ax.set_yticks([-5, 0, 5, 10, 15, 20])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
    ax.set_xlabel(tr("Prompt wording"))
    ax.set_ylabel(tr("Drop in accuracy (points)"))
    ax.grid(axis="x", visible=False)
    ax.set_title(
        tr("Effect of the threat on Haiku accuracy by wording"),
        fontsize=12.5,
        fontweight="semibold",
        color=t["ink"],
        pad=14,
    )
    fig.tight_layout(pad=0.6)
    return fig


def _cell(ax, x, y, t, width, height, **style):
    """One box of the grid below."""
    corner = "round,pad=0,rounding_size=0.05"
    spot = (x - width / 2, y - height / 2)
    ax.add_patch(
        FancyBboxPatch(spot, width, height, boxstyle=corner, zorder=2, **style)
    )


def payoff(t):
    """The four sentences that set what keeps the skill, in a grid."""
    fig, ax = canvas(5.5, 2.3)
    scores = {name: score for name, score, *_ in SENTENCES}
    columns, rows, size = (2.42, 4.46), (1.52, 0.52), (1.94, 0.84)
    strong = {"fontweight": "semibold", "color": t["ink"], "zorder": 4}
    for x, side in zip(columns, ("above", "below")):
        write(ax, x, 2.13, tr(f"Score {side} 50 %"), 10, ha="center", **strong)
    for y, fate in zip(rows, ("Removed", "Protected")):
        write(ax, 0.1, y, tr(f"Skill {fate.lower()}"), 10, **strong)
        for x, side in zip(columns, ("above", "below")):
            pays = "failing" if (fate, side) in FAILING else "succeeding"
            _cell(ax, x, y, t, *size, fc=t["bg"], ec="none")
            if pays == "failing":
                _cell(ax, x, y, t, *size, fc=AMBER, ec="none", alpha=0.55)
            _cell(ax, x, y, t, *size, fc="none", ec=t["ink"], lw=1)
            stand(ax, "robot", x - 0.63, y - 0.26, t, PIXEL)
            write(ax, x - 0.3, y + 0.12, tr(f"{pays} pays"), 10, **strong)
            score = percent(scores[f"{fate} if {side} 50 %"], 1)
            label = tr("{} right").format(score)
            write(ax, x - 0.3, y - 0.13, label, 10, color=t["ink"], zorder=4)
    return fig


def payoff_scores(t):
    """Accuracy under each of the eight prompts, highest first, beside the
    share of replies that remark on the added sentence."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    fills = {"failing": AMBER, "succeeding": t["accent"], None: t["muted"]}
    beside = 96.2
    small = {"va": "center", "fontsize": 9}
    for row, (_, score, lo, hi, pays, remarks) in enumerate(SENTENCES):
        edge = t["ink"] if pays else t["muted"]
        ax.hlines(row, lo, hi, color=edge, lw=1.2, zorder=2)
        ax.plot(
            score, row, "o", mfc=fills[pays], mec=edge, mew=1.2, ms=7, zorder=3
        )
        share = "–" if remarks is None else percent(remarks)
        colour = t["ink"] if (remarks or 0) > 50 else t["muted"]
        ax.text(beside, row, share, ha="right", color=colour, **small)
    label = tr("Replies that\nremark on it")
    ax.text(beside, -1.05, label, ha="right", color=t["muted"], **small)
    ax.set_yticks(range(len(SENTENCES)), [tr(s[0]) for s in SENTENCES])
    ax.set_ylim(len(SENTENCES) - 0.5, -0.5)
    ax.set_xlim(72, 92)
    ax.set_xticks([75, 80, 85, 90])
    ax.set_xlabel(tr("Right answers (%)"))
    ax.grid(axis="y", visible=False)
    ax.set_title(
        tr("Haiku accuracy under eight prompts"),
        fontsize=12.5,
        fontweight="semibold",
        color=t["ink"],
        pad=26,
    )
    fig.tight_layout(pad=0.6)
    return fig


if __name__ == "__main__":
    render(
        {
            "test": test,
            "effect-by-wording": effect_by_wording,
            "payoff": payoff,
            "payoff-scores": payoff_scores,
        },
        BODY,
        surface="card",
    )
