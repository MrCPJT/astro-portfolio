"""Figures for the microbial-interactions project page.

Data: plate counts from the six-replicate S. aureus / P. aeruginosa experiment
in MrCPJT/Mathematically-Modelling-Microbial-Interactions. Means and 95%
t-intervals are taken on log10 counts, so the line is a geometric mean.
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import cpjtfig as cf

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "figures/data/mathematically-modelling-microbial-interactions/counts.csv"
OUT = ROOT / "src/content/projects/mathematically-modelling-microbial-interactions/highlights"

SPECIES = (("S. aureus", cf.V.ink, "o", True), ("P. aeruginosa", cf.V.accent, "s", False))


def summary(g: pd.DataFrame) -> pd.DataFrame:
    """Geometric mean and 95% t-interval per hour. Zero counts sit below detection and are dropped."""
    logs = np.log10(g.loc[g["count"] > 0, "count"])
    hours = g.loc[g["count"] > 0, "hour"]
    out = []
    for h, v in logs.groupby(hours):
        half = stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else 0.0
        out.append((h, v.mean(), v.mean() - half, v.mean() + half))
    return pd.DataFrame(out, columns=["hour", "mean", "lo", "hi"]).set_index("hour")


def growth(rows: pd.DataFrame) -> None:
    """(a) Each species alone. (b) Together."""
    fig, (a, b) = cf.figure(cf.WIDE, ncols=2, sharey=True)
    for ax, culture, letter in ((a, "mono", "a"), (b, "co", "b")):
        cf.guides(ax, "y")
        for name, color, marker, hollow in SPECIES:
            g = rows[(rows["species"] == name) & (rows["culture"] == culture)]
            s = summary(g)
            ax.plot(g["hour"], g["count"].where(g["count"] > 0), linestyle="", marker=".", markersize=2.5,
                    color=color, alpha=0.35, zorder=2)
            cf.ribbon(ax, s.index, 10 ** s["lo"], 10 ** s["hi"], color=color)
            ax.plot(s.index, 10 ** s["mean"], color=color, marker=marker,
                    markerfacecolor=cf.V.paper if hollow else color, clip_on=False, zorder=3)
        cf.set_axis(ax, 0, 13, pad=0, step=2)
        ax.set_xlim(0, 14)
        ax.set_xlabel("Time (h)")
        cf.panel_label(ax, letter)
    positive = rows.loc[rows["count"] > 0, "count"]
    cf.set_log_axis(a, positive.min(), positive.max(), axis="y")
    a.set_ylabel("Bacteria per ml")
    cf.save(fig, OUT / "co-culture-data.svg")


def main() -> None:
    cf.use(os.environ.get("CPJTFIG_STYLE", "site"))
    growth(pd.read_csv(DATA))


if __name__ == "__main__":
    main()
