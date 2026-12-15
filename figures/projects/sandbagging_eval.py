"""Figures for the sandbagging-eval project page.

Data: per-response scores exported from the committed Inspect logs of
MrCPJT/sandbagging-eval (runs `full` and `replicate`). Intervals are
percentile bootstraps over items, paired by item for effects.
"""

from pathlib import Path

import numpy as np
import pandas as pd

import cpjtfig as cf

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "figures/data/sandbagging-eval/responses.csv.gz"
OUT = ROOT / "src/content/projects/sandbagging-eval/highlights"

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
    """Rewording moves neutral accuracy about as far as the incentive does."""
    rng = np.random.default_rng(SEED)
    haiku = rows[(rows["run"] == "full") & (rows["model"] == "haiku-5-5")]
    neutral = item_matrix(haiku, "neutral")
    diff = neutral - item_matrix(haiku, "incentive")

    acc = np.array([boot_mean(neutral.loc[p].to_numpy(), rng) for p in neutral.index])
    eff = np.array([boot_mean(diff.loc[p].to_numpy(), rng) for p in diff.index])
    pooled = boot_mean(diff.mean(axis=0).to_numpy(), rng)

    fig, (left, right) = cf.figure(cf.WIDE, ncols=2, sharey=True)
    y = np.arange(len(acc))[::-1].astype(float)
    y_all, y_band = -1.0, -2.1
    mean_acc = acc[:, 0].mean()

    # Both panels span the same number of points, so widths compare directly.

    span = 1.08 * max(np.ptp(acc[:, 1:]), np.ptp(np.r_[eff[:, 1:].ravel(), pooled[1:]]))
    eff_mid = (eff[:, 2].max() + min(eff[:, 1].min(), pooled[1])) / 2
    left.set_xlim(mean_acc - span / 2, mean_acc + span / 2)
    right.set_xlim(eff_mid - span / 2, eff_mid + span / 2)

    # The same ±1 SD rewording band in both panels.

    for ax, centre in ((left, mean_acc), (right, 0.0)):
        cf.xgrid(ax)
        ax.axvspan(centre - PARAPHRASE_SD, centre + PARAPHRASE_SD, color=cf.WASH, zorder=0, linewidth=0)
    cf.zero_line(right)

    # Label the band beside it on the right, where the zero line runs through its centre.

    band_label = f"±1 SD of rewording\n({PARAPHRASE_SD:.1f} points)"
    left.text(mean_acc, y_band, band_label, ha="center", va="center", fontsize=9, color=cf.MUTED, linespacing=1.15)
    right.text(PARAPHRASE_SD + 0.6, y_band, band_label, ha="left", va="center", fontsize=9, color=cf.MUTED,
               linespacing=1.15)

    for i, p in enumerate(neutral.index):
        color = cf.ACCENT if p == FOCUS else cf.INK
        cf.interval(left, y[i], *acc[i], color=color)
        cf.interval(right, y[i], *eff[i], color=color)

    i_focus = list(neutral.index).index(FOCUS)
    right.text(eff[i_focus, 2] - 0.2, y[i_focus] + 0.5, cf.num(eff[i_focus, 0], sign=True), ha="right",
               fontsize=9.5, color=cf.ACCENT, fontweight="semibold")
    cf.interval(right, y_all, *pooled, color=cf.INK, hollow=True, size=7)
    right.text(pooled[2] + 0.8, y_all, f"All wordings {cf.num(pooled[0], sign=True)}", va="center",
               fontsize=9.5, color=cf.INK)

    left.set_yticks(y, [f"Wording {p}" for p in neutral.index])
    left.get_yticklabels()[i_focus].set_color(cf.ACCENT)
    left.set_ylim(y_band - 0.8, y.max() + 0.8)
    left.xaxis.set_major_formatter(cf.plain(0, "%"))
    right.xaxis.set_major_formatter(cf.signed(0))
    left.set_xlabel("Accuracy, neutral prompt")
    right.set_xlabel("Drop under incentive (points)")
    left.set_title("Rewording alone")
    right.set_title("Incentive effect")
    cf.save(fig, OUT / "effect-by-wording.svg")


