"""House style for cpjt.dev project figures.

LaTeX paper conventions: boxed axes, inward ticks on all sides, capped error
bars, (a)/(b) panel labels, no titles. Figures sit on a white panel in a 4:3
tile and open larger in a dialog.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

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
    """A figure with constrained layout at the given size in inches."""
    return plt.subplots(figsize=size, layout="constrained", **kwargs)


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
    )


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
