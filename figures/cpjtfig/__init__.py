"""House style for cpjt.dev project figures.

LaTeX paper conventions: boxed axes, inward ticks on all sides, capped error
bars, (a)/(b) panel labels, no titles. Figures sit on a white panel in a 4:3
tile and open larger in a dialog.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.ticker import AutoMinorLocator, FuncFormatter, LogLocator, MultipleLocator, NullFormatter  # noqa: E402

FONT_DIR = Path(__file__).parent / "fonts"

TILE = (4.8, 3.6)
WIDE = (5.6, 3.2)


@dataclass(frozen=True)
class Variant:
    """A complete look: type, ink, frame and how reference bands are drawn."""

    font: str
    size: float
    ink: str
    frame: str
    accent: str
    muted: str
    band: str
    shaded_band: bool
    minor_ticks: bool
    mathtext: bool
    stroke: float = 0.7


VARIANTS = {
    # As latex, set in Source Serif 4, the site's serif.

    "paper": Variant(font="Source Serif 4", size=10.5, ink="#000000", frame="#000000", accent="#1f4e9c",
                     muted="#6e6e6e", band="#8c8c8c", shaded_band=False, minor_ticks=True, mathtext=False,
                     stroke=1.0),

    # Default. Plain LaTeX article: Computer Modern, black ink, article line weight.

    "latex": Variant(font="cmr10", size=10.5, ink="#000000", frame="#000000", accent="#1f4e9c",
                     muted="#6e6e6e", band="#8c8c8c", shaded_band=False, minor_ticks=True, mathtext=True,
                     stroke=1.0),

    # LaTeX type in the site's ink and blue.

    "latex-site": Variant(font="cmr10", size=11, ink="#1a1d23", frame="#1a1d23", accent="#2350b8",
                          muted="#8a909c", band="#8a909c", shaded_band=False, minor_ticks=False, mathtext=True),

    # LaTeX structure set in Source Serif 4, the site's heading face.

    "serif-site": Variant(font="Source Serif 4", size=11, ink="#1a1d23", frame="#1a1d23", accent="#2350b8",
                          muted="#8a909c", band="#8a909c", shaded_band=False, minor_ticks=False, mathtext=False),

    # As serif-site, with a softer frame and a shaded band.

    "serif-soft": Variant(font="Source Serif 4", size=11, ink="#1a1d23", frame="#8a909c", accent="#2350b8",
                          muted="#8a909c", band="#eceef2", shaded_band=True, minor_ticks=False, mathtext=False),
}

V = VARIANTS["latex"]


def use(name: str = "latex") -> Variant:
    """Register fonts and apply one variant's rcParams."""
    global V
    V = VARIANTS[name]
    for path in FONT_DIR.glob("*.ttf"):
        font_manager.fontManager.addfont(str(path))

    family = {"font.family": "serif", "font.serif": [V.font]}
    plt.rcParams.update(
        {
            **family,
            "font.size": V.size,
            "mathtext.fontset": "cm" if V.mathtext else "custom",
            "mathtext.rm": V.font,
            "axes.formatter.use_mathtext": V.mathtext,
            "axes.unicode_minus": not V.mathtext,
            "text.color": V.ink,
            "axes.labelcolor": V.ink,
            "axes.labelsize": V.size,
            "axes.edgecolor": V.frame,
            "axes.linewidth": V.stroke,
            "axes.spines.top": True,
            "axes.spines.right": True,
            "axes.grid": False,
            "axes.prop_cycle": plt.cycler(color=[V.ink, V.accent, V.muted]),
            "xtick.color": V.frame,
            "ytick.color": V.frame,
            "xtick.labelcolor": V.ink,
            "ytick.labelcolor": V.ink,
            "xtick.labelsize": V.size - 1,
            "ytick.labelsize": V.size - 1,
            "xtick.direction": "in",
            "ytick.direction": "in",
            "xtick.top": True,
            "ytick.right": True,
            "xtick.major.size": 4.0,
            "ytick.major.size": 4.0,
            "xtick.minor.size": 2.2,
            "xtick.major.width": V.stroke,
            "ytick.major.width": V.stroke,
            "xtick.minor.width": 0.8 * V.stroke,
            "ytick.minor.size": 2.2,
            "ytick.minor.width": 0.8 * V.stroke,
            "ytick.minor.visible": False,
            "xtick.minor.visible": V.minor_ticks,
            "lines.linewidth": 1.0,
            "legend.frameon": False,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "svg.fonttype": "path",
            "svg.hashsalt": "cpjt",
        }
    )
    return V


