"""Figures for the student-success-predictor project page.

Data: validation-set predictions from student_success_predictor_prepare.py.
Intervals are percentile bootstraps over the 885 validation students,
paired across models for differences.
"""

import os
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

    a.set_yticks(y_pos, [models[j] for j in order])
    a.set_ylim(-0.7, y_pos[-1] + 0.7)
    cf.categorical(a)
    cf.categorical(b)
    cf.set_axis(a, f1_ci[0].min(), f1_ci[1].max(), target=4)
    others = [j for j in range(len(models)) if j != ref]
    cf.set_axis(b, diff_ci[0, others].min(), max(diff_ci[1, others].max(), 0), target=4)
    a.set_xlabel("Macro F1")
    b.set_xlabel(f"Difference from {REFERENCE.lower()}")
    a.xaxis.set_major_formatter(cf.plain(1))
    b.xaxis.set_major_formatter(cf.signed(1))
    cf.panel_label(a, "a")
    cf.panel_label(b, "b")
    cf.save(fig, OUT / "model-comparison.svg")


def main() -> None:
    cf.use(os.environ.get("CPJTFIG_STYLE", "site"))
    model_comparison(pd.read_csv(DATA))


if __name__ == "__main__":
    main()
