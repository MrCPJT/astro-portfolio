# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""Figures for the epidemic network modelling project page.

    uv run scripts/figures/epidemic.py
    uv run scripts/figures/epidemic.py ja

The second form draws the Japanese versions into a ja/ folder. It needs macOS
for the Japanese font.

The numbers come from the Modelling-Epidemic-Spread-in-a-Dynamical-Network
repository. Its Data folder holds the EpiModel simulation summaries, copied
unchanged into scripts/figures/data/epidemic. Each chart sits on a panel in
the page, so it is drawn on the panel colour and saved as name-light.svg
and name-dark.svg.
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
import numpy as np
from house import INKS, REPO, percent, render, translator
from matplotlib.colors import LinearSegmentedColormap, to_rgb

BODY = (
    REPO
    / "public/figures/projects/modelling-epidemic-spread-in-a-dynamical-network"
)
DATA = Path(__file__).parent / "data/epidemic"


def _read(name):
    with open(DATA / name) as f:
        return list(csv.DictReader(f))


def _grid(rows, x, y, z):
    """Pivot rows into sorted x and y values and a len(y) by len(x) grid."""
    xs = sorted({float(r[x]) for r in rows})
    ys = sorted({float(r[y]) for r in rows})
    grid = np.full((len(ys), len(xs)), np.nan)
    for r in rows:
        grid[ys.index(float(r[y])), xs.index(float(r[x]))] = float(r[z])
    return np.array(xs), np.array(ys), grid


# Share of 10 runs per cell on a 100-node network. "proportion" is a
# long-term epidemic, "shortprop" a short-term one. Data/simdata_ij.csv

DEGREE_DURATION = _read("simdata_ij.csv")

# Share of 10 runs per cell, mean partnership duration fixed at 35 days.
# Data/simdata_in.csv

DEGREE_NODES = _read("simdata_in.csv")

# SIRS runs on 1,000 nodes in two groups of 500, 10 runs of 1,000 days,
# waning immunity 0.011 a day and mean partnership duration 30 days.
# Data/practice2.csv, matched to the repository's Plots/Duration30Plot.png.
# r.num already counts both groups and is NA on day 1, when nobody has
# recovered.


def _sirs():
    rows = _read("practice2.csv")
    sims = sorted({int(r["sim"]) for r in rows})
    days = sorted({int(r["time"]) for r in rows})
    out = {k: np.zeros((len(sims), len(days))) for k in "SIR"}
    for r in rows:
        i, j = int(r["sim"]) - 1, int(r["time"]) - 1
        out["S"][i, j] = float(r["s.num"]) + float(r["s.num.g2"])
        out["I"][i, j] = float(r["i.num"]) + float(r["i.num.g2"])
        out["R"][i, j] = float(r["r.num"].replace("NA", "0"))
    return np.array(days), out


SIRS_DAYS, SIRS = _sirs()

# One colour per compartment. Infected is the series the page talks about.

COMPARTMENTS = {
    "light": {"S": "#545a66", "R": "#a5692a"},
    "dark": {"S": "#a9b0bd", "R": "#dba56c"},
}

TITLES = {
    "risk-long-term": (
        "Long-term epidemics by mean degree and partnership duration"
    ),
    "risk-short-term": (
        "Short-term epidemics by mean degree and partnership duration"
    ),
    "population-size": "Long-term epidemics by mean degree and network size",
    "sirs-waves": "SIRS compartments over 1,000 days, mean of 10 runs",
}

# Japanese for the labels above and in the figures below.

JAPANESE = {
    "Long-term epidemics by mean degree and partnership duration": "長期の流行（平均次数と継続期間別）",
    "Short-term epidemics by mean degree and partnership duration": "短期の流行（平均次数と継続期間別）",
    "Long-term epidemics by mean degree and network size": "長期の流行（平均次数とネットワークの大きさ別）",
    "SIRS compartments over 1,000 days, mean of 10 runs": "SIRSの各区分の1,000日間の推移（10回の平均）",
    "Mean partnership duration (days)": "接触関係の平均継続期間（日）",
    "Mean degree": "平均次数",
    "Number of nodes": "ノード数",
    "Share of runs": "実行の割合",
    "Susceptible": "感受性者",
    "Infected": "感染者",
    "Recovered": "回復者",
    "Day": "日数",
    "People, of 1,000": "人数（1,000人中）",
}

tr = translator(JAPANESE)


