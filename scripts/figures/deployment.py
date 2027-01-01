"""The diagram of a deployed model, shared by the student and spam pages.

It follows a model from a table of data to an answer over HTTP. The computer
beside each step is written as rows of letters, with one letter to a pixel and
a dot where nothing is drawn.
"""

from collections import defaultdict

import matplotlib.pyplot as plt
from matplotlib.patches import (
    Circle,
    Ellipse,
    FancyBboxPatch,
    PathPatch,
    Polygon,
    Rectangle,
)
from matplotlib.path import Path

PALETTE = {
    "e": "#fff4dd",
    "f": "#ffbf58",
    "j": "#92a6b3",
    "k": "#e2edf0",
    "l": "#516786",
    "m": "#8ef1cc",
    "v": "#101727",
}

# The computer's edge, dark on the light panel and lighter on the dark one.

EDGE = {"light": "#1f2d3a", "dark": "#7d8899"}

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

# Every object fills the same slot, and a pixel has the size below, all in
# inches.

WIDTH, HEIGHT = 0.5, 0.44
PIXEL = 0.0192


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


def computer(ax, x, y, t):
    """Stand the computer on (x, y), centred."""
    rows = COMPUTER.split()
    width, height = len(rows[0]), len(rows)
    cells = {
        (column, height - 1 - row): letter
        for row, line in enumerate(rows)
        for column, letter in enumerate(line)
        if letter != "."
    }

    def place(column, row):
        return x + (column - width / 2) * PIXEL, y + row * PIXEL

    # The edge goes down first, then the commonest colour under all the
    # others, so no gap shows between two colours.

    letters = list(cells.values())
    order = sorted(set(letters), key=letters.count, reverse=True)
    body = _outline(cells, place)
    edge = EDGE[t["mode"]]
    ax.add_patch(
        PathPatch(body, fc=edge, ec=edge, lw=1.7, joinstyle="miter", zorder=5)
    )
    ax.add_patch(PathPatch(body, fc=PALETTE[order[0]], ec="none", zorder=5))
    for letter in order[1:]:
        part = {cell for cell, other in cells.items() if other == letter}
        path = _outline(part, place)
        ax.add_patch(PathPatch(path, fc=PALETTE[letter], ec="none", zorder=5))


def canvas(width, height):
    """An empty figure measured in inches from its bottom left corner."""
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")
    return fig, ax


def frame(ax, x, y, t):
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
            zorder=2,
        )
    )


