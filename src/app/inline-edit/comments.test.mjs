import assert from "node:assert/strict";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import {
  addComment,
  deleteComment,
  loadComments,
  replyToComment,
} from "./comments.mjs";

const tempRoot = () => fs.mkdtemp(path.join(os.tmpdir(), "site-comments-"));
const anchor = { selector: "body > p", text: "Hello", tag: "p" };

test("a comment runs from open to question to resolved", async () => {
  const root = await tempRoot();
  assert.deepEqual(await loadComments(root), []);

  const first = await addComment(root, { page: "/", anchor, note: " Fix " });
  const second = await addComment(root, { page: "/", anchor, note: "More" });
  assert.equal(first.id, 1);
  assert.equal(second.id, 2);
  assert.equal(first.thread[0].text, "Fix");

  await replyToComment(root, 1, "claude", "Which word?", "question");
  await replyToComment(root, 1, "you", "The first", "open");
  const done = await replyToComment(root, 1, "claude", "Fixed", "resolved");
  assert.equal(done.status, "resolved");
  assert.deepEqual(
    done.thread.map((e) => e.from),
    ["you", "claude", "you", "claude"],
  );

  await deleteComment(root, 2);
  assert.deepEqual(
    (await loadComments(root)).map((c) => c.id),
    [1],
  );
});

test("rejects empty notes, missing anchors and unknown ids", async () => {
  const root = await tempRoot();
  await assert.rejects(addComment(root, { page: "/", anchor, note: " " }), {
    status: 400,
  });
  await assert.rejects(addComment(root, { page: "/", note: "x" }), {
    status: 400,
  });
  await assert.rejects(replyToComment(root, 9, "you", "x", "open"), {
    status: 404,
  });
});
