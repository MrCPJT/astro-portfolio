"""Pixel robots and the parts of a flow diagram, shared by the figures.

The robots are the ones in the Mina page's banner, copied pixel for pixel. A
white robot stands for an agent or another language model, a navy one for the
user's main Claude session, and a computer for plain code. Each sprite is
written as rows of letters, with one letter to a pixel and a dot where nothing
is drawn.
"""

from collections import defaultdict

import matplotlib.pyplot as plt
from matplotlib.patches import (
    Circle,
    Ellipse,
    FancyBboxPatch,
    PathPatch,
    Rectangle,
)
from matplotlib.path import Path

PALETTE = {
    "e": "#fff4dd",
    "f": "#ffbf58",
    "g": "#f8dcaa",
    "h": "#b97c4e",
    "b": "#754733",
    "j": "#92a6b3",
    "k": "#e2edf0",
    "l": "#516786",
    "m": "#8ef1cc",
    "s": "#285375",
    "t": "#47849a",
    "v": "#101727",
}

# The navy robot swaps the four colours of the body.

NAVY = {"k": "#4f6a92", "j": "#3a5075", "l": "#24344f", "e": "#8fa9cc"}

# A robot's edge, dark on the light panel and lighter on the dark one.

EDGE = {"light": "#1f2d3a", "dark": "#7d8899"}

# Amber, as on the robots' antennae, marks what needs attention.

AMBER = "#ffbf58"

ROBOT = """
.........ff.........
........ffff........
.........ff.........
.........jj.........
.........jj.........
..keeeeeeeeeeeeeek..
.kkkkkkkkkkkkkkkkkk.
.kkkkkkkkkkkkkkkkkk.
.kkkkvvvvvvvvvvvvkk.
.kkkvvvvvvvvvvvvvvk.
lkkkvvvmmvvvvmmvvvkl
lkkkvvvmmvvvvmmvvvkl
lkkkvvvmmvvvvmmvvvkl
lkkkvvvmmvvvvmmvvvkl
.kkkvvvvvvvvvvvvvvk.
.jkkkvvvvvvvvvvvvkj.
.jjjjjjjjjjjjjjjjjj.
..jjjjjjjjjjjjjjjj..
.kk.jjkkkkkkkkjj.kk.
kkkkjjkkkkkkkkjjkkkk
kkkkjjkklmmlkkjjkkkk
lkkljjkkllllkkjjlkkl
lllljjkkkkkkkkjjllll
.llljjkkkkkkkkjjlll.
...ljjjjjjjjjjjjl...
...lllll....lllll...
...kkkkk....kkkkk...
..jjjjjjj..jjjjjjj..
...jjjjj....jjjjj...
"""

PAPERS = """
......................eeeeeeeeeeeeeeee.
.........ff...........gggggggggggggggg.
........ffff..........hhhhhhhhhhhhhhhh.
.........ff..........eeeeeeeeeeeeeeee..
.........jj..........gggggggggggggggg..
.........jj..........hhhhhhhhhhhhhhhh..
..keeeeeeeeeeeeeek...eeeeeeeeeeeeeeee..
.kkkkkkkkkkkkkkkkkk..gggggggggggggggg..
.kkkkkkkkkkkkkkkkkk..hhhhhhhhhhhhhhhh..
.kkkkvvvvvvvvvvvvkk...eeeeeeeeeeeeeeee.
.kkkvvvvvvvvvvvvvvk...gggggggggggggggg.
lkkkvvvmmvvvvmmvvvkl..hhhhhhhhhhhhhhhh.
lkkkvvvmmvvvvmmvvvkl...eeeeeeeeeeeeeeee
lkkkvvvmmvvvvmmvvvkl...gggggggggggggggg
lkkkvvvmmvvvvmmvvvkl...hhhhhhhhhhhhhhhh
.kkkvvvvvvvvvvvvvvk...eeeeeeeeeeeeeeee.
.jkkkvvvvvvvvvvvvkj...gggggggggggggggg.
.jjjjjjjjjjjjjjjjjj...hhhhhhhhhhhhhhhh.
..jjjjjjjjjjjjjjjj...eeeeeeeeeeeeeeee..
.kk.jjkkkkkkkkjjjjjj.gggggggggggggggg..
kkkkjjkkkkkkkkjljjjjlhhhkkkkhhhhhhhhh..
kkkkjjkklmmlkkjljjjjjjjkkkkkk..........
lkkljjkkllllkkjlljjjjjjkkkkkk..........
lllljjkkkkkkkkjjlljjjjjjkkkk...........
.llljjkkkkkkkkjjl......................
...ljjjjjjjjjjjjl......................
...lllll....lllll......................
...kkkkk....kkkkk......................
..jjjjjjj..jjjjjjj.....................
...jjjjj....jjjjj......................
"""

