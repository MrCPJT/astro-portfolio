"""House style for cpjt.dev project figures.

Computer Modern type in the site's colours. Axes stay quieter than the data,
and the plot area carries no text: keys and findings go in the page caption.
Figures sit on a white panel in a 4:3 tile and open larger in a dialog.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.ticker import (  # noqa: E402
    AutoMinorLocator,
    FuncFormatter,
    LogLocator,
    MultipleLocator,
    NullFormatter,
    NullLocator,
)

TILE = (5.35, 3.45)
WIDE = (5.35, 3.45)
SQUARE = (3.72, 3.72)
COMPACT = (3.65, 3.45)


@dataclass(frozen=True)
class Style:
    """One complete look."""

    ink: str
    muted: str
    rule: str
    accent: str
    paper: str
    boxed: bool
    frame: float
    tick_direction: str
    minor_ticks: bool
    grid: bool
    label_size: float
    tick_size: float


STYLES = {
    # Default. Site palette, open axes, outward major ticks, light guides.

    "site": Style(ink="#1a1d23", muted="#545a66", rule="#d2d6de", accent="#2350b8", paper="#ffffff",
                  boxed=False, frame=0.58, tick_direction="out", minor_ticks=False, grid=True,
                  label_size=11.4, tick_size=10.4),

    # LaTeX article. Black ink, boxed axes, inward major and minor ticks.

    "latex": Style(ink="#000000", muted="#6e6e6e", rule="#8c8c8c", accent="#1f4e9c", paper="#ffffff",
                   boxed=True, frame=1.0, tick_direction="in", minor_ticks=True, grid=False,
                   label_size=10.5, tick_size=9.5),
}

V = STYLES["site"]

# Mark weights, in points.

INTERVAL_WIDTH = 1.1
CAP = 2.6
CURVE_WIDTH = 1.35
MARKER = 4.5
NULL_WIDTH = 0.7
GUIDE_WIDTH = 0.5
DASH = (0, (4, 2))
BAND_ALPHA = {"ink": 0.105, "accent": 0.16}


def use(name: str = "site") -> Style:
    """Apply one style's rcParams."""
    global V
    V = STYLES[name]
    frame_colour = V.ink if V.boxed else V.muted
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["cmr10"],
            "mathtext.fontset": "cm",
            "axes.formatter.use_mathtext": True,
            "axes.unicode_minus": False,
            "font.size": V.label_size,
            "text.color": V.ink,
            "axes.labelcolor": V.ink,
            "axes.labelsize": V.label_size,
            "axes.edgecolor": frame_colour,
            "axes.linewidth": V.frame,
            "axes.facecolor": V.paper,
            "axes.spines.top": V.boxed,
            "axes.spines.right": V.boxed,
            "axes.grid": False,
            "axes.axisbelow": True,
            "grid.color": V.rule,
            "grid.linewidth": GUIDE_WIDTH,
            "xtick.color": frame_colour,
            "ytick.color": frame_colour,
            "xtick.labelcolor": frame_colour,
            "ytick.labelcolor": frame_colour,
            "xtick.labelsize": V.tick_size,
            "ytick.labelsize": V.tick_size,
            "xtick.direction": V.tick_direction,
            "ytick.direction": V.tick_direction,
            "xtick.top": V.boxed,
            "ytick.right": V.boxed,
            "xtick.major.size": 4.0 if V.boxed else 3.0,
            "ytick.major.size": 4.0 if V.boxed else 3.0,
            "xtick.major.width": V.frame,
            "ytick.major.width": V.frame,
            "xtick.minor.size": 2.2,
            "ytick.minor.size": 2.2,
            "xtick.minor.width": 0.8 * V.frame,
            "ytick.minor.width": 0.8 * V.frame,
            "lines.linewidth": CURVE_WIDTH,
            "lines.markersize": MARKER,
            "legend.frameon": False,
            "figure.facecolor": V.paper,
            "savefig.facecolor": V.paper,
            "svg.fonttype": "path",
            "svg.hashsalt": "cpjt",
        }
    )
    return V


def figure(size: tuple[float, float] = TILE, **kwargs) -> tuple[Figure, Axes]:
    """A figure with constrained layout. Side-by-side panels get a gutter for edge labels."""
    fig, axes = plt.subplots(figsize=size, layout="constrained", **kwargs)
    if kwargs.get("ncols", 1) > 1:
        fig.get_layout_engine().set(wspace=0.06)
    return fig, axes


