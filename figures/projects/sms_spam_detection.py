"""Figures for the sms-spam-detection project page.

Data: message lengths and validation-set predictions from
sms_spam_detection_prepare.py. Intervals are percentile bootstraps over the
1,115 validation messages, paired across models for differences.
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

import cpjtfig as cf

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "figures/data/sms-spam-detection"
OUT = ROOT / "src/content/projects/sms-spam-detection/highlights"

N_BOOT = 2000
SEED = 0
REFERENCE = "SGD"
LENGTH_CAP = 300


def message_length(rows: pd.DataFrame) -> None:
    """Share of each class's messages by length. Ham messages over the cap fall off the axis."""
    fig, ax = cf.figure(cf.TILE)
    cf.guides(ax, "y")
    bins = np.arange(0, LENGTH_CAP + 1, 10)
    tops = []
    for target, color, dashed in ((0, cf.V.ink, True), (1, cf.V.accent, False)):
        chars = rows.loc[rows["target"] == target, "chars"]
        share = 100 * np.histogram(chars, bins)[0] / len(chars)
        tops.append(share.max())
        ax.stairs(share, bins, color=color, linewidth=cf.CURVE_WIDTH, linestyle=cf.DASH if dashed else "-")
    cf.set_axis(ax, 0, LENGTH_CAP, pad=0)
    cf.set_axis(ax, 0, max(tops), axis="y", bounds=(0, 100))
    ax.set_xlabel("Message length (characters)")
    ax.set_ylabel("Share of messages (%)")
    cf.save(fig, OUT / "message-length.svg")


def model_comparison(preds: pd.DataFrame) -> None:
    """Spam-class F1 per model, and its paired difference from SGD."""
    rng = np.random.default_rng(SEED)
    y = preds["target"].to_numpy()
    models = [c for c in preds.columns if c != "target"]
    P = preds[models].to_numpy()

    point = np.array([f1_score(y, P[:, j]) for j in range(len(models))])
    idx = rng.integers(0, len(y), size=(N_BOOT, len(y)))
    boot = np.array([[f1_score(y[i], P[i, j]) for j in range(len(models))] for i in idx])
    ref = models.index(REFERENCE)
    f1_ci = np.percentile(boot, [2.5, 97.5], axis=0)
    diff_ci = np.percentile(boot - boot[:, [ref]], [2.5, 97.5], axis=0)

    order = np.argsort(point)
    y_pos = np.arange(len(models)).astype(float)
    fig, (a, b) = cf.figure(cf.WIDE, ncols=2, sharey=True)
    cf.guides(a)
    cf.guides(b)
    cf.zero_line(b)
    for row, j in zip(y_pos, order):
        if j == ref:
            cf.interval(a, row, point[j], *f1_ci[:, j], color=cf.V.accent, marker="s")
            continue

        # Hollow markers: the gap's interval includes zero.

        tied = diff_ci[0, j] <= 0 <= diff_ci[1, j]
        cf.interval(a, row, point[j], *f1_ci[:, j], hollow=tied)
        cf.interval(b, row, point[j] - point[ref], *diff_ci[:, j], hollow=tied)

    others = [j for j in range(len(models)) if j != ref]
    a.set_yticks(y_pos, [models[j] for j in order])
    a.set_ylim(-0.7, y_pos[-1] + 0.7)
    cf.categorical(a)
    cf.categorical(b)
    cf.set_axis(a, f1_ci[0].min(), min(f1_ci[1].max(), 1), target=4, bounds=(0, 1))
    cf.set_axis(b, diff_ci[0, others].min(), max(diff_ci[1, others].max(), 0), target=4)
    a.xaxis.set_major_formatter(cf.plain(2))
    b.xaxis.set_major_formatter(cf.signed(2))
    a.set_xlabel(r"Spam-class $F_1$")
    b.set_xlabel(f"Difference from {REFERENCE}")
    cf.panel_label(a, "a")
    cf.panel_label(b, "b")
    cf.save(fig, OUT / "model-comparison.svg")


def main() -> None:
    cf.use(os.environ.get("CPJTFIG_STYLE", "site"))
    message_length(pd.read_csv(DATA / "lengths.csv"))
    model_comparison(pd.read_csv(DATA / "val_predictions.csv"))


if __name__ == "__main__":
    main()