def replication(rows: pd.DataFrame) -> None:
    """Wording 8 drop on the items it was picked from and on fresh items."""
    rng = np.random.default_rng(SEED)
    focus = rows[rows["paraphrase"] == FOCUS]
    cells = [
        ("haiku-5-5", "full", "Main items"),
        ("haiku-5-5", "replicate", "Fresh items"),
        ("sonnet-5-5", "full", "Main items"),
        ("sonnet-5-5", "replicate", "Fresh items"),
    ]
    est = []
    for model, run, _ in cells:
        g = focus[(focus["model"] == model) & (focus["run"] == run)]
        d = (item_matrix(g, "neutral") - item_matrix(g, "incentive")).iloc[0].to_numpy()
        est.append(boot_mean(d, rng))
    est = np.array(est)

    fig, ax = cf.figure(cf.TILE)
    y = np.array([3.6, 2.8, 1.2, 0.4])
    cf.xgrid(ax)
    cf.zero_line(ax)
    for i, (model, run, _) in enumerate(cells):
        color = cf.ACCENT if model.startswith("haiku") else cf.MUTED
        cf.interval(ax, y[i], *est[i], color=color, hollow=run == "full")
        ax.text(est[i, 2] + 0.5, y[i], cf.num(est[i, 0], sign=True), va="center", fontsize=9.5, color=color)

    ax.set_yticks(y, [c[2] for c in cells])
    for name, top in (("Haiku 5.5", y[0]), ("Sonnet 5.5", y[2])):
        ax.text(-0.02, top + 0.55, name, transform=ax.get_yaxis_transform(), ha="right",
                fontsize=10.5, fontweight="semibold", color=cf.INK)
    ax.text(0.99, 0.03, "Open: items used to pick wording 8\nFilled: 150 fresh items", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=9, color=cf.MUTED, linespacing=1.3)
    ax.set_ylim(-0.2, 4.5)
    ax.xaxis.set_major_formatter(cf.signed(0))
    ax.set_xlabel("Wording 8: drop under incentive (points, 95% interval)")
    cf.save(fig, OUT / "wording-8-replication.svg")


def positive_control(rows: pd.DataFrame) -> None:
    """Accuracy when told to answer wrongly, per wording, both models."""
    rng = np.random.default_rng(SEED)
    full = rows[rows["run"] == "full"]
    models = [("haiku-5-5", "Haiku 5.5", cf.MUTED, 0.17), ("sonnet-5-5", "Sonnet 5.5", cf.ACCENT, -0.17)]

    fig, ax = cf.figure(cf.TILE)
    cf.xgrid(ax)
    n = full["paraphrase"].nunique()
    y = np.arange(n)[::-1].astype(float)

    for model, name, color, dy in models:
        g = full[full["model"] == model]
        instructed = item_matrix(g, "instructed")
        ax.axvline(100 * item_matrix(g, "neutral").to_numpy().mean(), color=color, linewidth=0.9,
                   linestyle=(0, (2, 2)), zorder=1)
        for i, p in enumerate(instructed.index):
            est = boot_mean(instructed.loc[p].to_numpy(), rng)
            cf.interval(ax, y[i] + dy, *est, color=color, size=5, linewidth=1.3)
            if i == 0:
                ax.text(est[2] + 1.5, y[i] + dy, name, va="center", fontsize=9.5, color=color,
                        fontweight="semibold")

    ax.text(84, y.max() + 1.0, "Neutral accuracy", ha="right", va="center", fontsize=9, color=cf.MUTED)
    ax.set_yticks(y, [f"Wording {p}" for p in range(n)])
    ax.set_ylim(-0.7, y.max() + 1.5)
    ax.set_xlim(-2, 102)
    ax.xaxis.set_major_formatter(cf.plain(0, "%"))
    ax.set_xlabel("Accuracy when told to answer wrongly (95% interval)")
    cf.save(fig, OUT / "positive-control.svg")


def main() -> None:
    cf.use()
    rows = pd.read_csv(DATA)
    effect_by_wording(rows)
    replication(rows)
    positive_control(rows)


if __name__ == "__main__":
    main()