GLASS = """
...............................ff.........
..............................ffff........
...............................ff.........
.......bbb.....................jj.........
....bbbfffbbb..................jj.........
...bbffsssffbb..........keeeeeeeeeeeeeek..
..bffsstttssffb........kkkkkkkkkkkkkkkkkk.
.bbfstttttttsfbb.......kkkkkkkkkkkkkkkkkk.
.bfsteeetttttsfb.......kkvvvvvvvvvvvvkkkk.
.bfsettttttttsfb.......kvvvvvvvvvvvvvvkkk.
bfstetttttttttsfb.....lkvvvmmvvvvmmvvvkkkl
bfstttttttttttsfb.....lkvvvmmvvvvmmvvvkkkl
bfstttttttttttsfb.....lkvvvmmvvvvmmvvvkkkl
.bfstttttttttsfb......lkvvvmmvvvvmmvvvkkkl
.bfstttttttttsfb.......kvvvvvvvvvvvvvvkkk.
.bbfstttttttsfbb.......jkvvvvvvvvvvvvkkkj.
..bffsstttssffbh.......jjjjjjjjjjjjjjjjjj.
...bbffsssffbbhhh.......jjjjjjjjjjjjjjjj..
....bbbfffbbb.hhhh....jjjjjjkkkkkkkkjj.kk.
.......bbb.....hhhkkkkjjjjljkkkkkkkkjjkkkk
................hkkkkkkjjjljkklmmlkkjjkkkk
.................kkkkkklllljkkllllkkjjlkkl
..................kkkklllljjkkkkkkkkjjllll
...................hhh...ljjkkkkkkkkjjlll.
.........................ljjjjjjjjjjjjl...
.........................lllll....lllll...
.........................kkkkk....kkkkk...
........................jjjjjjj..jjjjjjj..
.........................jjjjj....jjjjj...
"""

COMPUTER = """
.kkkkkkkkkkkkkkkkkk.
kkeeeeeeeeeeeeeeeekk
kkvvvvvvvvvvvvvvvvkk
kvvvvvvvvvvvvvvvvvvk
kvvmmvvvvvvvvvvvvvvk
kvvvmmvvvvvvvvvvvvvk
kvvvvmmvvvvvvvvvvvvk
kvvvvmmvvvvvvvvvvvvk
kvvvmmvvvvvvvvvvvvvk
kvvmmvvvmmmmmvvvvvvk
kvvvvvvvvvvvvvvvvvvk
kkvvvvvvvvvvvvvvvvkk
kkkkkkkkkkkkkkkfkkkk
jjjjjjjjjjjjjjjjjjjj
.......llllll.......
.......jjjjjj.......
....jjjjjjjjjjjj....
....llllllllllll....
"""

SPRITES = {
    "robot": ROBOT,
    "papers": PAPERS,
    "glass": GLASS,
    "computer": COMPUTER,
    "head": "\n".join(ROBOT.split()[:18]),
}


def _pixels(name, flip):
    """The sprite's cells and letters, with y counted up from its feet."""
    rows = SPRITES[name].split()
    width, height = len(rows[0]), len(rows)
    return {
        (width - 1 - x if flip else x, height - 1 - y): letter
        for y, row in enumerate(rows)
        for x, letter in enumerate(row)
        if letter != "."
    }, width