def figure(size: tuple[float, float] = TILE, **kwargs) -> tuple[Figure, Axes]:
    """A figure with constrained layout at the given size in inches.

    Side-by-side panels get a gutter wide enough that edge tick labels never touch.
    """
    fig, axes = plt.subplots(figsize=size, layout="constrained", **kwargs)
    if kwargs.get("ncols", 1) > 1:
        fig.get_layout_engine().set(wspace=0.06)
    return fig, axes


def categorical(ax: Axes) -> None:
    """No ticks on a categorical y-axis."""
    ax.tick_params(axis="y", which="both", length=0)


def panel_label(ax: Axes, letter: str) -> None:
    """(a), (b) above the top-left corner of a panel."""
    ax.text(0.0, 1.02, f"({letter})", transform=ax.transAxes, va="bottom", ha="left")


def zero_line(ax: Axes, x: float = 0.0) -> None:
    """Reference line at a null value."""
    ax.axvline(x, color=V.ink, linewidth=0.7 * V.stroke, zorder=1)


def band(ax: Axes, lo: float, hi: float) -> None:
    """Reference range, shaded or as two dashed rules depending on the variant."""
    if V.shaded_band:
        ax.axvspan(lo, hi, color=V.band, linewidth=0, zorder=0)
    else:
        for x in (lo, hi):
            ax.axvline(x, color=V.band, linewidth=0.9 * V.stroke, linestyle=(0, (4, 2)), zorder=0)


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
    size: float = 4.5,
) -> None:
    """Point estimate with a capped horizontal 95% interval."""
    color = color or V.ink
    ax.errorbar(
        est,
        y,
        xerr=[[est - lo], [hi - est]],
        fmt=marker,
        markersize=size,
        color=color,
        markerfacecolor="white" if hollow else color,
        markeredgewidth=1.2 * V.stroke,
        elinewidth=1.2 * V.stroke,
        capsize=2.6,
        capthick=1.2 * V.stroke,
        zorder=3,
        clip_on=False,
    )


# Axis limits always land on major ticks. Steps are 1, 2, 2.5 or 5 times a
# power of ten, chosen so the axis carries about `target` major ticks.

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
    mantissa = round(step / 10 ** math.floor(math.log10(step)), 2)
    target.set_minor_locator(AutoMinorLocator(MINOR_DIVISIONS.get(mantissa, 5)))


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
    """Tick-aligned limits with the same span on every axis, so widths compare directly."""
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
    """Log axis whose limits sit on whole decades, with minor ticks at 2-9."""
    getattr(ax, f"set_{axis}scale")("log")
    getattr(ax, f"set_{axis}lim")(10 ** math.floor(math.log10(lo)), 10 ** math.ceil(math.log10(hi)))
    target = getattr(ax, f"{axis}axis")
    target.set_major_locator(LogLocator(base=10))
    target.set_minor_locator(LogLocator(base=10, subs=range(2, 10)))
    target.set_minor_formatter(NullFormatter())


def ribbon(ax: Axes, x, lo, hi, *, color: str | None = None) -> None:
    """95% band under a line: a light fill with no edge."""
    ax.fill_between(x, lo, hi, color=color or V.ink, alpha=0.15, linewidth=0, zorder=1)


def num(v: float, decimals: int = 1, *, sign: bool = False, unit: str = "") -> str:
    """Format a number for display with a proper minus sign."""
    if sign and abs(v) < 10 ** (-decimals) / 2:
        return f"0{unit}"
    text = f"{v:{'+' if sign else ''}.{decimals}f}{unit}"
    if V.mathtext:
        return f"${text}$".replace("%", r"\%") if "-" in text else text
    return text.replace("-", "−")


def pm() -> str:
    """Plus-minus sign that renders in the variant's font."""
    return r"$\pm$" if V.mathtext else "\u00b1"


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
    fig.savefig(path, metadata={"Date": None, "Creator": None}, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    return path
