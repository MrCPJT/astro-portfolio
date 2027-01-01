# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""The two diagrams on the Mina project page.

    uv run scripts/figures/mina.py
    uv run scripts/figures/mina.py ja

The second form draws the Japanese versions into a ja/ folder. It needs macOS
for the Japanese font.

The round figure shows the steps of the plugin (github.com/MrCPJT/mina), and the
claim figure follows one number through its checks. Each sits on a panel in the
page, so it is drawn on the panel colour and saved as name-light.svg and
name-dark.svg.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
from house import REPO, render, translator
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from robots import (
    HEIGHT,
    PIXEL,
    WIDTH,
    agent,
    bars,
    canvas,
    cluster,
    flow,
    frame,
    note,
    stand,
    step,
    strip,
    text_lines,
    tick,
    write,
)

BODY = REPO / "public/figures/projects/literature-review-pipeline"

# One number followed from a paper into Mina's test review of cat collars. Each
# line is a list of pieces, and True marks those set in the accent colour.
# The paper is Geiger et al. (2022), doi:10.3389/fevo.2022.850442 (CC BY).

SENTENCE = "In Swiss households, the cover reduced birds brought home by"

TRAIL = [
    (
        "Paper",
        [
            [("“…reduces the number of birds brought home", False)],
            [("on average by ", False), ("−37%", True), ("…”", False)],
        ],
    ),
    (
        "Claim",
        [
            [("The collar-cover reduced birds brought home", False)],
            [("by an average of ", False), ("37%", True), ("…", False)],
        ],
    ),
    (
        "Draft",
        [
            [(SENTENCE, False)],
            [
                ("37%", True),
                (" on average… ", False),
                ("[[c-c8613cf0be]]", True),
            ],
        ],
    ),
    (
        "Review",
        [
            [(SENTENCE, False)],
            [
                ("37%", True),
                (" on average… ", False),
                ("(Geiger et al. 2022)", True),
            ],
        ],
    ),
]

# The checks that follow each line of the trail, and what makes them.

TRAIL_CHECKS = [
    [("computer", "The quote is in the paper, and the number is in the quote")],
    [
        ("computer", "The number in the sentence is in the claim’s quote"),
        ("head", "The quote supports the sentence"),
    ],
    [("computer", "The claim exists, so its paper is cited by name")],
    [("head", "The whole paper agrees with the review")],
]

# Japanese for the labels in both figures.

JAPANESE = {
    "brief": "指示書",
    "candidates": "候補",
    "papers kept": "残した論文",
    "claims": "主張",
    "draft": "草稿",
    "review": "レビュー",
    "Search": "検索",
    "Screen": "スクリーニング",
    "Follow citations": "引用をたどる",
    "Read": "読解",
    "Triage": "トリアージ",
    "Write": "執筆",
    "Verify": "検証",
    "Challenge": "反証",
    "Reread": "再読",
    "queries": "クエリ",
    "abstracts": "抄録",
    "full text": "全文",
    "what to keep": "残す論文",
    "claims only": "主張のみ",
    "sentences": "各文",
    "gaps": "空白",
    "whole papers": "論文全体",
    "open gaps start": "残った空白から",
    "the next round": "次のラウンドが始まる",
    "Paper": "論文",
    "Claim": "主張",
    "Draft": "草稿",
    "Review": "レビュー",
    "“…reduces the number of birds brought home": ("「…家に持ち帰る鳥の数を"),
    "on average by ": "平均で",
    "−37%": "37%",
    "…”": "減らす…」",
    "The collar-cover reduced birds brought home": (
        "首輪カバーは、家に持ち帰る鳥の数を"
    ),
    "by an average of ": "平均で",
    "…": "減らした…",
    SENTENCE: "スイスの家庭では、カバーによって、持ち帰る鳥が平均で",
    " on average… ": "減った… ",
    "The quote is in the paper, and the number is in the quote": (
        "抜粋が論文にあり、数値が抜粋にある"
    ),
    "The number in the sentence is in the claim’s quote": (
        "文の数値が主張の抜粋にある"
    ),
    "The quote supports the sentence": "抜粋が文を裏づけている",
    "The claim exists, so its paper is cited by name": (
        "主張が実在するので、著者名と年で引用する"
    ),
    "The whole paper agrees with the review": (
        "論文全体がレビューの内容と合っている"
    ),
}

tr = translator(JAPANESE)


