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
MODES = ROOT / "figures/data/student-success-predictor/application_mode.csv"
OUT = ROOT / "src/content/projects/student-success-predictor/highlights"

# Encoded labels in train.csv and val.csv.

CLASSES = {0: "Dropout", 2: "Enrolled", 1: "Graduate"}

# The dataset numbers application modes 1-18 in the order of the UCI source codes.

MODE_NAMES = {
    1: "1st phase, general",
    4: "Holds another degree",
    8: "2nd phase, general",
    9: "3rd phase, general",
    12: "Over 23",
    13: "Transfer",
    14: "Change of course",
    15: "Technological diploma",
    16: "Change of institution",
}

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


def application_mode(rows: pd.DataFrame) -> None:
    """Graduation rate by application mode, for modes with at least 50 students."""
    rows = rows[rows["Application mode"].isin(MODE_NAMES)]
    g = rows.groupby("Application mode")["Target"]
    n = g.size()
    k = g.apply(lambda t: (t == "Graduate").sum())
    rate = (k / n).sort_values()
    lo, hi = cf.wilson(k[rate.index], n[rate.index])
    overall = (rows["Target"] == "Graduate").mean()

    fig, ax = cf.figure(cf.TILE)
    cf.guides(ax)
    y = np.arange(len(rate)).astype(float)
    ax.axvline(100 * overall, color=cf.V.muted, linewidth=cf.NULL_WIDTH, linestyle=cf.DASH, zorder=1)
    for i, mode in enumerate(rate.index):
        cf.interval(ax, y[i], 100 * rate[mode], 100 * lo[i], 100 * hi[i])
    ax.set_yticks(y, [f"{MODE_NAMES[m]} ({n[m]:,})" for m in rate.index])
    ax.set_ylim(-0.7, y[-1] + 0.7)
    cf.categorical(ax)
    cf.set_axis(ax, 100 * lo.min(), 100 * hi.max(), bounds=(0, 100))
    ax.set_xlabel("Graduation rate (%)")
    cf.save(fig, OUT / "application-mode.svg")


def confusion(preds: pd.DataFrame) -> None:
    """Row-normalised confusion matrix for the selected model."""
    import matplotlib.colors

    order = list(CLASSES)
    m = pd.crosstab(preds["target"], preds[REFERENCE], normalize="index").loc[order, order].to_numpy()

    fig, ax = cf.figure((4.4, 3.8))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("ink", [cf.V.paper, cf.V.ink])
    ax.imshow(m, cmap=cmap, vmin=0, vmax=1.1)
    for i in range(3):
        for j in range(3):
            ax.text(j, i, f"{100 * m[i, j]:.0f}%", ha="center", va="center",
                    color=cf.V.paper if m[i, j] > 0.55 else cf.V.ink)
    labels = list(CLASSES.values())
    ax.set_xticks(range(3), labels)
    ax.set_yticks(range(3), labels)
    ax.tick_params(which="both", length=0, labelcolor=cf.V.ink)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    cf.save(fig, OUT / "confusion-matrix.svg")


def main() -> None:
    cf.use(os.environ.get("CPJTFIG_STYLE", "site"))
    preds = pd.read_csv(DATA)
    model_comparison(preds)
    confusion(preds)
    application_mode(pd.read_csv(MODES))


if __name__ == "__main__":
    main()