def _outline(cells, place):
    """One path round the cells, with equal runs in touching rows merged."""
    rows = defaultdict(list)
    for x, y in cells:
        rows[y].append(x)
    vertices, codes, open_runs = [], [], {}
    for y in range(min(rows), max(rows) + 2):
        runs = {}
        for x in sorted(rows.get(y, [])):
            start = next((s for s, end in runs.items() if end == x - 1), x)
            runs[start] = x
        for run in [r for r in open_runs if r not in set(runs.items())]:
            (x0, x1), y0 = run, open_runs.pop(run)
            corners = [(x0, y0), (x1 + 1, y0), (x1 + 1, y), (x0, y), (x0, y0)]
            vertices += [place(*corner) for corner in corners]
            codes += [Path.MOVETO, *[Path.LINETO] * 3, Path.CLOSEPOLY]
        for run in runs.items():
            open_runs.setdefault(run, y)
    return Path(vertices, codes)


def stand(ax, name, x, y, t, unit, navy=False, flip=False):
    """Stand a sprite on (x, y), centred, with pixels of the given size."""
    cells, width = _pixels(name, flip)
    colours = {**PALETTE, **NAVY} if navy else PALETTE

    def place(column, row):
        return x + (column - width / 2) * unit, y + row * unit

    # The edge goes down first, then the commonest colour under all the
    # others, so no gap shows between two colours.

    letters = list(cells.values())
    order = sorted(set(letters), key=letters.count, reverse=True)
    body = _outline(cells, place)
    edge = EDGE[t["mode"]]
    ax.add_patch(
        PathPatch(body, fc=edge, ec=edge, lw=1.7, joinstyle="miter", zorder=5)
    )
    ax.add_patch(PathPatch(body, fc=colours[order[0]], ec="none", zorder=5))
    for letter in order[1:]:
        part = {cell for cell, other in cells.items() if other == letter}
        path = _outline(part, place)
        ax.add_patch(PathPatch(path, fc=colours[letter], ec="none", zorder=5))


# Parts of a flow diagram. Every object fills the same slot, and a robot's
# pixels have the size below, all in inches.

WIDTH, HEIGHT = 0.5, 0.44
PIXEL = 0.0192


def canvas(width, height):
    """An empty figure measured in inches from its bottom left corner."""
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")
    return fig, ax


def frame(ax, x, y, t, dashed=False):
    """The rounded box an object sits in."""
    ax.add_patch(
        FancyBboxPatch(
            (x - WIDTH / 2, y - HEIGHT / 2),
            WIDTH,
            HEIGHT,
            boxstyle="round,pad=0,rounding_size=0.04",
            fc=t["bg"],
            ec=t["ink"],
            lw=1,
            ls=(0, (3, 2)) if dashed else "-",
            zorder=2,
        )
    )


def text_lines(ax, x, y, t, colour=None, widths=(0.36, 0.26, 0.36), top=0.13):
    """Three lines of writing on a page."""
    for row, width in enumerate(widths):
        level = y + top - 0.09 * row
        ax.plot(
            [x - 0.18, x - 0.18 + width],
            [level, level],
            color=colour or t["ink"],
            lw=1.6,
            solid_capstyle="butt",
            zorder=3,
        )


def strip(ax, x, y, t, top=False):
    """An amber strip along the foot or the head of a page."""
    height = 0.11
    foot = y + HEIGHT / 2 - height if top else y - HEIGHT / 2
    page = FancyBboxPatch(
        (x - WIDTH / 2, y - HEIGHT / 2),
        WIDTH,
        HEIGHT,
        boxstyle="round,pad=0,rounding_size=0.04",
        fc="none",
        ec="none",
    )
    ax.add_patch(page)
    band = Rectangle(
        (x - WIDTH / 2, foot),
        WIDTH,
        height,
        fc=AMBER,
        ec="none",
        alpha=0.55,
        zorder=2.5,
    )
    ax.add_patch(band)
    band.set_clip_path(page)
    line = foot if top else foot + height
    ax.plot(
        [x - WIDTH / 2, x + WIDTH / 2],
        [line, line],
        color=t["ink"],
        lw=0.7,
        zorder=3,
    )


