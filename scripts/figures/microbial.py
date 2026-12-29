# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9", "numpy", "scipy", "fonttools", "brotli"]
# ///
"""Figures for the microbial interactions project page.

    uv run scripts/figures/microbial.py
    uv run scripts/figures/microbial.py ja

The second form draws the Japanese versions into a ja/ folder. It needs macOS
for the Japanese font.

The numbers come from the Mathematically-Modelling-Microbial-Interactions
repository. Bacterial counts are copied from its Experimental Data
spreadsheet into scripts/figures/data/microbial/counts.csv. The fitted
parameters are the posterior medians in Analysis/Scripts/Plotting_Results.m,
which match Table 9 of the report. Each chart sits on a panel in the page,
so it is drawn on the panel colour and saved as name-light.svg and
name-dark.svg.
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
import numpy as np
from house import REPO, render, translator
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from scipy.integrate import solve_ivp

BODY = (
    REPO
    / "public/figures/projects/mathematically-modelling-microbial-interactions"
)
DATA = Path(__file__).parent / "data/microbial"

SPECIES = {"sa": "S. aureus", "pa": "P. aeruginosa"}

# Bacteria per mL at hours 0 to 13, six replicates per culture, blanks
# where a count is missing. Experimental Data/221108-Staph-Pseudomonas
# interaction data.xlsx, one sheet per species and culture.


def _counts():
    out = {}
    with open(DATA / "counts.csv") as f:
        for r in csv.DictReader(f):
            reps = [r[f"rep{i}"] for i in range(1, 7)]
            key = (r["species"], r["culture"])
            out.setdefault(key, []).append(
                [float(v) if v else np.nan for v in reps]
            )
    return {k: np.array(v) for k, v in out.items()}


COUNTS = _counts()
HOURS = np.arange(14)


def _mean(species, culture):
    return np.nanmean(COUNTS[species, culture], axis=1)


# The co-culture fits use the mean count over replicates, divided by the
# count at hour 0, so both species start at 1.

CO_SA = _mean("sa", "co") / _mean("sa", "co")[0]
CO_PA = _mean("pa", "co") / _mean("pa", "co")[0]

# Posterior medians for the four cases: growth rates mu, self-limiting
# terms L11 and L22, and cross terms L12 and L21.
# Analysis/Scripts/Plotting_Results.m and Table 9 of the report.

KEYS = ("mu1", "mu2", "L11", "L22", "L12", "L21")
CASES = {
    case: dict(zip(KEYS, values))
    for case, *values in [
        ("1a", 1.01, 0.87, 16724.89, 13790.53, 460.64, 105897.27),
        ("1b", 0.99, 1.28, 16724.89, 13790.53, 5002.28, -321331.69),
        ("1c", 1.01, 0.87, 97130.57, 121839.35, 460.18, 106665.19),
        ("1d", 0.97, 1.12, 94155.04, 2394258.29, 2813.77, 103731.30),
    ]
}

# What each case refits to the co-culture data. Every case fits the cross
# terms. Report, Figure 3.

REFIT = {
    "1a": "cross terms only",
    "1b": "cross terms and\ngrowth rates",
    "1c": "cross terms and\nself-limiting terms",
    "1d": "all six\nparameters",
}
CHOSEN = "1d"

TITLES = {
    "co-culture-data": "Bacterial counts grown alone and in co-culture",
    "model-fits": "Fitted model against co-culture data, four cases",
    "phase-planes": "Phase planes of the four fitted co-culture models",
}

# Japanese for the labels above and in the figures below.

JAPANESE = {
    "Bacterial counts grown alone and in co-culture": "単独培養と共培養での細菌数",
    "Fitted model against co-culture data, four cases": "共培養のデータと当てはめたモデル（4つのケース）",
    "Phase planes of the four fitted co-culture models": "当てはめた4つの共培養モデルの相平面",
    "S. aureus": "黄色ブドウ球菌",
    "P. aeruginosa": "緑膿菌",
    "Alone": "単独培養",
    "Co-culture": "共培養",
    "Hour": "時間",
    "Bacteria per mL": "1 mLあたりの細菌数",
    "Case {}": "ケース{}",
    "Count relative to hour 0": "0時間目に対する比",
    "Mean data": "平均データ",
    "S. aureus, relative to hour 0": "黄色ブドウ球菌（0時間目に対する比）",
    "P. aeruginosa, relative to hour 0": "緑膿菌（0時間目に対する比）",
    "Model trajectory": "モデルの軌道",
    "S. aureus nullcline": "黄色ブドウ球菌のヌルクライン",
    "P. aeruginosa nullcline": "緑膿菌のヌルクライン",
    "Stable node": "安定結節点",
    "Saddle": "鞍点",
    "Unstable node": "不安定結節点",
    "Fit to mono-culture data": "単独培養のデータに当てはめる",
    "growth rates and self-limiting terms": "増殖率と自己抑制項",
    "then fit to co-culture data, refitting": "次に、共培養のデータに当てはめ直す",
    "cross terms only": "相互作用項のみ",
    "cross terms and\ngrowth rates": "相互作用項と\n増殖率",
    "cross terms and\nself-limiting terms": "相互作用項と\n自己抑制項",
    "all six\nparameters": "6つの\nパラメーターすべて",
}

tr = translator(JAPANESE)


def _rhs(p):
    """The two-species generalised Lotka-Volterra model, report eq. 11-12."""

    def f(_, y):
        y1, y2 = y
        return [
            p["mu1"] * y1 * (1 - y1 / p["L11"] - y2 / p["L12"]),
            p["mu2"] * y2 * (1 - y2 / p["L22"] - y1 / p["L21"]),
        ]

    return f


def _solve(p, t1=13):
    t = np.linspace(0, t1, 400)
    sol = solve_ivp(_rhs(p), (0, t1), [1, 1], t_eval=t, rtol=1e-8, atol=1e-8)
    return t, sol.y


def _short(v, _=None):
    """Tick labels like 500, 20k and 2.4M."""
    if abs(v) >= 1e6:
        return f"{v / 1e6:g}M"
    if abs(v) >= 1e3:
        return f"{v / 1e3:g}k"
    return f"{v:g}"


def _style(t):
    """Line colour, width and dash for each case. The chosen case is the
    accent; the rest are muted inks told apart by dash."""
    return {
        "1a": {"color": t["muted"], "lw": 1.2, "ls": (0, (1, 1.5))},
        "1b": {"color": t["muted"], "lw": 1.2, "ls": (0, (5, 2))},
        "1c": {"color": t["muted"], "lw": 1.2, "ls": (0, (5, 1.5, 1, 1.5))},
        "1d": {"color": t["accent"], "lw": 2},
    }


def _powers(ax):
    """Label a log axis 10^n, set in the site font."""
    plt.rcParams["mathtext.fontset"] = "custom"
    plt.rcParams["mathtext.rm"] = "IBM Plex Sans"
    ax.yaxis.set_major_formatter(
        lambda v, _: f"$\\mathrm{{10^{{{np.log10(v):.0f}}}}}$"
    )


def _suptitle(fig, t, name):
    fig.suptitle(
        tr(TITLES[name]),
        fontsize=12.5,
        fontweight="semibold",
        color=t["ink"],
    )


def _finish(fig, axes, t, name, grid="y", rect=(0, 0, 1, 1)):
    """Title the figure, keep gridlines on the value axis only, and fit
    everything to the figure with an even margin on every side."""
    for ax in axes:
        if grid == "y":
            ax.grid(axis="x", visible=False)
        else:
            ax.grid(visible=False)
    _suptitle(fig, t, name)
    fig.tight_layout(pad=0.6, rect=rect)
    return fig


def co_culture_data(t):
    """Mean count by hour for each species, alone and in co-culture, with
    each replicate as a small dot. Zero counts cannot sit on the log axis,
    so they are left off the dots but kept in the mean."""
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 3.6), sharey=True)
    series = [("mono", "Alone", t["muted"]), ("co", "Co-culture", t["accent"])]
    for ax, (sp, name) in zip(axes, SPECIES.items()):
        for culture, label, c in series:
            reps = COUNTS[sp, culture]
            x = np.repeat(HOURS[:, None], reps.shape[1], axis=1)
            keep = reps > 0
            ax.plot(
                x[keep], reps[keep], "o", ms=2.2, color=c, alpha=0.35, mew=0
            )
            ax.plot(
                HOURS,
                np.nanmean(reps, axis=1),
                "-o",
                color=c,
                ms=3.5,
                lw=1.6 if culture == "co" else 1.3,
                label=tr(label),
            )
        ax.set_yscale("log")
        ax.set_title(tr(name), fontsize=10.5, color=t["ink"], loc="left")
        ax.set_xticks(range(0, 14, 2))
        ax.set_xlim(-0.5, 13.5)
        ax.set_xlabel(tr("Hour"))
        ax.minorticks_off()
    axes[0].set_ylim(1e5, 1e13)
    axes[0].set_yticks([1e6, 1e8, 1e10, 1e12])
    _powers(axes[0])
    axes[0].set_ylabel(tr("Bacteria per mL"))
    axes[0].legend(loc="upper left", handlelength=1.6)
    return _finish(fig, axes, t, "co-culture-data")


def model_fits(t):
    """Each case's model run from the hour 0 count against the mean
    co-culture data, one panel per species."""
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 3.6))
    style = _style(t)
    for case, p in CASES.items():
        tt, (y1, y2) = _solve(p)
        z = 3 if case == CHOSEN else 2
        axes[0].plot(
            tt, y1, **style[case], zorder=z, label=tr("Case {}").format(case)
        )
        axes[1].plot(tt, y2, **style[case], zorder=z)
    for ax, data in zip(axes, (CO_SA, CO_PA)):
        ax.plot(HOURS, data, "x", color=t["ink"], ms=5, mew=1.2, zorder=4)
        ax.set_xlim(0, 13.4)
        ax.set_xticks(range(0, 14, 2))
        ax.set_xlabel(tr("Hour"))
    axes[0].set_title(tr(SPECIES["sa"]), fontsize=10.5, loc="left")
    axes[1].set_title(tr(SPECIES["pa"]), fontsize=10.5, loc="left")
    axes[0].set_ylim(0, 500)
    axes[0].set_ylabel(tr("Count relative to hour 0"))
    axes[1].set_yscale("log")
    axes[1].set_ylim(0.5, 3e6)
    axes[1].minorticks_off()
    axes[1].set_yticks([1, 1e2, 1e4, 1e6])
    _powers(axes[1])
    handles, labels = axes[0].get_legend_handles_labels()
    handles.append(
        Line2D([], [], ls="", marker="x", color=t["ink"], ms=5, mew=1.2)
    )
    labels.append(tr("Mean data"))
    axes[0].legend(
        handles, labels, loc="upper left", fontsize=9, handlelength=2.2
    )
    return _finish(fig, axes, t, "model-fits")


def _equilibria(p):
    """Equilibria in the non-negative quadrant, each with its stability
    from the eigenvalues of the Jacobian."""
    a, b, c, d = p["L11"], p["L22"], p["L12"], p["L21"]
    points = [(0.0, 0.0), (a, 0.0), (0.0, b)]
    inner = np.linalg.solve([[1 / a, 1 / c], [1 / d, 1 / b]], [1, 1])
    if (inner >= 0).all():
        points.append(tuple(inner))
    out = []
    for y1, y2 in points:
        jac = [
            [p["mu1"] * (1 - 2 * y1 / a - y2 / c), -p["mu1"] * y1 / c],
            [-p["mu2"] * y2 / d, p["mu2"] * (1 - 2 * y2 / b - y1 / d)],
        ]
        eig = np.linalg.eigvals(jac).real
        kind = (
            "stable"
            if (eig < 0).all()
            else "unstable"
            if (eig > 0).all()
            else "saddle"
        )
        out.append((y1, y2, kind))
    return out


def phase_planes(t):
    """Direction field, nullclines, equilibria and the fitted trajectory
    for each case, on the non-negative quadrant."""
    fig, axes = plt.subplots(2, 2, figsize=(6.8, 6.0))
    marker = {
        "stable": {"mfc": t["ink"], "mec": t["ink"]},
        "saddle": {"mfc": t["bg"], "mec": t["ink"]},
        "unstable": {"mfc": t["bg"], "mec": t["muted"]},
    }
    for ax, (case, p) in zip(axes.flat, CASES.items()):
        eqs = _equilibria(p)
        xmax = 1.12 * max(e[0] for e in eqs)
        ymax = 1.12 * max(e[1] for e in eqs)
        x0, y0 = -0.05 * xmax, -0.05 * ymax

        # Arrows show direction only, so every arrow has the same length.

        gx, gy = np.meshgrid(
            np.linspace(0.05, 1, 11) * xmax, np.linspace(0.05, 1, 11) * ymax
        )
        u, v = _rhs(p)(0, [gx, gy])
        su, sv = u / xmax, v / ymax
        n = np.hypot(su, sv)
        n[n == 0] = 1
        ax.quiver(
            gx,
            gy,
            su / n,
            sv / n,
            color=t["faint"],
            angles="xy",
            scale=19,
            width=0.004,
            headwidth=3.5,
            headlength=4,
            zorder=1,
        )

        # Nullclines other than the axes: S. aureus solid, P. aeruginosa
        # dashed. The axes are also nullclines.

        y2s = np.array([y0, ymax])
        ax.plot(p["L11"] * (1 - y2s / p["L12"]), y2s, color=t["muted"], lw=1.2)
        y1s = np.array([x0, xmax])
        ax.plot(
            y1s,
            p["L22"] * (1 - y1s / p["L21"]),
            color=t["muted"],
            lw=1.2,
            ls=(0, (4, 2)),
        )
        ax.axvline(0, color=t["muted"], lw=1.2, zorder=1)
        ax.axhline(0, color=t["muted"], lw=1.2, ls=(0, (4, 2)), zorder=1)

        _, (y1, y2) = _solve(p, t1=30)
        ax.plot(y1, y2, color=t["accent"], lw=2, zorder=3)
        ax.plot(CO_SA, CO_PA, "x", color=t["ink"], ms=4.5, mew=1.1, zorder=4)
        for e1, e2, kind in eqs:
            ax.plot(e1, e2, "o", ms=6.5, mew=1.3, zorder=5, **marker[kind])

        ax.set_xlim(x0, xmax)
        ax.set_ylim(y0, ymax)
        ax.xaxis.set_major_locator(plt.MaxNLocator(4))
        ax.yaxis.set_major_locator(plt.MaxNLocator(4))
        ax.xaxis.set_major_formatter(_short)
        ax.yaxis.set_major_formatter(_short)
        ax.set_title(
            tr("Case {}").format(case),
            fontsize=10.5,
            loc="left",
            color=t["accent"] if case == CHOSEN else t["ink"],
        )
    for ax in axes[1]:
        ax.set_xlabel(tr("S. aureus, relative to hour 0"))
    for ax in axes[:, 0]:
        ax.set_ylabel(tr("P. aeruginosa, relative to hour 0"))

    # One key for all four panels, along the bottom.

    dot = {"ls": "", "marker": "o", "ms": 6.5, "mew": 1.3}
    handles = [
        Line2D([], [], color=t["accent"], lw=2, label=tr("Model trajectory")),
        Line2D(
            [],
            [],
            ls="",
            marker="x",
            color=t["ink"],
            ms=4.5,
            mew=1.1,
            label=tr("Mean data"),
        ),
        Line2D(
            [], [], color=t["muted"], lw=1.2, label=tr("S. aureus nullcline")
        ),
        Line2D(
            [],
            [],
            color=t["muted"],
            lw=1.2,
            ls=(0, (4, 2)),
            label=tr("P. aeruginosa nullcline"),
        ),
        Line2D([], [], **dot, **marker["stable"], label=tr("Stable node")),
        Line2D([], [], **dot, **marker["saddle"], label=tr("Saddle")),
        Line2D([], [], **dot, **marker["unstable"], label=tr("Unstable node")),
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=4,
        fontsize=9,
        handlelength=2,
        columnspacing=1.4,
        bbox_to_anchor=(0.5, 0),
    )
    return _finish(
        fig, axes.flat, t, "phase-planes", grid="none", rect=(0, 0.1, 1, 1)
    )


def _box(ax, x, y, w, h, t, edge):
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=0.08",
            fc=t["bg"],
            ec=edge,
            lw=1.3,
            zorder=3,
        )
    )


def _arrow(ax, start, end, t):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>,head_length=4,head_width=2.4",
            connectionstyle="angle,angleA=-90,angleB=180,rad=0"
            if start[0] != end[0]
            else "arc3",
            color=t["faint"],
            lw=1.2,
            shrinkA=0,
            shrinkB=0,
            zorder=2,
        )
    )


def workflow(t):
    """One mono-culture fit, then four ways to fit the co-culture data."""
    width, height = 6.8, 2.7
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")

    top = (width / 2, 2.25)
    _box(ax, *top, 3.3, 0.62, t, t["muted"])
    ax.text(
        top[0],
        top[1] + 0.1,
        tr("Fit to mono-culture data"),
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="semibold",
        color=t["ink"],
        zorder=4,
    )
    ax.text(
        top[0],
        top[1] - 0.14,
        tr("growth rates and self-limiting terms"),
        ha="center",
        va="center",
        fontsize=9,
        color=t["muted"],
        zorder=4,
    )

    split = 1.5
    ax.plot([top[0], top[0]], [top[1] - 0.31, split], color=t["faint"], lw=1.2)
    ax.text(
        top[0] + 0.08,
        (top[1] - 0.31 + split) / 2,
        tr("then fit to co-culture data, refitting"),
        ha="left",
        va="center",
        fontsize=9,
        color=t["muted"],
    )
    xs = np.linspace(0.95, width - 0.95, len(REFIT))
    ax.plot([xs[0], xs[-1]], [split, split], color=t["faint"], lw=1.2)
    y = 0.62
    for x, (case, what) in zip(xs, REFIT.items()):
        _arrow(ax, (x, split), (x, y + 0.42), t)
        chosen = case == CHOSEN
        _box(ax, x, y, 1.5, 0.84, t, t["accent"] if chosen else t["faint"])
        ax.text(
            x,
            y + 0.2,
            tr("Case {}").format(case),
            ha="center",
            va="center",
            fontsize=10.5,
            fontweight="semibold",
            color=t["accent"] if chosen else t["ink"],
            zorder=4,
        )
        ax.text(
            x,
            y - 0.12,
            tr(what),
            ha="center",
            va="center",
            fontsize=9,
            color=t["muted"],
            linespacing=1.3,
            zorder=4,
        )
    return fig


if __name__ == "__main__":
    render(
        {
            "co-culture-data": co_culture_data,
            "model-fits": model_fits,
            "phase-planes": phase_planes,
            "workflow": workflow,
        },
        BODY,
        surface="card",
    )