def _finish(fig, ax, t, name, grid=True):
    """Title the plot, keep gridlines on the value axis only, and fit
    everything to the figure with an even margin on every side."""
    ax.grid(axis="x", visible=False)
    if not grid:
        ax.grid(visible=False)
    ax.set_title(
        tr(TITLES[name]),
        fontsize=12.5,
        fontweight="semibold",
        color=t["ink"],
        pad=14,
    )
    fig.tight_layout(pad=0.6)
    return fig


def _cmap(t):
    """A single-hue scale from a tint of the panel colour to the accent."""
    bg, accent = np.array(to_rgb(t["bg"])), np.array(to_rgb(t["accent"]))
    start = bg + 0.1 * (accent - bg)
    return LinearSegmentedColormap.from_list("share", [start, accent])


def _heatmap(t, rows, x, y, z, name, xlabel, ylabel):
    """Share of runs per parameter pair, one cell per pair."""
    xs, ys, grid = _grid(rows, x, y, z)
    dx, dy = xs[1] - xs[0], ys[1] - ys[0]
    xe = np.append(xs - dx / 2, xs[-1] + dx / 2)
    ye = np.append(ys - dy / 2, ys[-1] + dy / 2)
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    mesh = ax.pcolormesh(
        xe, ye, grid, cmap=_cmap(t), vmin=0, vmax=1, edgecolors="face", lw=0.3
    )
    ax.set_xlim(xe[0], xe[-1])
    ax.set_ylim(ye[0], ye[-1])
    ax.set_xticks(xs[::2] if len(xs) > 10 else xs)
    ax.set_yticks(ys[::2] if len(ys) > 10 else ys)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}")
    ax.set_xlabel(tr(xlabel))
    ax.set_ylabel(tr(ylabel))
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    bar = fig.colorbar(mesh, ax=ax, fraction=0.05, pad=0.03, aspect=22)
    bar.outline.set_visible(False)
    bar.set_ticks([0, 0.25, 0.5, 0.75, 1])
    bar.ax.yaxis.set_major_formatter(lambda v, _: percent(v * 100))
    bar.ax.tick_params(length=0)
    bar.set_label(tr("Share of runs"), color=t["muted"])
    return _finish(fig, ax, t, name, grid=False)


def risk_long_term(t):
    return _heatmap(
        t,
        DEGREE_DURATION,
        "meanduration",
        "meandeg",
        "proportion",
        "risk-long-term",
        "Mean partnership duration (days)",
        "Mean degree",
    )


def risk_short_term(t):
    return _heatmap(
        t,
        DEGREE_DURATION,
        "meanduration",
        "meandeg",
        "shortprop",
        "risk-short-term",
        "Mean partnership duration (days)",
        "Mean degree",
    )


def population_size(t):
    return _heatmap(
        t,
        DEGREE_NODES,
        "meandeg",
        "nodes",
        "proportion",
        "population-size",
        "Mean degree",
        "Number of nodes",
    )


def sirs_waves(t):
    """Mean count in each compartment, with the 10th to 90th percentile
    across runs as a band."""
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    mode = "light" if t["ink"] == INKS["light"]["ink"] else "dark"
    colours = {**COMPARTMENTS[mode]}
    colours["I"] = t["accent"]
    names = {"S": "Susceptible", "I": "Infected", "R": "Recovered"}
    for k in "SRI":
        runs = SIRS[k]
        lo, hi = np.percentile(runs, [10, 90], axis=0)
        mean = runs.mean(axis=0)
        c = colours[k]
        ax.fill_between(SIRS_DAYS, lo, hi, color=c, alpha=0.16, lw=0)
        ax.plot(SIRS_DAYS, mean, color=c, lw=1.6 if k == "I" else 1.3)
        ax.text(
            SIRS_DAYS[-1] + 12,
            mean[-1],
            tr(names[k]),
            va="center",
            fontsize=9.5,
            color=c,
            fontweight="semibold" if k == "I" else "normal",
        )
    ax.set_xlim(0, 1000)
    ax.set_ylim(0, 1000)
    ax.set_xticks(range(0, 1001, 200))
    ax.set_yticks(range(0, 1001, 250))
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    ax.set_xlabel(tr("Day"))
    ax.set_ylabel(tr("People, of 1,000"))
    return _finish(fig, ax, t, "sirs-waves")


if __name__ == "__main__":
    render(
        {
            "risk-long-term": risk_long_term,
            "risk-short-term": risk_short_term,
            "population-size": population_size,
            "sirs-waves": sirs_waves,
        },
        BODY,
        surface="card",
    )
