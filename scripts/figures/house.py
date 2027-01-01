"""The site's matplotlib house style: IBM Plex Sans, site ink colours, blue accent.

Figures are plain matplotlib plots with no background of their own, so they
sit on the page like the text does. Every figure is drawn twice, once per
theme, and saved as name-light.svg and name-dark.svg. Project pages pick the
one that matches the theme.
"""

from contextlib import contextmanager
from pathlib import Path
import sys
import tempfile

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

REPO = Path(__file__).resolve().parents[2]

# A script run with "ja" draws its figures in Japanese.

LOCALE = "ja" if "ja" in sys.argv[1:] else "en"

# bg is the colour behind the figure. It fills open markers and is never
# painted as a background. A highlight tile sits on a card, so it takes the
# card colour.

INKS = {
    "light": dict(
        ink="#1a1d23",
        muted="#545a66",
        faint="#c4c9d3",
        grid="#e1e4ea",
        accent="#2350b8",
    ),
    "dark": dict(
        ink="#eef1f6",
        muted="#a9b0bd",
        faint="#4a5160",
        grid="#2b313b",
        accent="#82a8ff",
    ),
}

SURFACES = {
    "page": dict(light="#f6f7f9", dark="#14171c"),
    "card": dict(light="#ffffff", dark="#1b1f26"),
}

BASE = {
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.9,
    "axes.grid": True,
    "axes.axisbelow": True,
    "axes.labelsize": 10.5,
    "axes.labelpad": 8,
    "grid.linewidth": 0.7,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "legend.frameon": False,
    "font.size": 10.5,
    "figure.facecolor": "none",
    "axes.facecolor": "none",
    "savefig.facecolor": "none",
    "savefig.dpi": 300,
}

FONT = "IBM Plex Sans"

# Japanese glyphs come from macOS's gothic, which is also what the page's own
# Japanese text uses there. Latin text and numbers stay in IBM Plex Sans.

FONT_JA = "Hiragino Sans"


def _load_site_font():
    """Register the site's woff2 fonts with matplotlib, which reads TTF only."""
    from fontTools.ttLib import TTFont

    out = Path(tempfile.gettempdir()) / "site-figure-fonts"
    out.mkdir(exist_ok=True)
    for weight in ("Regular", "Medium", "SemiBold", "Bold"):
        ttf = out / f"IBMPlexSans-{weight}.ttf"
        if not ttf.exists():
            font = TTFont(REPO / f"public/fonts/IBMPlexSans-{weight}.woff2")
            font.flavor = None
            font.save(ttf)
        font_manager.fontManager.addfont(str(ttf))


_load_site_font()


@contextmanager
def theme(mode: str, surface: str = "page"):
    """Apply the house style for one theme and yield its colours."""
    t = {**INKS[mode], "bg": SURFACES[surface][mode], "mode": mode}
    rc = {
        **BASE,
        "font.family": [FONT, FONT_JA] if LOCALE == "ja" else FONT,
        "text.color": t["ink"],
        "axes.labelcolor": t["muted"],
        "axes.edgecolor": t["muted"],
        "xtick.color": t["muted"],
        "ytick.color": t["muted"],
        "grid.color": t["grid"],
    }
    with plt.style.context(["default", rc]):
        yield t


def save(fig, directory: Path, name: str, mode: str):
    directory.mkdir(parents=True, exist_ok=True)
    fig.savefig(directory / f"{name}-{mode}.svg", metadata={"Date": None})
    plt.close(fig)


def translator(japanese: dict[str, str]):
    """Return a function giving a label in the language being drawn. A label
    with no Japanese, such as a name, stays as it is."""
    return lambda s: japanese.get(s, s) if LOCALE == "ja" else s


def percent(value: float, digits: int = 0) -> str:
    """A percentage, set the way the page sets it in each language."""
    space = "" if LOCALE == "ja" else " "
    return f"{value:.{digits}f}{space}%"


def render(figures: dict, directory: Path, surface: str = "page"):
    """Draw each figure function in both themes into directory. Japanese
    versions go into a ja/ folder inside it."""
    if LOCALE == "ja":
        directory = directory / "ja"
    for name, draw in figures.items():
        for mode in INKS:
            with theme(mode, surface) as t:
                save(draw(t), directory, name, mode)
        print(f"{directory.relative_to(REPO)}/{name}-{{light,dark}}.svg")
