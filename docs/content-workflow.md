# Content Workflow

Use Markdown or MDX for most site content.

- Blog posts live in `src/content/blog/<slug>/index.md`.
- Project case studies live in `src/content/projects/<slug>/index.md`.
- Original Jupyter notebooks live in `notebooks/source/`.
- Converted notebook posts should be reviewed before publishing.

Keep project pages outcome-oriented: problem, data, method, result, limitations, and next steps.

## Changelog

- Entries live in `src/content/changelog/<name>.md`, one per era of the site, and show on `/changelog` newest first.
- Each has a `period` (the dates as shown), a `date` (the last day, used for sorting) and `draft`. The body is a bullet list with no heading.
- A draft entry shows in development only. The footer's Changelog link appears once one entry is published.

## Notebook project pages

Set `notebook: true` in a project's frontmatter to drop the boxed Results and Technical Notes cards, so text, equations and figures run on under the usual headings.

Set `narrative: true` as well for the write-up layout the Mina page uses:

- The line under the title gives the dates, the company and the reading time, in place of the summary. The summary still feeds the page description and the project card.
- Each figure sits on a panel with its caption below. Draw charts with `render(..., surface="card")` so they match the panel colour.
- `hero` adds a pixel-art scene under the title, with `src` (a path under `public/`), `alt`, `width` and `height`.

On any project page, an `## Appendix` section folds shut behind its heading, and a link into it opens it.

### Equations

Write LaTeX between `$…$` inline or `$$…$$` on their own lines. KaTeX renders them at build time. Number a display equation with `\tag{n}`.

```md
$$
\hat{N} = \frac{(n_1 + 1)(n_2 + 1)}{m + 1} - 1,
\tag{1}
$$
```

### Figures in the text

An image alone in its paragraph becomes a numbered figure, and its title becomes the caption.

```md
![Alt text for screen readers](/figures/projects/<slug>/<name>-light.svg "Caption shown under the figure.")
```

A source ending in `-light.svg` or `-light.png` must have a `-dark` twin beside it, and the page shows the one that matches the theme. Body figures live in `public/figures/projects/<slug>/`.

Add `#narrow` to the end of the source to set a figure at two thirds of the column. It goes full width on phones. Draw narrow figures at a smaller size in the script, or their text shrinks with the plot.

Highlight tiles take a dark version through `srcDark` next to `src`.

### Results as questions

Under Results, give each finding a `###` subhead phrased as the question it answers, and end it with a one-line blockquote that states the takeaway.

```md
### Can the screener take bigger batches?

…

> A batch of 30 saves $0.04 per 1,000 abstracts and loses 15 expert includes a pass, so the cap stays at 15.
```

On notebook pages a blockquote renders as a callout with an orange rule.

### Appendix

Put code the page relies on in a closing `## Appendix`, one folded panel each. Leave a blank line after `<summary>` so the code block inside renders as Markdown.

````md
<details>
<summary>Capture-recapture estimate, <code>ledger.py</code></summary>

```python
…
```

</details>
````

### Drafts

A page in `src/content/drafts/<slug>/index.md` takes the project schema and renders at `/drafts/<slug>` in `astro dev` only, so a layout can be tried without touching the live page. Point its highlight paths at the project's folder, for example `../../projects/<slug>/highlights/x.svg`.

### Drawing figures

Figures are drawn in matplotlib with the site's house style (Noto Sans, ink colours, orange for the one series that matters), in light and dark.

- `scripts/figures/house.py` holds the style. `theme(mode)` applies it, and `render()` saves each figure in both themes.
- `scripts/figures/<project>.py` holds one project's data and figure functions, with the source file each number came from.

Rebuild a project's figures with

```sh
uv run scripts/figures/mina.py
```

uv installs matplotlib, numpy and fonttools for the run from the script's header. The site font is converted from `public/fonts` into a temporary folder, because matplotlib cannot read woff2.

## Code blocks

Code blocks never soft-wrap, and the reading column fits 80 columns. Python blocks follow `ruff format` at that width.

```sh
pnpm format:code:check
pnpm format:code
```

The check fails on an unformatted Python block or on any line over 80 columns. `format:code` rewrites Python blocks in place. Ruff leaves long comments and docstrings alone, so wrap those by hand.
