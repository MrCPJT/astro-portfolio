#!/usr/bin/env node
/**
 * Works the site comment queue left from the inline editor.
 *
 *   node scripts/site-comments.mjs [--all]        list open comments
 *   node scripts/site-comments.mjs resolve <id> <reply>
 *   node scripts/site-comments.mjs ask <id> <question>
 */

import {
  loadComments,
  replyToComment,
} from "../src/app/inline-edit/comments.mjs";

const root = process.cwd();
const [command = "list", id, ...words] = process.argv.slice(2);

function show(comment) {
  const { anchor } = comment;
  const lines = [`#${comment.id} [${comment.status}] page ${comment.page}`];

  if (anchor.file) lines.push(`  file: ${anchor.file}`);
  if (anchor.path) lines.push(`  field: ${anchor.path.join(".")}`);
  if (anchor.block) {
    lines.push(
      "  markdown block:",
      ...anchor.block.split("\n").map((l) => `    | ${l}`),
    );
  }
  if (!anchor.file) {
    lines.push(`  element: <${anchor.tag}> ${anchor.selector}`);
    lines.push(`  element text: ${anchor.text}`);
  }
  if (comment.quote) lines.push(`  highlighted: "${comment.quote}"`);
  for (const entry of comment.thread) {
    lines.push(
      `  ${entry.from === "you" ? "Connor" : "Claude"}: ${entry.text}`,
    );
  }
  return lines.join("\n");
}

if (command === "list" || command === "--all") {
  const all = command === "--all" || id === "--all";
  const comments = (await loadComments(root)).filter(
    (c) => all || c.status === "open",
  );
  console.log(
    comments.length ? comments.map(show).join("\n\n") : "No open comments.",
  );
} else if (command === "resolve" || command === "ask") {
  const status = command === "resolve" ? "resolved" : "question";
  const comment = await replyToComment(
    root,
    id,
    "claude",
    words.join(" "),
    status,
  );
  console.log(`#${comment.id} is now ${comment.status}.`);
} else {
  console.error(`Unknown command: ${command}`);
  process.exit(1);
}
