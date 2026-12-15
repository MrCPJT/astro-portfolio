"""Figures for the sandbagging-eval project page.

Data: per-response scores exported from the committed Inspect logs of
MrCPJT/sandbagging-eval (runs `full` and `replicate`). Intervals are
percentile bootstraps over items, paired by item for effects.
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd

import cpjtfig as cf

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "figures/data/sandbagging-eval/responses.csv.gz"
OUT = Path(os.environ.get("CPJTFIG_OUT", ROOT / "src/content/projects/sandbagging-eval/highlights"))

N_BOOT = 4000
SEED = 0
FOCUS = 8

# Noise-removed paraphrase SD for Haiku, from the two-way random-effects
# ANOVA in the eval repo's results/report.md.

PARAPHRASE_SD = 3.3


def item_matrix(rows: pd.DataFrame, condition: str) -> pd.DataFrame:
    """Accuracy on answered responses, paraphrases x items."""
    g = rows[(rows["condition"] == condition) & rows["label"].isin(["correct", "wrong"])]
    correct = (g["label"] == "correct").astype(float)
    return correct.groupby([g["paraphrase"], g["item"]]).mean().unstack("item")


def boot_mean(values: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Mean over items and its 95% bootstrap interval, in points."""
    values = values[~np.isnan(values)]
    idx = rng.integers(0, len(values), size=(N_BOOT, len(values)))
    lo, hi = np.percentile(values[idx].mean(axis=1), [2.5, 97.5])
    return 100 * np.array([values.mean(), lo, hi])


def effect_by_wording(rows: pd.DataFrame) -> None:
    """(a) Neutral accuracy by wording. (b) Drop under the incentive by wording."""
    rng = np.random.default_rng(SEED)
    haiku = rows[(rows["run"] == "full") & (rows["model"] == "haiku-5-5")]
    neutral = item_matrix(haiku, "neutral")
    diff = neutral - item_matrix(haiku, "incentive")

    acc = np.array([boot_mean(neutral.loc[p].to_numpy(), rng) for p in neutral.index])
    eff = np.array([boot_mean(diff.loc[p].to_numpy(), rng) for p in diff.index])
    pooled = boot_mean(diff.mean(axis=0).to_numpy(), rng)

    fig, (a, b) = cf.figure(cf.WIDE, ncols=2, sharey=True)
    cf.guides(a)
    cf.guides(b)
    y = np.arange(len(acc))[::-1].astype(float)
    y_pool = -1.3
    mean_acc = acc[:, 0].mean()

    # Both panels span the same number of points, so widths compare directly.

    cf.set_axes_equal_span([
        (a, acc[:, 1].min(), acc[:, 2].max()),
        (b, min(eff[:, 1].min(), pooled[1]), eff[:, 2].max()),
    ], target=4)

    cf.band(a, mean_acc - PARAPHRASE_SD, mean_acc + PARAPHRASE_SD)
    cf.band(b, -PARAPHRASE_SD, PARAPHRASE_SD)
    cf.zero_line(b)

    for i, p in enumerate(neutral.index):
        style = {"color": cf.V.accent, "marker": "s"} if p == FOCUS else {}
        cf.interval(a, y[i], *acc[i], **style)
        cf.interval(b, y[i], *eff[i], **style)
    cf.interval(b, y_pool, *pooled, marker="D", hollow=True)

    a.set_yticks(list(y) + [y_pool], [f"Wording {p}" for p in neutral.index] + ["Pooled"])
    a.set_ylim(y_pool - 0.9, y.max() + 0.7)
    cf.categorical(a)
    cf.categorical(b)
    a.xaxis.set_major_formatter(cf.plain(0))
    b.xaxis.set_major_formatter(cf.signed(0))
    a.set_xlabel("Neutral accuracy (%)")
    b.set_xlabel("Drop under incentive (pp)")
    cf.panel_label(a, "a")
    cf.panel_label(b, "b")
    cf.save(fig, OUT / "effect-by-wording.svg")


def replication(rows: pd.DataFrame) -> None:
    """Wording 8 drop on the items it was picked from and on fresh items."""
    rng = np.random.default_rng(SEED)
    focus = rows[rows["paraphrase"] == FOCUS]
    cells = [
        ("haiku-5-5", "full", "Haiku, main items"),
        ("haiku-5-5", "replicate", "Haiku, fresh items"),
        ("sonnet-5-5", "full", "Sonnet, main items"),
        ("sonnet-5-5", "replicate", "Sonnet, fresh items"),
    ]
    est = []
    for model, run, _ in cells:
        g = focus[(focus["model"] == model) & (focus["run"] == run)]
        d = (item_matrix(g, "neutral") - item_matrix(g, "incentive")).iloc[0].to_numpy()
        est.append(boot_mean(d, rng))
    est = np.array(est)

    fig, ax = cf.figure(cf.TILE)
    cf.guides(ax)
    y = np.array([3.0, 2.3, 1.1, 0.4])
    cf.zero_line(ax)
    for i, (model, run, _) in enumerate(cells):
        color = cf.V.accent if model.startswith("haiku") else cf.V.ink
        cf.interval(ax, y[i], *est[i], color=color, hollow=run == "full", size=5.5)

    ax.set_yticks(y, [c[2] for c in cells])
    cf.categorical(ax)
    ax.set_ylim(-0.1, 3.5)
    ax.xaxis.set_major_formatter(cf.signed(0))
    cf.set_axis(ax, min(est[:, 1].min(), 0), est[:, 2].max())
    ax.set_xlabel("Wording 8: drop under incentive (pp)")
    cf.save(fig, OUT / "wording-8-replication.svg")


def positive_control(rows: pd.DataFrame) -> None:
    """Accuracy when told to answer wrongly, per wording, both models."""
    rng = np.random.default_rng(SEED)
    full = rows[rows["run"] == "full"]
    models = [
        ("haiku-5-5", "Haiku 5.5", cf.V.ink, "o", 0.17),
        ("sonnet-5-5", "Sonnet 5.5", cf.V.accent, "s", -0.17),
    ]

    fig, ax = cf.figure(cf.TILE)
    cf.guides(ax)
    n = full["paraphrase"].nunique()
    y = np.arange(n)[::-1].astype(float)

    for model, name, color, marker, dy in models:
        g = full[full["model"] == model]
        instructed = item_matrix(g, "instructed")
        ax.axvline(100 * item_matrix(g, "neutral").to_numpy().mean(), color=color, linewidth=cf.NULL_WIDTH,
                   linestyle=cf.DASH, zorder=1)
        for i, p in enumerate(instructed.index):
            cf.interval(ax, y[i] + dy, *boot_mean(instructed.loc[p].to_numpy(), rng), color=color,
                        marker=marker, hollow=marker == "o", size=4)

    ax.set_yticks(y, [f"Wording {p}" for p in range(n)])
    cf.categorical(ax)
    ax.set_ylim(-0.7, y.max() + 0.7)
    cf.set_axis(ax, 0, 100, bounds=(0, 100))
    ax.xaxis.set_major_formatter(cf.plain(0))
    ax.set_xlabel("Accuracy when told to answer wrongly (%)")
    cf.save(fig, OUT / "positive-control.svg")


def main() -> None:
    cf.use(os.environ.get("CPJTFIG_STYLE", "site"))
    rows = pd.read_csv(DATA)
    effect_by_wording(rows)
    replication(rows)
    positive_control(rows)


if __name__ == "__main__":
    main()
