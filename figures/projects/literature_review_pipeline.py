"""Figures for the literature-review-pipeline project page.

Data: figures/data/literature-review-pipeline, transcribed from the earlier
page figures (see README there).
"""

from pathlib import Path

import numpy as np
import pandas as pd

import cpjtfig as cf

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "figures/data/literature-review-pipeline"
OUT = ROOT / "src/content/projects/literature-review-pipeline/highlights"


def key_papers() -> None:
    """Where each of the 67 key papers left the pipeline, in pipeline order."""
    rows = pd.read_csv(DATA / "key_papers.csv")
    y = np.arange(len(rows))[::-1].astype(float)

    fig, ax = cf.figure(cf.TILE)
    cf.guides(ax)
    colors = [cf.V.ink] * (len(rows) - 1) + [cf.V.accent]
    ax.barh(y, rows["papers"], height=0.56, color=colors, zorder=2)
    ax.set_yticks(y, rows["stage"])
    ax.set_ylim(-0.6, y[0] + 0.6)
    cf.categorical(ax)
    cf.set_axis(ax, 0, rows["papers"].max(), bounds=(0, 100))
    ax.set_xlabel("Key papers")
    cf.save(fig, OUT / "key-papers.svg")


def batch_size() -> None:
    """Change in expert includes excluded a pass, against 15 abstracts a call."""
    rows = pd.read_csv(DATA / "batch_size.csv")
    y = np.arange(len(rows))[::-1].astype(float)

    fig, ax = cf.figure(cf.TILE)
    cf.guides(ax)
    cf.zero_line(ax)
    for row, r in zip(y, rows.itertuples()):
        above = r.lo > 0
        cf.interval(ax, row, r.change, r.lo, r.hi,
                    color=cf.V.accent if above else cf.V.ink,
                    marker="s" if above else "o")
    labels = [f"{b} a call" if b != 15 else "15 a call, repeat" for b in rows["batch"]]
    ax.set_yticks(y, labels)
    ax.set_ylim(-0.7, y[0] + 0.7)
    cf.categorical(ax)
    cf.set_axis(ax, rows["lo"].min(), rows["hi"].max(), target=5)
    ax.set_xlabel("Change in expert includes excluded a pass")
    ax.xaxis.set_major_formatter(cf.signed(0))
    cf.save(fig, OUT / "batch-size.svg")


def main() -> None:
    cf.use()
    key_papers()
    batch_size()


if __name__ == "__main__":
    main()
