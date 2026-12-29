# Blog authoring guide

This site stores blog posts in `src/content/blog`. Each post should live in its own folder with an `index.md` file:

```text
src/content/blog/my-first-post/index.md
```

The folder name becomes the URL slug, so `my-first-post` becomes `/blog/my-first-post`.

## Required frontmatter

Every blog post must include the fields defined in `src/content.config.ts`:

```md
---
title: "My First Post"
summary: "A one-sentence description for listings, SEO, and previews."
date: 2026-06-03
tags: ["data science", "career", "portfolio"]
categories: "meta"
draft: true
---
```

Two more fields are optional:

- `updated` is the day the text last changed in a way a reader would notice. It shows beside the date.
- `hero` adds an animated pixel-art scene under the title, with the same fields as a project's. The files go in `public/figures/blog/<slug>/`.

Use `draft: true` while writing. Change it to `draft: false` when the post is ready to publish.

## Suggested structure for the introductory post

A good first post should quickly tell visitors what this site is for and what they can expect from future writing. The title comes from the frontmatter, so start the body at `##` rather than `#`:

```md
## Why I built this site

Explain the purpose of the portfolio and what kind of roles or work you are interested in.

## What I will write about

Describe the themes you expect to cover: projects, notebooks, modelling decisions, lessons learned, and data science communication.

## How I approach data science

Give readers a sense of your working style: careful analysis, reproducibility, curiosity, and practical outcomes.

## What comes next

Point readers toward projects, your resume, and future posts.
```

## Layout

A post shares its layout with the project pages. The title, the dates and the reading time come first, then the `hero` if there is one.

- Open with a paragraph that says what the post is about, then a line of `---`, which prints as three dots.
- Give each section a `##` heading.

## Formatting

`src/content/blog/dummy-style-showcase/index.md` is a draft post that uses every piece of formatting a post supports. Beyond standard Markdown:

- **Callouts.** Open a blockquote with `[!NOTE]`, `[!TIP]` or `[!WARNING]` on its first line.
- **Questions.** Open a blockquote with `[!QUESTION]`. The first paragraph is the question and the rest is the answer.
- **Figures.** Put an image on its own line, with its caption in quotes after the path, as in `![Alt text](./photo.jpg "Caption.")`. Figures number themselves.
- **Maths.** Use `$...$` inline and `$$` on its own lines around a display equation.
- **Code.** Fenced blocks are highlighted in the site's colours, in both themes.

## Writing tips

- Start with the reader: hiring managers, technical reviewers, and future collaborators should understand the point quickly.
- Make one clear claim per section.
- Prefer concrete examples over broad statements.
- Include tradeoffs and limitations; they make the writing more credible.
- Keep code-heavy posts focused on the decision being explained, not every line of implementation.

## Preview locally

Run the local development server:

```bash
corepack pnpm run dev
```

Then open the post at:

```text
http://localhost:4321/blog/my-first-post
```

Before publishing, run:

```bash
corepack pnpm run format:check
corepack pnpm run lint
corepack pnpm run build
```
