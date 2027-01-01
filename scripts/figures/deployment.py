"""The diagram of a deployed model, shared by the student and spam pages.

It follows a model from a table of data to an answer over HTTP.
"""

from matplotlib.patches import (
    Circle,
    Ellipse,
    FancyBboxPatch,
    PathPatch,
    Polygon,
    Rectangle,
)
from matplotlib.path import Path
from robots import (
    HEIGHT,
    PIXEL,
    WIDTH,
    canvas,
    flow,
    frame,
    note,
    stand,
    step,
    write,
)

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
        flow(ax, [(start + side, top), (end - side, top)], t)
        stand(ax, "computer", middle, top + 0.03, t, PIXEL)
        step(ax, middle, top + 0.54, t, number, tr(name))
        note(ax, middle, top - 0.13, t, below)

    # Sent to AWS.

    flow(ax, [(built, top - 0.45), (built, foot + half)], t)
    stand(ax, "computer", built - 0.3, 1.34, t, PIXEL)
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
        flow(ax, [(start - side, foot), (end + side, foot)], t)
    middle = (address - reach + answer + side) / 2
    stand(ax, "computer", middle, foot + 0.03, t, PIXEL)
    step(ax, middle, foot + 0.54, t, 4, tr("Answer"))
    note(ax, middle, foot - 0.13, t, "POST /predict")
    return fig