def round_trip(t):
    """One round of a review, from the brief to the checked text."""
    fig, ax = canvas(6.4, 3.92)
    top, foot = 2.32, 0.54
    side, half = WIDTH / 2, HEIGHT / 2
    brief, found, kept, claims = 0.55, 2.36, 4.06, 5.72
    draft, review = 3.66, 0.62

    # Finding and reading, left to right.

    frame(ax, brief, top, t)
    text_lines(ax, brief, top, t)
    spots = [(-0.1, 0.085), (0.05, -0.015), (-0.065, -0.115)]
    lost = [(0.1, 0.1), (-0.155, -0.02), (0.115, -0.115)]
    cluster(ax, found, top, t, spots, lost)
    cluster(ax, kept, top, t, spots, tint=True)
    frame(ax, claims, top, t)
    bars(ax, claims, top, t)
    tick(ax, claims + side, top + half, t)
    for x, name in (
        (brief, "brief"),
        (found, "candidates"),
        (kept, "papers kept"),
        (claims, "claims"),
    ):
        note(ax, x, top - 0.34, t, tr(name), color=t["ink"])
    for start, end, *rest in (
        (brief, found, "glass", 1, "Search", "queries"),
        (found, kept, "robot", 2, "Screen", "abstracts"),
        (kept, claims, "papers", 4, "Read", "full text"),
    ):
        flow(ax, [(start + side, top), (end - side, top)], t)
        sprite, number, name, below = rest
        middle = (start + end) / 2
        agent(ax, middle, top, t, sprite, number, tr(name), tr(below))

    # Plain code follows citations from the kept papers to new candidates.

    loop = top + 0.93
    flow(
        ax,
        [(kept, top + half), (kept, loop), (found, loop), (found, top + half)],
        t,
    )
    middle = (found + kept) / 2
    stand(ax, "computer", middle, loop + 0.03, t, PIXEL)
    step(ax, middle, loop + 0.54, t, 3, tr("Follow citations"))

    # Writing and checking, right to left.

    turn = claims + side + 0.2
    flow(
        ax,
        [
            (claims + side, top),
            (turn, top),
            (turn, foot),
            (draft + side, foot),
        ],
        t,
    )
    flow(ax, [(draft - side, foot), (review + side, foot)], t)
    for x, sprite, number, name, below, navy in (
        (5.42, "robot", 5, "Triage", "what to keep", False),
        (4.5, "robot", 6, "Write", "claims only", True),
        (3.04, "robot", 7, "Verify", "sentences", False),
        (2.22, "glass", 8, "Challenge", "gaps", False),
        (1.38, "papers", 9, "Reread", "whole papers", False),
    ):
        pose = {"navy": navy, "flip": sprite != "glass"}
        agent(ax, x, foot, t, sprite, number, tr(name), tr(below), **pose)
    for x, name in ((draft, "draft"), (review, "review")):
        frame(ax, x, foot, t)
        strip(ax, x, foot, t)
        text_lines(ax, x, foot + 0.02, t)
        note(ax, x, foot - 0.34, t, tr(name), color=t["ink"])
    tick(ax, review + side, foot + half, t)

    # What is still open starts the next round.

    edge = 0.12
    level = foot - half + 0.055
    flow(
        ax,
        [
            (review - side, level),
            (edge, level),
            (edge, top),
            (brief - side, top),
        ],
        t,
        dashed=True,
    )
    note(ax, edge + 0.09, 1.68, t, tr("open gaps start"), "left")
    note(ax, edge + 0.09, 1.52, t, tr("the next round"), "left")
    return fig


def _width(piece, size, weight):
    """The width of a piece of text in inches."""
    family = plt.rcParams["font.family"]
    font = FontProperties(family=family, size=size, weight=weight)

    # A trailing space has no outline, so it is measured against a full stop.

    outline = TextPath((0, 0), piece + ".", prop=font).get_extents().x1
    return (outline - TextPath((0, 0), ".", prop=font).get_extents().x1) / 72


def trail(t):
    """One number on its way from a paper to the finished review."""
    fig, ax = canvas(5.5, 4.4)
    left, size, leading, unit = 1.05, 10, 0.2, 0.0125
    y = 4.22
    for (label, lines), checks in zip(TRAIL, TRAIL_CHECKS):
        write(ax, 0.12, y, tr(label), size, fontweight="semibold")
        for line in lines:
            x = left
            for piece, marked in line:
                weight = "semibold" if marked else "normal"
                colour = t["accent"] if marked else t["ink"]
                style = {"fontweight": weight, "color": colour}
                write(ax, x, y, tr(piece), size, **style)
                x += _width(tr(piece), size, weight)
            y -= leading

        # The arrow runs past the checks to the next line of the trail.

        depth = 0.3 * len(checks) + 0.24
        if label != TRAIL[-1][0]:
            flow(ax, [(0.32, y + 0.04), (0.32, y - depth + 0.14)], t)
        for k, (who, what) in enumerate(checks):
            level = y - 0.2 - 0.3 * k
            stand(ax, who, left + 0.13, level - 9 * unit, t, unit)
            note(ax, left + 0.36, level, t, tr(what), "left")
        y -= depth + 0.08
    return fig


if __name__ == "__main__":
    render({"round": round_trip, "claim": trail}, BODY, surface="card")
