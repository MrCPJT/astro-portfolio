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
