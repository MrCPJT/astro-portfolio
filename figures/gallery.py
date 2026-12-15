"""Style gallery: one figure per plot type, on synthetic data.

Usage: python figures/gallery.py
Writes figures/gallery/*.svg, which figures/STYLE.md shows.
"""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cpjtfig as cf  # noqa: E402

OUT = HERE / "gallery"
rng = np.random.default_rng(7)


def forest() -> None:
    """Effect per condition with a pooled estimate."""
    names = ["Baseline", "Paraphrase A", "Paraphrase B", "Paraphrase C", "Paraphrase D", "Paraphrase E"]
    est = np.array([0.4, -1.2, 2.1, 0.8, 7.9, -0.5])
    half = np.array([2.2, 2.6, 2.4, 2.0, 2.9, 2.3])

    fig, ax = cf.figure(cf.TILE)
    y = np.arange(len(names))[::-1].astype(float)
    cf.band(ax, -2.5, 2.5)
    cf.zero_line(ax)
    for i, (e, h) in enumerate(zip(est, half)):
        style = {"color": cf.V.accent, "marker": "s"} if i == 4 else {}
        cf.interval(ax, y[i], e, e - h, e + h, **style)
    cf.interval(ax, -1.2, 1.1, 0.0, 2.2, marker="D", hollow=True)
    ax.set_yticks(list(y) + [-1.2], names + ["Pooled"])
    ax.set_ylim(-1.9, y.max() + 0.7)
    cf.categorical(ax)
    cf.set_axis(ax, (est - half).min(), (est + half).max())
    ax.xaxis.set_major_formatter(cf.signed(0))
    ax.set_xlabel("Effect on accuracy (pp)")
    cf.save(fig, OUT / "forest.svg")


def scaling() -> None:
    """Two series against a log axis, each with a 95% band."""
    n = np.logspace(1, 4, 12)
    fig, ax = cf.figure(cf.TILE)
    lows, highs = [], []
    for base, color, marker in ((0.55, cf.V.ink, "o"), (0.62, cf.V.accent, "s")):
        mean = base + 0.3 * (1 - np.exp(-np.log10(n) / 1.6)) + rng.normal(0, 0.004, n.size)
        se = 0.25 / np.sqrt(n) + 0.004
        cf.ribbon(ax, n, 100 * (mean - 1.96 * se), 100 * (mean + 1.96 * se), color=color)
        ax.plot(n, 100 * mean, color=color, marker=marker, markersize=4, linewidth=1.2, clip_on=False)
        lows.append(100 * (mean - 1.96 * se).min())
        highs.append(100 * (mean + 1.96 * se).max())
    cf.set_log_axis(ax, n.min(), n.max())
    cf.set_axis(ax, min(lows), max(highs), axis="y", bounds=(0, 100))
    ax.set_xlabel("Evaluation items")
    ax.set_ylabel("Accuracy (%)")
    cf.save(fig, OUT / "scaling.svg")


def calibration() -> None:
    """Reliability diagram: binned confidence against observed accuracy."""
    conf = np.linspace(0.05, 0.95, 10)
    obs = np.clip(conf - 0.12 * conf * (1 - conf) * 4 + rng.normal(0, 0.015, conf.size), 0, 1)
    n = rng.integers(80, 400, conf.size)
    se = np.sqrt(obs * (1 - obs) / n)

    fig, ax = cf.figure((4.2, 4.2))
    ax.plot([0, 1], [0, 1], color=cf.V.band, linewidth=0.9, linestyle=(0, (4, 2)), zorder=0)
    ax.errorbar(conf, obs, yerr=1.96 * se, fmt="o", markersize=4.5, color=cf.V.ink, elinewidth=1.2,
                capsize=2.6, capthick=1.2, clip_on=False)
    cf.set_axis(ax, 0, 1, bounds=(0, 1))
    cf.set_axis(ax, 0, 1, axis="y", bounds=(0, 1))
    ax.yaxis.set_minor_locator(ax.xaxis.get_minor_locator())
    ax.set_aspect("equal")
    ax.xaxis.set_major_formatter(cf.plain(1))
    ax.yaxis.set_major_formatter(cf.plain(1))
    ax.set_xlabel("Stated confidence")
    ax.set_ylabel("Observed accuracy")
    cf.save(fig, OUT / "calibration.svg")


def histogram() -> None:
    """Two distributions as outline histograms on shared bins."""
    a = rng.normal(62, 9, 2000)
    b = rng.normal(70, 7, 2000)
    fig, ax = cf.figure(cf.TILE)
    cf.set_axis(ax, min(a.min(), b.min()), max(a.max(), b.max()))
    lo, hi = ax.get_xlim()
    bins = np.arange(lo, hi + 1e-9, 2.5)
    ax.hist(a, bins=bins, histtype="step", color=cf.V.ink, linewidth=1.2)
    ax.hist(b, bins=bins, histtype="step", color=cf.V.accent, linewidth=1.2)
    counts = max(np.histogram(a, bins)[0].max(), np.histogram(b, bins)[0].max())
    cf.set_axis(ax, 0, counts, axis="y", bounds=(0, np.inf))
    ax.set_xlabel("Score")
    ax.set_ylabel("Runs")
    cf.save(fig, OUT / "histogram.svg")