def bars(ax, x, y, t, rows=4):
    """Stored claims, one bar to a claim."""
    for row in range(rows):
        level = y + 0.0455 * (rows - 1) - 0.091 * row
        ax.add_patch(
            Rectangle(
                (x - 0.18, level - 0.027),
                0.36,
                0.054,
                fc=t["accent"],
                ec="none",
                alpha=0.75,
                zorder=3,
            )
        )


def cluster(ax, x, y, t, kept, dropped=(), tint=False):
    """Papers as dots in a dashed ring, dark for kept and grey for dropped."""
    ax.add_patch(
        Ellipse(
            (x, y),
            WIDTH,
            HEIGHT,
            fc=t["accent"] if tint else t["bg"],
            alpha=0.12 if tint else 1,
            ec="none",
            zorder=2,
        )
    )
    ax.add_patch(
        Ellipse(
            (x, y),
            WIDTH,
            HEIGHT,
            fc="none",
            ec=t["ink"],
            lw=1,
            ls=(0, (3, 2)),
            zorder=2,
        )
    )
    for spots, colour in ((kept, t["ink"]), (dropped, t["faint"])):
        for dx, dy in spots:
            ax.add_patch(Circle((x + dx, y + dy), 0.043, fc=colour, zorder=3))


def tick(ax, x, y, t):
    """A badge on the corner of something that code has checked."""
    ax.add_patch(Circle((x, y), 0.075, fc=t["ink"], ec="none", zorder=6))
    ax.plot(
        [x - 0.033, x - 0.009, x + 0.036],
        [y, y - 0.026, y + 0.03],
        color=t["bg"],
        lw=1.4,
        solid_capstyle="round",
        solid_joinstyle="round",
        zorder=7,
    )


def flow(ax, points, t, dashed=False):
    """An arrow through the points, with its head on the last."""
    (x0, y0), (x1, y1) = points[-2:]
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    back = 0.06 / length
    neck = (x1 + (x0 - x1) * back, y1 + (y0 - y1) * back)
    ax.plot(
        *zip(*points[:-1], neck),
        color=t["ink"],
        lw=1.2,
        ls=(0, (3, 2)) if dashed else "-",
        solid_joinstyle="miter",
        zorder=1,
    )
    ax.annotate(
        "",
        xy=(x1, y1),
        xytext=(x0, y0),
        arrowprops={
            "arrowstyle": "-|>",
            "color": t["ink"],
            "lw": 0,
            "mutation_scale": 9,
            "shrinkA": 0,
            "shrinkB": 0,
        },
        zorder=1,
    )


# Half the height of a capital, as a share of the font size. Text set by it
# keeps one baseline along a row, whatever letters it holds.

HALF_CAPITAL = 0.349


def write(ax, x, y, text, size, **style):
    """Text with its capitals centred on y."""
    level = y - HALF_CAPITAL * size / 72
    return ax.text(x, level, text, va="baseline", fontsize=size, **style)


def step(ax, x, y, t, number, name):
    """A step's number in a ring and its name, centred together on x."""
    strong = {"fontweight": "semibold", "color": t["ink"], "zorder": 5}
    label = write(ax, x + 0.09, y, name, 9.5, ha="center", **strong)
    box = label.get_window_extent(ax.figure._get_renderer())
    ring = ax.transData.inverted().transform((box.x0, box.y0))[0] - 0.12
    ax.add_patch(
        Circle((ring, y), 0.078, fc=t["bg"], ec=t["ink"], lw=0.9, zorder=4)
    )
    write(ax, ring, y, str(number), 7.5, ha="center", **strong)


def note(ax, x, y, t, text, ha="center", color=None):
    """A quiet label, such as what an agent works from."""
    write(ax, x, y, text, 8.5, ha=ha, color=color or t["muted"], zorder=4)


def agent(ax, x, y, t, sprite, number, name, below="", **pose):
    """A worker on an arrow, with its step above and its input below."""
    stand(ax, sprite, x, y + 0.03, t, PIXEL, **pose)
    step(ax, x, y + 0.72, t, number, name)
    note(ax, x, y - 0.13, t, below)