def flow(ax, start, end, t):
    """A straight arrow."""
    (x0, y0), (x1, y1) = start, end
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    back = 0.06 / length
    neck = (x1 + (x0 - x1) * back, y1 + (y0 - y1) * back)
    ax.plot(
        [x0, neck[0]],
        [y0, neck[1]],
        color=t["ink"],
        lw=1.2,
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


def note(ax, x, y, t, text, color=None):
    """A quiet label, such as the script that a step runs."""
    write(ax, x, y, text, 8.5, ha="center", color=color or t["muted"], zorder=4)


# What fills the slots. The accent tile is the trained model, so it can be
# followed from the training script to the cloud.


def _tile(ax, x, y, t, width, height):
    """The trained model."""
    ax.add_patch(
        FancyBboxPatch(
            (x - width / 2, y - height / 2),
            width,
            height,
            boxstyle="round,pad=0,rounding_size=0.025",
            fc=t["accent"],
            ec="none",
            zorder=3,
        )
    )


def table(ax, x, y, t):
    """A table of data."""
    frame(ax, x, y, t)
    head = Rectangle((x - 0.17, y + 0.06), 0.34, 0.08, fc=t["ink"], zorder=3)
    ax.add_patch(head)
    line = {"color": t["ink"], "lw": 0.7, "zorder": 3}
    for level in (-0.007, -0.073, -0.14):
        ax.plot([x - 0.17, x + 0.17], [y + level] * 2, **line)
    for column in (-0.17, -0.057, 0.057, 0.17):
        ax.plot([x + column] * 2, [y + 0.06, y - 0.14], **line)


def classifier(ax, x, y, t):
    """A trained model, as a curve that parts two kinds of dot."""
    frame(ax, x, y, t)
    _tile(ax, x, y, t, 0.38, 0.32)
    points = ((-0.19, -0.04), (-0.03, -0.16), (0.03, 0.16), (0.19, 0.04))
    curve = Path(
        [(x + dx, y + dy) for dx, dy in points],
        [Path.MOVETO, *[Path.CURVE4] * 3],
    )
    ax.add_patch(PathPatch(curve, fc="none", ec=t["bg"], lw=1.2, zorder=4))
    for dx, dy in ((-0.13, 0.08), (-0.05, 0.02), (-0.03, 0.11)):
        dot = Circle((x + dx, y + dy), 0.022, fc=t["bg"], ec="none", zorder=4)
        ax.add_patch(dot)
    for dx, dy in ((0.13, -0.08), (0.05, -0.02), (0.03, -0.11)):
        dot = Circle((x + dx, y + dy), 0.02, fc="none", ec=t["bg"], zorder=4)
        ax.add_patch(dot)


def package(ax, x, y, t):
    """A Docker image, which holds the model and the code around it."""
    frame(ax, x, y, t)
    _tile(ax, x - 0.095, y, t, 0.17, 0.28)
    for row, width in enumerate((0.15, 0.09, 0.15)):
        ax.plot(
            [x + 0.03, x + 0.03 + width],
            [y + 0.09 - 0.09 * row] * 2,
            color=t["ink"],
            lw=1.6,
            solid_capstyle="butt",
            zorder=3,
        )


def play(ax, x, y, t):
    """A badge on the corner of something that is running."""
    ax.add_patch(Circle((x, y), 0.075, fc=t["ink"], ec="none", zorder=6))
    points = [(x - 0.022, y - 0.038), (x - 0.022, y + 0.038), (x + 0.042, y)]
    ax.add_patch(Polygon(points, fc=t["bg"], ec="none", zorder=7))


def globe(ax, x, y, t):
    """A public address."""
    frame(ax, x, y, t)
    line = {"fc": "none", "ec": t["ink"], "lw": 1, "zorder": 3}
    ax.add_patch(Circle((x, y), 0.15, **line))
    ax.add_patch(Ellipse((x, y), 0.13, 0.3, **line))
    for level in (-0.07, 0, 0.07):
        half = (0.15**2 - level**2) ** 0.5
        ax.plot(
            [x - half, x + half],
            [y + level] * 2,
            color=t["ink"],
            lw=1,
            zorder=3,
        )


def bubble(ax, x, y, t, text):
    """A reply, as a speech bubble around its text."""
    frame(ax, x, y, t)
    foot = y - HEIGHT / 2
    ax.plot(
        [x - 0.12, x - 0.12, x - 0.02],
        [foot, foot - 0.07, foot],
        color=t["ink"],
        lw=1,
        solid_joinstyle="round",
        zorder=3,
    )
    ax.plot([x - 0.112, x - 0.03], [foot] * 2, color=t["bg"], lw=1.6, zorder=3)
    style = {"fontweight": "semibold", "color": t["ink"], "zorder": 4}
    write(ax, x, y, text, 10.5, ha="center", **style)


def deployment(t, tr, script, command, services, reply, meaning):
    """A model's way from a table of data to an answer over HTTP.

    The script trains the model and the command sends it to AWS. Each service
    is a name with the number of slots it covers, from left to right, and the
    reply is given with its meaning.
    """
    fig, ax = canvas(4, 3.02)
    side, half = WIDTH / 2, HEIGHT / 2
    top, foot = 2.26, 0.8

    # Built once, from left to right.

    data, trained, built = 0.36, 1.95, 3.54
    table(ax, data, top, t)
    classifier(ax, trained, top, t)
    package(ax, built, top, t)
    for x, name in ((data, "data"), (trained, "model"), (built, "image")):
        note(ax, x, top - 0.36, t, tr(name), color=t["ink"])
    for start, end, number, name, below in (
        (data, trained, 1, "Train", script),
        (trained, built, 2, "Build", "Dockerfile"),
    ):
        middle = (start + end) / 2
        flow(ax, (start + side, top), (end - side, top), t)
        computer(ax, middle, top + 0.03, t)
        step(ax, middle, top + 0.54, t, number, tr(name))
        note(ax, middle, top - 0.13, t, below)

    # Sent to AWS.

    flow(ax, (built, top - 0.45), (built, foot + half), t)
    computer(ax, built - 0.3, 1.34, t)
    step(ax, built - 0.94, 1.61, t, 3, tr("Deploy"))
    note(ax, built - 0.94, 1.43, t, command)

    # Answers each request, from right to left.

    answer, address, container, stored = 0.36, 1.94, 2.74, 3.54
    slots, reach = (address, container, stored), 0.36
    first = 0
    for name, count in services:
        left, right = slots[first] - reach, slots[first + count - 1] + reach
        first += count
        ax.add_patch(
            FancyBboxPatch(
                (left, foot - 0.49),
                right - left,
                half + 0.61,
                boxstyle="round,pad=0,rounding_size=0.06",
                fc=t["accent"],
                ec="none",
                alpha=0.13,
                zorder=0,
            )
        )
        strong = {"fontweight": "semibold", "color": t["accent"]}
        middle = (left + right) / 2
        write(ax, middle, foot - 0.63, name, 8.5, ha="center", **strong)
    package(ax, stored, foot, t)
    package(ax, container, foot, t)
    play(ax, container + side, foot + half, t)
    globe(ax, address, foot, t)
    bubble(ax, answer, foot, t, reply)
    for x, name in (
        (stored, "image"),
        (container, "container"),
        (address, "address"),
        (answer, meaning),
    ):
        note(ax, x, foot - 0.38, t, tr(name), color=t["ink"])
    for start, end in (
        (stored, container),
        (container, address),
        (address, answer),
    ):
        flow(ax, (start - side, foot), (end + side, foot), t)
    middle = (address - reach + answer + side) / 2
    computer(ax, middle, foot + 0.03, t)
    step(ax, middle, foot + 0.54, t, 4, tr("Answer"))
    note(ax, middle, foot - 0.13, t, "POST /predict")
    return fig
