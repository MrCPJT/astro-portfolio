# Figure style

House style for cpjt.dev project figures. Every figure on this page is built by `figures/gallery.py` on synthetic data with `figures/cpjtfig`.

```python
import cpjtfig as cf

cf.use()                                   # Computer Modern, LaTeX article look
fig, ax = cf.figure(cf.TILE)               # 4.8 x 3.6 in; cf.WIDE for two panels
cf.interval(ax, y, est, lo, hi)            # dot + capped 95% interval
cf.set_axis(ax, data_lo, data_hi)          # limits land on major ticks
cf.save(fig, "out.svg")
```

## Rules

### Type and ink

| Element | Setting |
|---|---|
| Font | Computer Modern (`cmr10`); `cf.use("paper")` swaps in Source Serif 4 |
| Size | 10.5 pt labels, 9.5 pt ticks |
| Ink | Black `#000000` for data, frame and text |
| Accent | `#1f4e9c`, one element per figure, the one the caption is about |
| Reference lines | Grey `#8c8c8c`, dashed `(4, 2)` |
| Null line | Black, thin, solid |

### Frame and ticks

- Boxed axes, 1.0 pt frame.
- Ticks point inward on all four sides.
- Major and minor ticks on every continuous axis. No ticks on categorical axes.
- No gridlines.

### Axis limits

- Limits always sit on a major tick. An axis never ends between ticks.
- `cf.set_axis` pads the data range by 3%, then picks a step of 1, 2, 2.5 or 5 × 10ⁿ. The step it picks is the one whose rounded-out axis has closest to 5 intervals (4 for narrow panels). On a tie it takes the larger step.
- `bounds=(0, 100)` clips to a quantity's natural range. Markers on the boundary are drawn unclipped.
- `cf.set_axes_equal_span` gives side-by-side panels the same span and step, so widths compare directly.
- Log axes run whole decade to whole decade (`cf.set_log_axis`).

### Marks

| Encoding | Meaning |
|---|---|
| Filled circle | Default estimate |
| Filled square, accent | The focal estimate |
| Hollow marker | A secondary state (selection set, tied with reference) |
| Hollow diamond | Pooled estimate |
| Capped bar | 95% interval, always shown |
| Light ribbon | 95% band under a line |
| Dashed pair | Reference range, e.g. ±1 SD |

### Text

- No text inside the plot area. That means no titles, subtitles, notes, value labels or legends.
- Panels are labelled `(a)`, `(b)` above the top-left corner.
- Axis labels give the quantity, then the unit in brackets: `Neutral accuracy (%)`.
- The page caption carries the claim and the key (`Sonnet (squares)`, `dashed, ±1 SD`).
- Heatmap cell values are the one exception to the no-text rule.

### Output

- SVG with text as paths. Reruns are byte-identical (fixed seeds, no timestamp).
- Figures sit on a white panel on the site in both themes.

## Gallery

### Forest plot

Effect per condition with a pooled estimate and a reference band.

![Forest plot](gallery/forest.svg)

### Scaling curve

Two series on a log axis, each with a 95% band. Markers distinguish series in greyscale.

![Scaling curve](gallery/scaling.svg)

### Reliability diagram

Square axes on [0, 1], with the diagonal as the reference.

![Reliability diagram](gallery/calibration.svg)

### Paired scatter

Per-item values under two conditions, against the line of no change. Hollow markers keep dense clouds readable.

![Paired scatter](gallery/paired.svg)

### Histogram

Outline histograms on shared bins that start on a tick.

![Histogram](gallery/histogram.svg)

### Proportions

Open bars with capped 95% intervals. The y-axis starts at zero because bar length encodes value.

![Proportions](gallery/bars.svg)

### Confusion matrix

Greyscale, row-normalised, with cell values.

![Confusion matrix](gallery/confusion.svg)

### Small multiples

Shared axes, panel letters and one accent panel.

![Small multiples](gallery/small-multiples.svg)
