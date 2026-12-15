"""House style for cpjt.dev project figures.

Figures sit on a white panel in a 4:3 tile and open larger in a dialog.
They should read like a figure in a careful paper: one message, honest
uncertainty, direct labels, one accent colour.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

FONT_DIR = Path(__file__).parent / "fonts"

# Palette, matched to the site's light theme.

INK = "#1a1d23"
MUTED = "#545a66"
SUBTLE = "#8a909c"
RULE = "#d2d6de"
WASH = "#eceef2"
ACCENT = "#2350b8"
ACCENT_WASH = "#dbe4f7"

# Second hue, only when two series must both carry meaning.
# Blue and ochre stay distinct under the common colour-vision deficiencies.

CONTRAST = "#b26a00"

# Tile is 4:3. WIDE suits two panels side by side.

TILE = (6.4, 4.8)
WIDE = (8.0, 4.8)


def use() -> None:
    """Register IBM Plex Sans and apply the house rcParams."""
    for path in FONT_DIR.glob("*.ttf"):
        font_manager.fontManager.addfont(str(path))

    plt.rcParams.update(
        {
            "font.family": "IBM Plex Sans",
            "font.size": 11,
            "text.color": INK,
            "axes.labelcolor": MUTED,
            "axes.labelsize": 10.5,
            "axes.titlesize": 11.5,
            "axes.titleweight": "semibold",
            "axes.titlelocation": "left",
            "axes.titlepad": 10,
            "axes.edgecolor": RULE,
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "axes.axisbelow": True,
            "axes.prop_cycle": plt.cycler(color=[INK, ACCENT, CONTRAST, SUBTLE]),
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "xtick.major.size": 3,
            "ytick.major.size": 0,
            "xtick.major.width": 0.8,
            "grid.color": WASH,
            "grid.linewidth": 0.8,
            "lines.linewidth": 1.4,
            "lines.solid_capstyle": "butt",
            "legend.frameon": False,
            "legend.fontsize": 10,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "svg.fonttype": "path",
            "svg.hashsalt": "cpjt",
        }
    )


def figure(size: tuple[float, float] = TILE, **kwargs) -> tuple[Figure, Axes]:
    """A figure with constrained layout at the given size in inches."""
    return plt.subplots(figsize=size, layout="constrained", **kwargs)


def zero_line(ax: Axes, x: float = 0.0, *, vertical: bool = True) -> None:
    """Reference line at a null value, drawn under the data."""
    draw = ax.axvline if vertical else ax.axhline
    draw(x, color=MUTED, linewidth=0.9, zorder=1)


def xgrid(ax: Axes) -> None:
    """Light vertical gridlines for reading values off a horizontal scale."""
    ax.grid(axis="x", which="major")
    ax.spines["left"].set_visible(False)


def interval(
    ax: Axes,
    y: float,
    est: float,
    lo: float,
    hi: float,
    *,
    color: str = INK,
    hollow: bool = False,
    size: float = 6.0,
    linewidth: float = 1.6,
) -> None:
    """Point estimate with a horizontal 95% interval."""
    ax.plot([lo, hi], [y, y], color=color, linewidth=linewidth, zorder=2)
    ax.plot(
        est,
        y,
        "o",
        markersize=size,
        markerfacecolor="white" if hollow else color,
        markeredgecolor=color,
        markeredgewidth=1.4,
        zorder=3,
    )


def num(v: float, decimals: int = 1, *, sign: bool = False, unit: str = "") -> str:
    """Format a number for display, with a true minus sign."""
    if sign and abs(v) < 10 ** (-decimals) / 2:
        return f"0{unit}"
    text = f"{v:{'+' if sign else ''}.{decimals}f}{unit}"
    return text.replace("-", "−")


def signed(decimals: int = 0, unit: str = "") -> FuncFormatter:
    """Tick labels with an explicit sign and a true minus."""
    return FuncFormatter(lambda v, _pos: num(v, decimals, sign=True, unit=unit))


def plain(decimals: int = 0, unit: str = "") -> FuncFormatter:
    """Tick labels with a true minus and an optional unit."""

    return FuncFormatter(lambda v, _pos: num(v, decimals, unit=unit))


def note(ax: Axes, text: str, xy: tuple[float, float], xytext: tuple[float, float], **kwargs) -> None:
    """Muted annotation with a thin leader, coordinates in data units."""
    ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        fontsize=9.5,
        color=MUTED,
        arrowprops={"arrowstyle": "-", "color": SUBTLE, "linewidth": 0.8, "shrinkB": 4},
        **kwargs,
    )


def save(fig: Figure, path: str | Path) -> Path:
    """Write SVG with text as paths and no timestamp, so reruns are byte-stable."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, metadata={"Date": None, "Creator": None}, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return path
