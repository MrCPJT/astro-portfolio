"""Figures for the modelling-epidemic-spread project page.

Data: the saved EpiModel sweeps from MrCPJT/Modelling-Epidemic-Spread-in-a-Dynamical-Network.
Each setting was run 10 times, so intervals are Wilson 95% intervals on the
pooled run counts.
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd

import cpjtfig as cf

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "figures/data/modelling-epidemic-spread-in-a-dynamical-network"
OUT = ROOT / "src/content/projects/modelling-epidemic-spread-in-a-dynamical-network/highlights"

OUTCOMES = (("proportion", cf.V.accent, "s", False), ("shortprop", cf.V.ink, "o", True))


def rates(rows: pd.DataFrame, by: str, outcome: str) -> pd.DataFrame:
    """Share of runs with the outcome at each value of `by`, pooled over the other parameter."""
    k = (rows[outcome] * rows["sims"]).round().groupby(rows[by]).sum()
    n = rows["sims"].groupby(rows[by]).sum()
    lo, hi = cf.wilson(k, n)
    return pd.DataFrame({"rate": 100 * k / n, "lo": 100 * lo, "hi": 100 * hi, "n": n})


def plot_series(ax, table: pd.DataFrame, color: str, marker: str, hollow: bool) -> None:
    x = table.index.to_numpy(float)
    cf.ribbon(ax, x, table["lo"], table["hi"], color=color)
    ax.plot(x, table["rate"], color=color, marker=marker, markerfacecolor=cf.V.paper if hollow else color,
            clip_on=False, zorder=3)


def risk(rows: pd.DataFrame) -> None:
    """(a) Epidemic share by mean degree. (b) By mean partnership duration."""
    fig, (a, b) = cf.figure(cf.WIDE, ncols=2, sharey=True)
    for ax, by in ((a, "meandeg"), (b, "meanduration")):
        cf.guides(ax, "y")
        for outcome, color, marker, hollow in OUTCOMES:
            plot_series(ax, rates(rows, by, outcome), color, marker, hollow)
    cf.set_axis(a, 0.5, 1.5, pad=0, step=0.25)
    cf.set_axis(b, 10, 100, pad=0, target=3)
    b.set_xlim(0, 100)
    cf.set_axis(a, 0, 100, axis="y", bounds=(0, 100), target=4)
    a.xaxis.set_major_formatter(cf.plain(2))
    a.set_xlabel("Mean degree")
    b.set_xlabel("Mean partnership duration (days)")
    a.set_ylabel("Runs with an epidemic (%)")
    cf.panel_label(a, "a")
    cf.panel_label(b, "b")
    cf.save(fig, OUT / "risk.svg")


def population_size(rows: pd.DataFrame) -> None:
    """Long-term epidemic share by mean degree for small and large networks."""
    fig, ax = cf.figure(cf.TILE)
    cf.guides(ax, "y")
    groups = ((rows["nodes"] <= 500, cf.V.ink, "o", True), (rows["nodes"] > 500, cf.V.accent, "s", False))
    for mask, color, marker, hollow in groups:
        plot_series(ax, rates(rows[mask], "meandeg", "proportion"), color, marker, hollow)
    cf.set_axis(ax, 0.5, 1.5, pad=0, step=0.25)
    cf.set_axis(ax, 0, 100, axis="y", bounds=(0, 100), target=4)
    ax.xaxis.set_major_formatter(cf.plain(2))
    ax.set_xlabel("Mean degree")
    ax.set_ylabel("Runs with a long-term epidemic (%)")
    cf.save(fig, OUT / "population-size.svg")


def main() -> None:
    cf.use(os.environ.get("CPJTFIG_STYLE", "site"))
    risk(pd.read_csv(DATA / "simdata_ij.csv"))
    population_size(pd.read_csv(DATA / "simdata_in.csv"))


if __name__ == "__main__":
    main()
