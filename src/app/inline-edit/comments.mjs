/**
 * The site comment queue, kept in .claude/site-comments.json (gitignored).
 *
 * A comment is a thread anchored to an element on a page. Its status says
 * whose turn it is: "open" waits on Claude, "question" waits on you, and
 * "resolved" is done until you dismiss it.
 */

import fs from "node:fs/promises";
import path from "node:path";

export const COMMENTS_FILE = ".claude/site-comments.json";

export class CommentError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

const file = (root) => path.join(root, COMMENTS_FILE);

export async function loadComments(root) {
  try {
    return JSON.parse(await fs.readFile(file(root), "utf8"));
  } catch (error) {
    if (error.code === "ENOENT") return [];
    throw error;
  }
}

/** Writes via a temp file and rename, so a reader never sees half a file. */
async function saveComments(root, comments) {
  const target = file(root);
  await fs.mkdir(path.dirname(target), { recursive: true });
  await fs.writeFile(`${target}.tmp`, `${JSON.stringify(comments, null, 2)}\n`);
  await fs.rename(`${target}.tmp`, target);
}

async function update(root, id, change) {
  const comments = await loadComments(root);
  const comment = comments.find((c) => c.id === Number(id));
  if (!comment) throw new CommentError(404, `No comment #${id}`);
  change(comment);
  await saveComments(root, comments);
  return comment;
}

const entry = (from, text) => ({
  from,
  text: String(text ?? "").trim(),
  at: new Date().toISOString(),
});

/**
 * `anchor` locates the element: always a page path, selector and text
 * snippet, plus the source file and field path or block for editable text.
 */
export async function addComment(root, { page, anchor, quote, note }) {
  if (!String(note ?? "").trim()) throw new CommentError(400, "Empty comment");
  if (!page || !anchor?.selector) throw new CommentError(400, "No anchor");

  const comments = await loadComments(root);
  const comment = {
    id: Math.max(0, ...comments.map((c) => c.id)) + 1,
    status: "open",
    page,
    anchor,
    quote: quote?.trim() || undefined,
    thread: [entry("you", note)],
  };
  await saveComments(root, [...comments, comment]);
  return comment;
}

export const replyToComment = (root, id, from, text, status) =>
  update(root, id, (comment) => {
    if (!String(text ?? "").trim()) throw new CommentError(400, "Empty reply");
    comment.thread.push(entry(from, text));
    comment.status = status;
  });

export async function deleteComment(root, id) {
  const comments = await loadComments(root);
  const next = comments.filter((c) => c.id !== Number(id));
  if (next.length === comments.length) {
    throw new CommentError(404, `No comment #${id}`);
  }
  await saveComments(root, next);
}