def guides(ax: Axes, axis: str = "x") -> None:
    """Light guides along the measured axis ("x", "y" or "both"), behind the data."""
    if V.grid:
        ax.grid(axis=axis, which="major")


def categorical(ax: Axes, axis: str = "y") -> None:
    """A category axis: no tick marks, and no axis line on open axes."""
    ax.tick_params(axis=axis, which="both", length=0, pad=6, labelcolor=V.ink)
    getattr(ax, f"{axis}axis").set_minor_locator(NullLocator())
    if not V.boxed:
        ax.spines["left" if axis == "y" else "bottom"].set_visible(False)


def panel_label(ax: Axes, letter: str) -> None:
    """(a), (b) above the top-left corner of a panel."""
    ax.text(0.0, 1.03, f"({letter})", transform=ax.transAxes, va="bottom", ha="left",
            fontsize=V.label_size)


def zero_line(ax: Axes, x: float = 0.0, *, vertical: bool = True) -> None:
    """Solid line at no change."""
    draw = ax.axvline if vertical else ax.axhline
    draw(x, color=V.ink, linewidth=NULL_WIDTH, zorder=1)


def band(ax: Axes, lo: float, hi: float) -> None:
    """Reference range as two muted dashed rules."""
    for x in (lo, hi):
        ax.axvline(x, color=V.muted, linewidth=NULL_WIDTH, linestyle=DASH, zorder=1)


def diagonal(ax: Axes, lo: float = 0.0, hi: float = 1.0) -> None:
    """Muted dashed equality line."""
    ax.plot([lo, hi], [lo, hi], color=V.muted, linewidth=NULL_WIDTH, linestyle=DASH, zorder=1)


def interval(
    ax: Axes,
    y: float,
    est: float,
    lo: float,
    hi: float,
    *,
    color: str | None = None,
    marker: str = "o",
    hollow: bool = False,
    size: float = MARKER,
    vertical: bool = False,
) -> None:
    """Point estimate with a capped 95% interval, horizontal unless `vertical`."""
    color = color or V.ink
    err = [[est - lo], [hi - est]]
    x, yy = (y, est) if vertical else (est, y)
    ax.errorbar(
        x,
        yy,
        xerr=None if vertical else err,
        yerr=err if vertical else None,
        fmt=marker,
        markersize=size,
        color=color,
        markerfacecolor=V.paper if hollow else color,
        markeredgewidth=INTERVAL_WIDTH,
        elinewidth=INTERVAL_WIDTH,
        capsize=CAP,
        capthick=INTERVAL_WIDTH,
        zorder=3,
        clip_on=False,
    )


def ribbon(ax: Axes, x, lo, hi, *, color: str | None = None) -> None:
    """95% band behind a line, with no outline."""
    color = color or V.ink
    alpha = BAND_ALPHA["accent" if color == V.accent else "ink"]
    ax.fill_between(x, lo, hi, color=color, alpha=alpha, linewidth=0, zorder=1)


def wilson(k, n, z: float = 1.96):
    """Wilson score interval for k successes in n trials. Works on arrays."""
    import numpy as np

    k, n = np.asarray(k, float), np.asarray(n, float)
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return centre - half, centre + half


# Axis limits always land on major ticks. Steps are 1, 2, 2.5 or 5 times a
# power of ten, chosen so the axis carries about `target` intervals.

STEPS = (1.0, 2.0, 2.5, 5.0)
MINOR_DIVISIONS = {1.0: 5, 2.0: 4, 2.5: 5, 5.0: 5}


def _rounded(lo: float, hi: float, step: float) -> tuple[float, float]:
    return math.floor(lo / step + 1e-9) * step, math.ceil(hi / step - 1e-9) * step


def nice_step(lo: float, hi: float, target: int = 5) -> float:
    """Tick step whose rounded-out axis has the interval count closest to `target`.

    Ties go to the larger step, which gives fewer, cleaner labels.
    """
    mag = 10 ** math.floor(math.log10((hi - lo) / target))
    candidates = [m * mag * k for k in (0.1, 1, 10) for m in STEPS]

    def intervals(step: float) -> float:
        a, b = _rounded(lo, hi, step)
        return (b - a) / step

    return min(candidates, key=lambda st: (abs(intervals(st) - target), -st))


