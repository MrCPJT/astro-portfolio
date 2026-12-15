"""Figures for the student-success-predictor project page.

Data: validation-set predictions from student_success_predictor_prepare.py.
Intervals are percentile bootstraps over the 885 validation students,
paired across models for differences.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

import cpjtfig as cf

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "figures/data/student-success-predictor/val_predictions.csv"
OUT = ROOT / "src/content/projects/student-success-predictor/highlights"

N_BOOT = 2000
SEED = 0
REFERENCE = "Random forest"


def macro_f1(y: np.ndarray, pred: np.ndarray) -> float:
    return f1_score(y, pred, average="macro")


def model_comparison(preds: pd.DataFrame) -> None:
    """Macro F1 per model, and its paired difference from the selected model."""
    rng = np.random.default_rng(SEED)
    y = preds["target"].to_numpy()
    models = [c for c in preds.columns if c != "target"]
    P = preds[models].to_numpy()

    point = np.array([macro_f1(y, P[:, j]) for j in range(len(models))])
    idx = rng.integers(0, len(y), size=(N_BOOT, len(y)))
    boot = np.array([[macro_f1(y[i], P[i, j]) for j in range(len(models))] for i in idx])

    ref = models.index(REFERENCE)
    diff_boot = boot - boot[:, [ref]]
    f1_ci = np.percentile(boot, [2.5, 97.5], axis=0)
    diff_ci = np.percentile(diff_boot, [2.5, 97.5], axis=0)

    order = np.argsort(point)
    y_pos = np.arange(len(models)).astype(float)

    fig, (left, right) = cf.figure(cf.WIDE, ncols=2, sharey=True)
    for ax in (left, right):
        cf.xgrid(ax)
    cf.zero_line(right)

    for row, j in zip(y_pos, order):
        # Models whose interval for the gap includes zero are not separable from the reference.

        tied = diff_ci[0, j] <= 0 <= diff_ci[1, j]
        color = cf.ACCENT if j == ref else (cf.INK if tied else cf.SUBTLE)
        cf.interval(left, row, point[j], *f1_ci[:, j], color=color)
        if j != ref:
            cf.interval(right, row, point[j] - point[ref], *diff_ci[:, j], color=color)

    top = y_pos[-1]
    right.text(0.008, top, "Reference", va="center", fontsize=9.5, color=cf.ACCENT)
    right.text(0.03, 0.97, "Dark: gap not distinguishable\nfrom zero at 95%", transform=right.transAxes,
               ha="left", va="top", fontsize=9, color=cf.MUTED, linespacing=1.2)

    left.set_yticks(y_pos, [models[j] for j in order])
    left.get_yticklabels()[-1].set_color(cf.ACCENT)
    left.set_ylim(-0.7, top + 0.7)
    left.set_xlabel("Macro F1 (95% interval)")
    right.set_xlabel(f"Difference from {REFERENCE.lower()}")
    left.set_title("Validation score")
    right.set_title("Gap to the selected model")
    left.xaxis.set_major_formatter(cf.plain(2))
    right.xaxis.set_major_formatter(cf.signed(2))
    cf.save(fig, OUT / "model-comparison.svg")


def main() -> None:
    cf.use()
    model_comparison(pd.read_csv(DATA))


if __name__ == "__main__":
    main()