def paired() -> None:
    """Per-item accuracy under two conditions, against the line of no change."""
    base = rng.beta(5, 2, 150)
    shifted = np.clip(base + rng.normal(-0.02, 0.06, base.size), 0, 1)

    fig, ax = cf.figure((4.2, 4.2))
    ax.plot([0, 1], [0, 1], color=cf.V.ink, linewidth=0.7, zorder=0)
    ax.plot(base, shifted, "o", markersize=3.2, markerfacecolor="white", markeredgecolor=cf.V.ink,
            markeredgewidth=0.9, clip_on=False)
    cf.set_axis(ax, 0, 1, bounds=(0, 1))
    cf.set_axis(ax, 0, 1, axis="y", bounds=(0, 1))
    ax.yaxis.set_minor_locator(ax.xaxis.get_minor_locator())
    ax.set_aspect("equal")
    ax.xaxis.set_major_formatter(cf.plain(1))
    ax.yaxis.set_major_formatter(cf.plain(1))
    ax.set_xlabel("Item accuracy, neutral")
    ax.set_ylabel("Item accuracy, incentive")
    cf.save(fig, OUT / "paired.svg")


def confusion() -> None:
    """Row-normalised confusion matrix in greyscale."""
    labels = ["Dropout", "Enrolled", "Graduate"]
    m = np.array([[0.74, 0.11, 0.15], [0.29, 0.36, 0.35], [0.05, 0.07, 0.88]])

    fig, ax = cf.figure((4.4, 3.8))
    ax.imshow(m, cmap="Greys", vmin=0, vmax=1.15)
    for i in range(3):
        for j in range(3):
            ax.text(j, i, cf.num(m[i, j], 2), ha="center", va="center",
                    color="white" if m[i, j] > 0.6 else cf.V.ink)
    ax.set_xticks(range(3), labels)
    ax.set_yticks(range(3), labels)
    ax.tick_params(which="both", length=0)
    ax.minorticks_off()
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    cf.save(fig, OUT / "confusion.svg")


def bars() -> None:
    """Proportions with 95% intervals, as open bars."""
    groups = ["Mode 1", "Mode 4", "Mode 8", "Mode 12", "Mode 15"]
    p = np.array([0.62, 0.34, 0.52, 0.29, 0.44])
    n = np.array([1200, 310, 180, 140, 90])
    half = 1.96 * np.sqrt(p * (1 - p) / n)

    fig, ax = cf.figure(cf.TILE)
    x = np.arange(len(groups))
    ax.bar(x, 100 * p, width=0.6, facecolor="white", edgecolor=cf.V.ink, linewidth=1.2)
    ax.errorbar(x, 100 * p, yerr=100 * half, fmt="none", ecolor=cf.V.ink, elinewidth=1.2, capsize=3,
                capthick=1.2)
    ax.set_xticks(x, groups)
    ax.tick_params(axis="x", which="both", length=0)
    ax.minorticks_off()
    cf.set_axis(ax, 0, 100 * (p + half).max(), axis="y", bounds=(0, 100))
    ax.set_ylabel("Graduation rate (%)")
    cf.save(fig, OUT / "bars.svg")


def small_multiples() -> None:
    """Four panels sharing both axes, one curve each."""
    fig, axes = cf.figure(cf.WIDE, nrows=2, ncols=2, sharex=True, sharey=True)
    steps = np.arange(0, 2001, 50)
    for k, (ax, letter) in enumerate(zip(axes.flat, "abcd")):
        loss = 2.2 * np.exp(-steps / (300 + 150 * k)) + 0.4 + 0.1 * k + rng.normal(0, 0.02, steps.size)
        ax.plot(steps, loss, color=cf.V.accent if k == 2 else cf.V.ink, linewidth=1.2)
        cf.panel_label(ax, letter)
    cf.set_axis(axes[0, 0], 0, 2000, pad=0)
    cf.set_axis(axes[0, 0], 0.3, 2.7, axis="y", target=3)
    for ax in axes[1]:
        ax.set_xlabel("Step")
    for ax in axes[:, 0]:
        ax.set_ylabel("Loss")
    cf.save(fig, OUT / "small-multiples.svg")


def main() -> None:
    cf.use()
    for build in (forest, scaling, calibration, histogram, paired, confusion, bars, small_multiples):
        build()


if __name__ == "__main__":
    main()
