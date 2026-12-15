# Figure style

House style for cpjt.dev project figures. Every figure on this page is built by `figures/gallery.py` on synthetic data with `figures/cpjtfig`.

```python
import cpjtfig as cf

cf.use()                                   # "site" style; cf.use("latex") for boxed LaTeX
fig, ax = cf.figure(cf.TILE)               # 5.35 x 3.45 in; cf.SQUARE for calibration/paired
cf.guides(ax)                              # light guides along the measured axis
cf.interval(ax, y, est, lo, hi)            # dot + capped 95% interval
cf.set_axis(ax, data_lo, data_hi)          # limits land on major ticks
cf.save(fig, "out.svg")
```

## Rules

### Type and colour

Computer Modern (`cmr10`) with mathtext, so no TeX install is needed. Colours come from the site's light theme in `src/app/styles/global.css`.

| Role | Colour | Used for |
|---|---|---|
| Ink | `#1A1D23` | Labels, ordinary estimates, null line |
| Muted | `#545A66` | Axes, ticks, tick labels, reference lines |
| Rule | `#D2D6DE` | Guides and separators |
| Accent | `#2350B8` | The one estimate, series or panel the caption is about |
| Paper | `#FFFFFF` | Background and hollow marker centres; tiles and the dialog sit on white in both themes |

| Text | Size |
|---|---|
| Axis labels | 11.4 pt |
| Tick labels | 10.4 pt |

### Axes and ticks

- Bottom and left axis lines only, 0.58 pt, muted. Drop the left line for horizontal intervals and bars.
- Outward 3 pt major ticks on continuous axes. No minor ticks. No tick marks on category axes.
- 0.5 pt guides behind the data along the measured axis. Both directions when reading coordinates (calibration, paired).

### Axis limits

- Limits always sit on a major tick. An axis never ends between ticks.
- `cf.set_axis` pads the data range by 3%. It then picks a step of 1, 2, 2.5 or 5 × 10ⁿ, taking the one that gives closest to 5 intervals once the range is widened out to whole ticks (aim for 4 on narrow panels). On a tie it takes the larger step.
- `bounds=(0, 100)` clips to a quantity's natural range. Markers on the boundary are drawn unclipped.
- `cf.set_axes_equal_span` gives compared panels the same span and step.
- Log axes run whole decade to whole decade (`cf.set_log_axis`).

### Marks

| Element | Setting |
|---|---|
| Estimate | Filled circle, ink |
| Focal estimate | Filled square, accent |
| Secondary state or second series | Hollow circle (selection set, tied with reference) |
| Pooled estimate | Hollow diamond, separated by a fine rule |
| Interval | 1.1 pt stroke, 2.6 pt caps, always 95% |
| Curve | 1.35 pt line, 4.5 pt markers; hollow circles against filled squares so series survive greyscale |
| Band | Fill behind its line, no outline; 10.5% opacity for ink, 16% for accent |
| No change | Solid 0.7 pt ink |
| Reference range or equality | Muted dashes, 4:2 |

### Text

- No text inside the plot area. That means no titles, keys, value labels, notes or panel headings.
- Panels are labelled `(a)`, `(b)` above the top-left corner. Heatmap cell values are the one exception to the no-text rule.
- Axis labels give the quantity, then the unit in brackets: `Neutral accuracy (%)`.
- The page caption carries the finding and the key, for example "Sonnet (squares)", "dashed, ±1 SD" or "95% bootstrap intervals". Give denominators where they matter.

### Output and checks

- SVG with text as paths. Reruns are byte-identical (fixed seeds, no timestamp).
- Run the build twice and compare hashes.
- Look at every figure in the tile and the dialog. Check for clipped caps, overlapping labels and limits that exaggerate the effect.
- Check that the series still separate in greyscale.
- Confirm the caption and alt text match the data.

## Gallery

### Forest plot

Effect per condition with a pooled estimate and a reference band.

![Forest plot](gallery/forest.svg)

### Scaling curve

Two series on a log axis, each with a 95% band. Hollow circles and filled squares keep the series apart in greyscale.

![Scaling curve](gallery/scaling.svg)

### Reliability diagram

Square axes on [0, 1], with the diagonal as the reference.

![Reliability diagram](gallery/calibration.svg)

### Paired scatter

Per-item values under two conditions, against the line of no change. Hollow markers keep dense clouds readable.

![Paired scatter](gallery/paired.svg)

### Histogram

Outline histograms on shared bins that start on a tick, one dashed and one solid. Compare densities instead when sample sizes differ.

![Histogram](gallery/histogram.svg)

### Proportions

Open bars with capped 95% intervals. The axis starts at zero because bar length encodes value.

![Proportions](gallery/bars.svg)

### Confusion matrix

True classes in rows, predictions in columns, each row normalised to 100%. Shaded from paper to ink.

![Confusion matrix](gallery/confusion.svg)

### Small multiples

Shared axes, outer tick labels, panel letters and one accent panel.

![Small multiples](gallery/small-multiples.svg)
