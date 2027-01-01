# Content Workflow

Use Markdown or MDX for most site content.

- Blog posts live in `src/content/blog/<slug>/index.md`.
- Project case studies live in `src/content/projects/<slug>/index.md`.
- Original Jupyter notebooks live in `notebooks/source/`.
- Converted notebook posts should be reviewed before publishing.

Keep project pages outcome-oriented: problem, data, method, result, limitations, and next steps.

The AI usage card at the end of the About page says that Connor writes the English content, except for some pieces drafted using LLMs and later refined. The card covers every English page, so none of them carries its own notice of how it was written. The card's wording is `aiUsage` in `src/app/i18n/ui.ts`.

## Changelog

- Entries live in `src/content/changelog/<name>.md`, one per era of the site, and show on `/changelog` newest first. Each folds behind its dates, and the newest starts open.
- Each has a `period` (the dates as shown), a `date` (the last day, used for sorting) and `draft`. The body is a bullet list with no heading.
- A draft entry shows in development only. The footer's Changelog link appears once one entry is published.

## Japanese pages

English pages sit at the root and Japanese ones under `/ja/`. The header's language key shows on a page only when it exists in both. Everything else on a Japanese page links to the English version and carries an 英語 tag.

- Homepage and About copy is in `src/content/ja/site/home.md`, the news in `src/content/ja/news.yaml`, and the timeline in `src/content/ja/timeline.yaml`.
- To translate a project, post or changelog entry, add a file with the same name as the English one under `src/content/ja/projects/`, `blog/` or `changelog/`. Its page, language key and search entry follow from the file.
- Its frontmatter holds only what is translated, and the rest comes from the English file. A project needs a `title`, a post a `title` and `summary`, and a changelog entry its `period`. A field such as `hero` or `tags` is replaced whole.
- A Japanese post or changelog entry uses the English one's images, through a path such as `../../blog/<slug>/photo.jpg`.
- End each heading with its English ID, as in `## 方法 {#method}`. Links, section styles and the folding appendix depend on it.
- Put a full-width space after a bold run-in heading. Markdown does not close `**…。**` when Japanese text follows straight after it.
- Every Japanese page ends with a card saying which model translated it, with a link to the English page. Its wording is `translation` in `src/app/i18n/ui.ts`, so change the model's name there if a later one redoes the text.
- Interface labels are in `src/app/i18n/ui.ts`, and text that browser scripts write is in `src/app/i18n/scriptText.ts`.
- `uv run scripts/figures/<name>.py ja` draws a project's Japanese charts into `ja/` beside the English ones. The labels are in the script's `JAPANESE` table, and a label missing from it stays in English.

A change to an English page does not reach its translation, so edit both.

## Project pages

Every project page uses one layout:

- The line under the title gives the dates, the company and the reading time. The summary feeds the page description and the project card, and the outcome feeds the large card.
- A project with no `endDate` and an `updated` date gets a note with a warning triangle under its picture. It says the page covers work up to and including that day, and that its content is preliminary. Set `updated` to the current day whenever you revise the page or check that it is still up to date.
- `hero` adds an animated pixel-art scene under the title. `src` is the animation and `still` the frame for readers who ask for reduced motion, both under `public/figures/projects/<slug>/`, with `alt`, `width` and `height`.
- The body opens with `## Project Summary`, then a `---` line, which prints as three centred dots before the rest of the write-up.
- Sections run on, with text, equations and figures in the flow.
- Each figure sits on a panel with its caption below. Draw themed charts with `render(..., surface="card")` so they match the panel colour. A figure with one version only sits on white.
- An `## Appendix` section folds shut behind its heading, and a link into it opens it.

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

### Voice

Project pages and posts read like the body of a paper, with each point carried into the next.

- Join related ideas with a conjunction or a relative clause. Sentences average 25 to 30 words and vary in length, and a short one is kept for a finding.
- Open a paragraph on a specific subject, and open a Results paragraph with its finding.
- Write the Introduction, Limitations and Next Steps as paragraphs, with no bold run-in headings and no numbered lists that mirror each other.
- Phrase a `###` heading as a noun phrase, such as "Key-paper coverage".
- Explain a term in a short clause where it first appears, not in a sentence of its own.
- Use Oxford commas, and no contractions on project pages.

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

A page in `src/content/drafts/<slug>/index.md` takes the project schema and renders at `/drafts/<slug>` in `astro dev` only, so a layout can be tried without touching the live page.

### Drawing figures

Figures are drawn in matplotlib with the site's house style (IBM Plex Sans, ink colours, blue for the one series that matters), in light and dark.

- `scripts/figures/house.py` holds the style. `theme(mode)` applies it, and `render()` saves each figure in both themes.
- `scripts/figures/<project>.py` holds one project's data and figure functions, with the source file each number came from.
- `scripts/figures/deployment.py` draws the diagram of a deployed model that the student and spam pages share.
- `scripts/figures/robots.py` draws the pixel robots and the parts of a flow diagram, which `deployment.py` and the Mina, Kintel, and sandbagging scripts share.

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