def nice_limits(lo: float, hi: float, *, target: int = 5, pad: float = 0.03,
                step: float | None = None) -> tuple[float, float, float]:
    """Pad the data range, then widen it outward to the nearest ticks."""
    margin = pad * (hi - lo)
    lo, hi = lo - margin, hi + margin
    step = step or nice_step(lo, hi, target)
    return (*_rounded(lo, hi, step), step)


def _apply(ax: Axes, axis: str, lo: float, hi: float, step: float) -> None:
    getattr(ax, f"set_{axis}lim")(lo, hi)
    target = getattr(ax, f"{axis}axis")
    target.set_major_locator(MultipleLocator(step))
    if V.minor_ticks:
        mantissa = round(step / 10 ** math.floor(math.log10(step)), 2)
        target.set_minor_locator(AutoMinorLocator(MINOR_DIVISIONS.get(mantissa, 5)))
    else:
        target.set_minor_locator(NullLocator())


def set_axis(ax: Axes, lo: float, hi: float, *, axis: str = "x", target: int = 5, pad: float = 0.03,
             step: float | None = None, bounds: tuple[float, float] | None = None) -> float:
    """Set tick-aligned limits around the data range [lo, hi]. Returns the step.

    `bounds` clips the limits to a quantity's natural range, such as 0 to 100 %.
    """
    if bounds:
        margin = pad * (hi - lo)
        lo, hi, pad = max(lo - margin, bounds[0]), min(hi + margin, bounds[1]), 0.0
    a, b, step = nice_limits(lo, hi, target=target, pad=pad, step=step)
    if bounds:
        a, b = max(a, bounds[0]), min(b, bounds[1])
    _apply(ax, axis, a, b, step)
    return step


def set_axes_equal_span(pairs: list[tuple[Axes, float, float]], *, axis: str = "x", target: int = 5,
                        pad: float = 0.03) -> float:
    """Tick-aligned limits with the same span and step on every axis."""
    _, w_lo, w_hi = max(pairs, key=lambda t: t[2] - t[1])
    margin = pad * (w_hi - w_lo)
    step = nice_step(w_lo - margin, w_hi + margin, target)
    limits = [nice_limits(lo, hi, pad=pad, step=step)[:2] for _, lo, hi in pairs]
    span = max(b - a for a, b in limits)
    for (ax, lo, hi), (a, b) in zip(pairs, limits):

        # Add whole steps to whichever side sits closer to the data.

        while b - a < span - 1e-9:
            if (lo - a) <= (b - hi):
                a -= step
            else:
                b += step
        _apply(ax, axis, a, b, step)
    return step


def set_log_axis(ax: Axes, lo: float, hi: float, *, axis: str = "x") -> None:
    """Log axis from whole decade to whole decade."""
    getattr(ax, f"set_{axis}scale")("log")
    getattr(ax, f"set_{axis}lim")(10 ** math.floor(math.log10(lo)), 10 ** math.ceil(math.log10(hi)))
    target = getattr(ax, f"{axis}axis")
    target.set_major_locator(LogLocator(base=10))
    if V.minor_ticks:
        target.set_minor_locator(LogLocator(base=10, subs=range(2, 10)))
    else:
        target.set_minor_locator(NullLocator())
    target.set_minor_formatter(NullFormatter())


def num(v: float, decimals: int = 1, *, sign: bool = False, unit: str = "") -> str:
    """Format a number for display, with a mathtext minus that renders in Computer Modern."""
    if sign and abs(v) < 10 ** (-decimals) / 2:
        return f"0{unit}"
    text = f"{v:{'+' if sign else ''}.{decimals}f}{unit}"
    return f"${text}$" if "-" in text else text


def signed(decimals: int = 0) -> FuncFormatter:
    """Tick labels with an explicit sign."""
    return FuncFormatter(lambda v, _pos: num(v, decimals, sign=True))


def plain(decimals: int = 0) -> FuncFormatter:
    """Tick labels with a fixed number of decimals."""
    return FuncFormatter(lambda v, _pos: num(v, decimals))


def save(fig: Figure, path: str | Path) -> Path:
    """Write SVG with text as paths and no timestamp, so reruns are byte-stable."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, metadata={"Date": None, "Creator": None}, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    return path
