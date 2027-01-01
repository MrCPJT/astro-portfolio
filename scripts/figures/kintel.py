# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""The figure on the Kintel project page.

    uv run scripts/figures/kintel.py
    uv run scripts/figures/kintel.py ja

The second form draws the Japanese version into a ja/ folder. It needs macOS for
the Japanese font.

The session figure shows the four steps of the plugin (github.com/MrCPJT/kintel)
and needs no data. It sits on a panel in the page, so it is drawn on the panel
colour and saved as session-light.svg and session-dark.svg.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from house import REPO, render, translator
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle
from robots import (
    HEIGHT,
    WIDTH,
    agent,
    bars,
    canvas,
    flow,
    frame,
    note,
    strip,
    text_lines,
    tick,
)

BODY = REPO / "public/figures/projects/kintel"

# Japanese for the labels in the figure.

JAPANESE = {
    "claims": "主張",
    "store": "ストア",
    "report": "レポート",
    "summary": "要約",
    "Collect": "収集",
    "Extract": "抽出",
    "Report": "作成",
    "Summarise": "要約",
    "official API": "公式API",
    "new posts": "新しい投稿",
    "fixed rules": "固定のルール",
    "Act list first": "Actリスト",
    "notebooks, scores, and new posts": "ノートブック、スコア、新しい投稿",
    "the next session starts where this one ended": (
        "次のセッションは今回の続きから始まる"
    ),
}

tr = translator(JAPANESE)


def _forum(ax, x, y, t):
    """Kaggle, as two posts and a bar for each of three teams."""
    frame(ax, x, y, t, dashed=True)
    line = {"ec": t["ink"], "lw": 0.9, "zorder": 3}
    corners = "round,pad=0,rounding_size=0.03"
    for dx, dy in ((-0.17, 0.08), (-0.03, 0.03)):
        post = FancyBboxPatch(
            (x + dx, y + dy), 0.2, 0.09, boxstyle=corners, fc=t["bg"], **line
        )
        ax.add_patch(post)
    for dx, height in ((-0.14, 0.07), (-0.04, 0.12), (0.06, 0.09)):
        ax.add_patch(
            Rectangle((x + dx, y - 0.16), 0.08, height, fc=t["ink"], zorder=3)
        )


def _store(ax, x, y, t):
    """A database, drawn as a drum."""
    half, lid = HEIGHT / 2 - 0.06, 0.12
    ax.add_patch(
        Rectangle(
            (x - WIDTH / 2, y - half), WIDTH, 2 * half, fc=t["bg"], zorder=2
        )
    )
    style = {"ec": t["ink"], "lw": 1}
    for level in (-half, -half / 3, half / 3):
        ax.add_patch(
            Ellipse((x, y + level), WIDTH, lid, fc=t["bg"], zorder=2, **style)
        )
        ax.add_patch(
            Rectangle(
                (x - WIDTH / 2, y + level), WIDTH, lid / 2, fc=t["bg"], zorder=2
            )
        )
    for side in (-WIDTH / 2, WIDTH / 2):
        ax.plot([x + side] * 2, [y - half, y + half], color=t["ink"], lw=1)
    ax.add_patch(
        Ellipse((x, y + half), WIDTH, lid, fc=t["bg"], zorder=3, **style)
    )


def _summary(ax, x, y, t):
    """What Claude says, as a speech bubble."""
    frame(ax, x, y, t)
    foot = y - HEIGHT / 2
    ax.plot(
        [x - 0.12, x - 0.12, x - 0.02],
        [foot, foot - 0.09, foot],
        color=t["ink"],
        lw=1,
        solid_joinstyle="round",
        zorder=3,
    )
    ax.plot([x - 0.112, x - 0.03], [foot] * 2, color=t["bg"], lw=1.6, zorder=3)
    text_lines(ax, x, y - 0.03, t)


def session(t):
    """One session, from Kaggle to the summary."""
    fig, ax = canvas(6.4, 2.5)
    y, side = 1.14, WIDTH / 2
    kaggle, store, claims, report, summary = 0.52, 1.82, 3.12, 4.6, 5.88
    _forum(ax, kaggle, y, t)
    _store(ax, store, y, t)
    frame(ax, claims, y, t)
    bars(ax, claims, y, t)
    tick(ax, claims + side, y + HEIGHT / 2, t)
    frame(ax, report, y, t)
    strip(ax, report, y, t, top=True)
    text_lines(ax, report, y - 0.08, t)
    _summary(ax, summary, y, t)
    for x, name in (
        (kaggle, "Kaggle"),
        (store, "store"),
        (claims, "claims"),
        (report, "report"),
        (summary, "summary"),
    ):
        note(ax, x, y - 0.38, t, tr(name), color=t["ink"])
    for start, end, sprite, number, name, below in (
        (kaggle, store, "computer", 1, "Collect", "official API"),
        (store, claims, "papers", 2, "Extract", "new posts"),
        (claims, report, "computer", 3, "Report", "fixed rules"),
        (report, summary, "robot", 4, "Summarise", "Act list first"),
    ):
        middle = (start + end) / 2 + (0.09 if number == 3 else 0)
        flow(ax, [(start + side, y), (end - side, y)], t)
        dark = {"navy": number == 4}
        agent(ax, middle, y, t, sprite, number, tr(name), tr(below), **dark)

    # The report also draws on everything in the store that is not a claim.

    top, join = y + 1.02, claims + side + 0.14
    ax.plot(
        [store, store, join, join],
        [y + HEIGHT / 2, top, top, y],
        color=t["ink"],
        lw=1.2,
        solid_joinstyle="miter",
        zorder=1,
    )
    label = tr("notebooks, scores, and new posts")
    note(ax, (store + join) / 2, top + 0.12, t, label)

    # The next session starts where this one ended.

    right, left, foot = summary + side + 0.14, 0.12, y - 0.82
    flow(
        ax,
        [
            (summary + side, y),
            (right, y),
            (right, foot),
            (left, foot),
            (left, y),
            (kaggle - side, y),
        ],
        t,
        dashed=True,
    )
    label = tr("the next session starts where this one ended")
    note(ax, (left + right) / 2, foot - 0.14, t, label)
    return fig


if __name__ == "__main__":
    render({"session": session}, BODY, surface="card")
