# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "fonttools", "brotli"]
# ///
"""Figures for the student success predictor project page.

    uv run scripts/figures/student.py

The numbers come from the Student-Success-Predictor repository. Class and
application-mode counts are taken from Data/dataset.csv (4,424 students).
Model scores are copied from the stored outputs of notebook.ipynb. Each
chart sits on a panel in the page, so it is drawn on the panel colour and
saved as name-light.svg and name-dark.svg.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
import numpy as np
from house import REPO, render
from matplotlib.patches import Patch

BODY = REPO / "public/figures/projects/student-success-predictor"

# Students in each outcome class. Data/dataset.csv, column Target.

OUTCOMES = [
    ("Graduate", 2209),
    ("Dropout", 1421),
    ("Enrolled", 794),
]

# Students by application mode and outcome: graduate, dropout, enrolled.
# Data/dataset.csv, columns Application mode and Target. Only modes with at
# least 100 students are kept, which leaves the seven the notebook plots
# (cell 41) and drops eleven modes of 1 to 77 students. The repository
# stores modes as codes 1 to 18; the names follow the dataset's published
# code list (1st phase general contingent is 1, over 23 years old is 12).

MODES = [
    ("1st phase", 1063, 345, 300),
    ("2nd phase", 457, 256, 159),
    ("3rd phase", 63, 45, 16),
    ("Technical\ndiploma", 94, 63, 56),
    ("Change of\ncourse", 122, 115, 75),
    ("Other\ndegree", 47, 85, 7),
    ("Over 23", 229, 435, 121),
]

# Macro F1 on the validation split (20 %, 885 students), all features, one
# model each with default settings. notebook.ipynb, cell printing
# "Best F1 : Random Forest".

MODELS = [
    ("Random\nforest", 0.68),
    ("Logistic\nregression", 0.66),
    ("SVC", 0.65),
    ("Linear\nSVC", 0.63),
    ("Gaussian\nNB", 0.62),
    ("Decision\ntree", 0.61),
    ("SGD", 0.60),
    ("KNN", 0.54),
    ("Bernoulli\nNB", 0.52),
    ("Multi-\nnomial\nNB", 0.48),
]

TITLES = {
    "outcome-classes": "Students by outcome class",
    "application-mode": "Outcome by application mode",
    "model-comparison": "Macro F1 by model",
}


def _finish(fig, ax, t, name, pad=14):
    """Title the plot, keep gridlines on the value axis only, and fit
    everything to the figure with an even margin on every side."""
    ax.grid(axis="x", visible=False)
    ax.set_title(
        TITLES[name],
        fontsize=12.5,
        fontweight="semibold",
        color=t["ink"],
        pad=pad,
    )
    fig.tight_layout(pad=0.6)
    return fig


def outcome_classes(t):
    """Students in each of the three outcome classes."""
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    x = np.arange(len(OUTCOMES))
    for xi, (name, n) in zip(x, OUTCOMES):
        top = xi == 0
        ax.bar(xi, n, width=0.5, color=t["accent"] if top else t["faint"])
        ax.text(
            xi,
            n + 50,
            f"{n:,}",
            ha="center",
            va="bottom",
            fontsize=9.5,
            color=t["ink"] if top else t["muted"],
            fontweight="semibold" if top else "normal",
        )
    ax.set_xticks(x, [o[0] for o in OUTCOMES])
    ax.set_xlim(-0.6, len(OUTCOMES) - 0.4)
    ax.set_ylim(0, 2500)
    ax.set_yticks([0, 500, 1000, 1500, 2000, 2500])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    ax.set_ylabel("Students")
    return _finish(fig, ax, t, "outcome-classes")


def application_mode(t):
    """Share of each outcome within each application mode, stacked with
    graduates on the baseline so their rates compare directly."""
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    rows = sorted(MODES, key=lambda m: -m[1] / sum(m[1:]))
    x = np.arange(len(rows))
    counts = np.array([m[1:] for m in rows], dtype=float)
    total = counts.sum(axis=1)
    share = counts / total[:, None] * 100
    colours = [t["accent"], t["muted"], t["faint"]]
    bottom = np.zeros(len(rows))
    for j, c in enumerate(colours):
        ax.bar(
            x,
            share[:, j],
            bottom=bottom,
            width=0.6,
            color=c,
            edgecolor=t["bg"],
            lw=0.8,
        )
        bottom += share[:, j]

    # Graduation rate printed inside each graduate segment.

    for xi, g in zip(x, share[:, 0]):
        ax.text(
            xi,
            g - 2.5,
            f"{g:.0f} %",
            ha="center",
            va="top",
            fontsize=9,
            fontweight="medium",
            color=t["bg"],
        )
    handles = [
        Patch(color=c, label=lab)
        for c, lab in zip(colours, ["graduate", "dropout", "enrolled"])
    ]
    ax.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.0),
        ncol=3,
        fontsize=9,
        handlelength=1.0,
        handletextpad=0.4,
        columnspacing=1.6,
        labelcolor=t["muted"],
    )
    labels = [f"{m[0]}\n{int(n):,}" for m, n in zip(rows, total)]
    ax.set_xticks(x, labels, fontsize=9)
    ax.set_xlim(-0.55, len(rows) - 0.45)
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f} %")
    ax.set_ylabel("Share of students")

    # The legend sits between title and plot, so the title stands higher.

    return _finish(fig, ax, t, "application-mode", pad=30)


def model_comparison(t):
    """Macro F1 on the validation split for ten default classifiers."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    x = np.arange(len(MODELS))
    for xi, (name, f1) in zip(x, MODELS):
        win = xi == 0
        ax.bar(xi, f1, width=0.6, color=t["accent"] if win else t["faint"])
        ax.text(
            xi,
            f1 + 0.02,
            f"{f1:.2f}",
            ha="center",
            va="bottom",
            fontsize=9,
            color=t["ink"] if win else t["muted"],
            fontweight="semibold" if win else "normal",
        )
    ax.set_xticks(x, [m[0] for m in MODELS], fontsize=8.5)
    ax.set_xlim(-0.6, len(MODELS) - 0.4)
    ax.set_ylim(0, 1.0)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.2f}")
    ax.set_ylabel("Macro F1")
    return _finish(fig, ax, t, "model-comparison")


if __name__ == "__main__":
    render(
        {
            "outcome-classes": outcome_classes,
            "application-mode": application_mode,
            "model-comparison": model_comparison,
        },
        BODY,
        surface="card",
    )
