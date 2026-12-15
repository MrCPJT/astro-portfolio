---
name: project-figures
description: Audit a cpjt.dev project page for where a figure would carry real signal, then build that figure in Python with the house style in figures/cpjtfig. Use when Connor asks to add, replace, fix or review plots on a project page, or to turn a project's results into figures.
---

# Project figures

Project pages show up to four highlight figures. Each one should make a single claim from the project, show its uncertainty, and look like a figure from a careful paper. A figure that restates a number already in the text, or decorates the page, should not exist.

## 1. Audit the page

Read `src/content/projects/<slug>/index.md` and the project's own repository before drawing anything.

- List the page's claims in the Results section. Each claim is a candidate figure.
- For each current highlight, write one line on what it claims and whether it shows uncertainty.
- Rank candidates by how much the reader learns from the picture that the sentence alone does not give. Comparisons against a noise floor, a baseline or a null beat single numbers.
- Drop candidates the data cannot support honestly (no per-item or per-sample data, no way to get an interval).
- Pipeline and workflow diagrams are out of scope for this skill. Leave them alone.

Write the audit as a short table (claim, current figure, problem, proposed figure, data source) and agree it with Connor before building more than one new figure.

## 2. Get the real data

- Regenerate numbers from the project's committed data, logs or code. Never type numbers into a plot by hand.
- Export only what the figure needs into `figures/data/<slug>/`, as CSV (gzip it above about 200 KB).
- If getting the data needs model training or a heavy dependency, put that step in `figures/projects/<slug>_prepare.py` and commit its output, so the figure script runs in seconds.
- Check that the regenerated point estimates match the numbers on the page. If they do not, stop and tell Connor which one is wrong.

## 3. Choose the form

| Claim | Form |
|---|---|
| Effect or score per condition | Dot and 95% interval, one row per condition |
| A against B, many conditions | Two panels sharing rows, same scale span |
| Effect against noise floor | Interval plot with a shaded ±1 SD band |
| Selected model against the rest | Score panel plus paired-difference panel |
| Change over time or dose | Line with an interval ribbon |
| Distribution shape matters | Histogram or strip plot, not a KDE alone |

Avoid bar charts for estimates with intervals, stacked bars, pie charts, heatmaps with rainbow maps, dual y-axes and 3D.

## 4. Uncertainty

- Every estimate gets an interval. Say which kind in the axis label or caption (bootstrap 95%, Wilson 95%).
- Resample the unit that was sampled. Items for evals, students or messages for classifiers, seeds for training runs. Repeated epochs on the same item are not independent.
- Pair differences when the same units saw both conditions, and bootstrap the difference, not the two sides.
- Fix the bootstrap seed so reruns are byte-identical.
- When a winner was picked on the same data, say so in the caption. The winner's score is biased upward.

## 5. House style

Use the module, never raw matplotlib defaults.

```python
import cpjtfig as cf

cf.use()                            # "latex": Computer Modern, LaTeX structure
fig, ax = cf.figure(cf.TILE)        # 4:3; cf.WIDE for two panels
cf.zero_line(ax)
cf.interval(ax, y, est, lo, hi, color=cf.V.accent, marker="s")
cf.categorical(ax)
ax.xaxis.set_major_formatter(cf.signed(0))
cf.save(fig, OUT / "name.svg")
```

- LaTeX paper conventions. Boxed axes, inward ticks on all four sides, capped error bars, `(a)`/`(b)` panel labels via `cf.panel_label`.
- Type is Computer Modern in black at LaTeX-article weight. Major and minor ticks on the value axis. `cf.use("paper")` sets the same style in Source Serif 4.
- No text inside the plot area: no titles, subtitles, notes, value labels or legends. Keys go in the page caption (e.g. "Sonnet (squares)", "dashed, ±1 SD").
- One accent (`cf.V.accent`, the site blue) with a square marker for the element the caption is about. Everything else in `cf.V.ink`. Hollow markers mark a secondary state (selection set, tied with reference).
- Reference ranges use `cf.band` (dashed rules). Null values use `cf.zero_line`.
- Axis labels give the quantity and unit in brackets, e.g. `Neutral accuracy (%)`.
- No gridlines, gradients, shadows or value labels on every mark.

- Set every continuous axis with `cf.set_axis` (or `cf.set_axes_equal_span` for compared panels) so limits land on major ticks. Never call `set_xlim` directly.
- `figures/STYLE.md` has the full rules and a gallery of plot types (`python figures/gallery.py` rebuilds it).

## 6. Build and check

- One script per project in `figures/projects/<slug_with_underscores>.py` with a `main()`. Output goes to `src/content/projects/<slug>/highlights/`.
- Run `python figures/build.py <module>` (or with no argument for all). Install dependencies from `figures/requirements.txt`.
- Rasterise and look at every figure before handing it over:

  ```bash
  python -c "import cairosvg,sys; cairosvg.svg2png(url=sys.argv[1], write_to=sys.argv[2], output_width=1000)" in.svg out.png
  ```

  Check for overlapping text, labels cut off at the edges, and whether the claim is visible at thumbnail size.
- Run the build twice and confirm the SVGs do not change.

## 7. Update the page

- Update `alt` to describe what the figure shows, with the key numbers.
- Rewrite `caption` as the one claim the figure makes, in a sentence or two.
- Make sure caption numbers match the Results text. Fix the text if the figure found an error.
- Keep the old file name when replacing a figure, so links stay stable.
