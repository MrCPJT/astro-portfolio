---
name: site-comments
description: Work through the comments Connor left on cpjt.dev pages with the inline editor (Alt-click or select text in `astro dev`). Reads the queue in .claude/site-comments.json, makes each requested change in the source, and replies on the comment so the reply shows on the page. Use when Connor types /site-comments or asks you to deal with his site comments.
---

# Site comments

Connor leaves comments on pages in the local dev server. Each comment points at an element and holds a short thread. Your job is to act on every open comment and reply on it.

## 1. Read the queue

Run this from the repository root (or the worktree the dev server runs from, since each checkout has its own queue):

```bash
node scripts/site-comments.mjs
```

Each comment shows its page, where it points, any highlighted text and the thread so far. `--all` also lists answered and resolved ones. Read the whole thread, because a later message from Connor may change the request.

## 2. Find the source

- **`file` and `field`**: a frontmatter field in a markdown file, or a value in a YAML file such as `src/content/timeline.yaml`. A field like `npl-scientist.title` is a nested key.
- **`file` and `markdown block`**: the block is the exact markdown text in that file. Search the file for it.
- **`element` only**: the text isn't editable content, so it lives in a component, page or style. Map the page path to `src/pages/`, then grep `src/` for the element text.

A highlighted quote narrows the comment to that part of the element.

## 3. Act on it

- Make the change the comment asks for. Keep edits as small as the request.
- Write in Connor's style: British English, no em dashes, plain sentences.
- Connor writes the homepage name, tagline, intro and About himself. If a comment on those gives the new wording, apply it. If it asks you to write that copy, put a draft in your reply and leave the file alone.
- If the request is unclear, or there are two reasonable readings that differ, don't guess. Ask instead (see step 4).
- Code or style changes follow the repo's usual checks: `corepack pnpm run lint` and `corepack pnpm run build` before you finish.

## 4. Reply on every comment you handled

```bash
node scripts/site-comments.mjs resolve <id> "<what you changed, in one or two sentences>"
node scripts/site-comments.mjs ask <id> "<the one question you need answered>"
```

The reply shows on the comment's pin within a few seconds: green for done, amber for a question. When Connor answers a question, the comment returns to the open list.

## 5. Finish

Run `corepack pnpm exec prettier --write` on the files you changed. Don't commit. Tell Connor which comments you resolved, which you asked about, and which files changed.
