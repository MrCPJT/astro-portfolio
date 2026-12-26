import assert from "node:assert/strict";
import { test } from "node:test";
import { findBlock, readField, writeBlock, writeField } from "./source.mjs";

const MD = `---
title: "A Title"
plain: Plain words here
single: 'It''s single'
folded: >-
  Folded text
list: ["a", "b"]
---

First paragraph with **bold** and a [link](https://example.com).

## A heading

- one
- two

Quotes "like this" -- and dashes.
`;

test("reads frontmatter fields", () => {
  assert.equal(readField(MD, "x.md", ["title"]), "A Title");
  assert.equal(readField(MD, "x.md", ["single"]), "It's single");
});

test("keeps each field's quoting style and the rest of the file", () => {
  const out = writeField(MD, "x.md", ["title"], "A Title", "New Title");
  assert.equal(out, MD.replace('"A Title"', '"New Title"'));

  const plain = writeField(
    MD,
    "x.md",
    ["plain"],
    "Plain words here",
    "Other words",
  );
  assert.match(plain, /^plain: Other words$/m);

  const single = writeField(MD, "x.md", ["single"], "It's single", "Don't");
  assert.match(single, /^single: 'Don''t'$/m);
});

test("quotes plain values that YAML would misread", () => {
  const out = writeField(
    MD,
    "x.md",
    ["plain"],
    "Plain words here",
    "key: value #x",
  );
  assert.equal(readField(out, "x.md", ["plain"]), "key: value #x");
  assert.match(out, /^plain: "key: value #x"$/m);
});

test("rewrites a block scalar without eating the next line", () => {
  const out = writeField(MD, "x.md", ["folded"], "Folded text", "Now quoted");
  assert.equal(readField(out, "x.md", ["folded"]), "Now quoted");
  assert.deepEqual(readField(out, "x.md", ["title"]), "A Title");
  assert.match(out, /^folded: "Now quoted"\nlist:/m);
});

test("refuses stale writes and non-text fields", () => {
  assert.throws(() => writeField(MD, "x.md", ["title"], "Old", "New"), {
    status: 409,
  });
  assert.throws(() => readField(MD, "x.md", ["list"]), { status: 404 });
});

test("edits nested values in YAML files", () => {
  const yaml = `# comment\nrole:\n  title: "Scientist"\n  start: 2024-03-01\n`;
  const out = writeField(
    yaml,
    "t.yaml",
    ["role", "title"],
    "Scientist",
    "Lead",
  );
  assert.equal(out, yaml.replace('"Scientist"', '"Lead"'));
});

test("finds the block that matches rendered text", () => {
  const block = findBlock(MD, "x.md", [
    "irrelevant",
    "First paragraph with bold and a link.",
  ]);
  assert.equal(block.index, 1);
  assert.equal(
    block.text,
    "First paragraph with **bold** and a [link](https://example.com).",
  );

  const smart = findBlock(MD, "x.md", ["Quotes “like this” – and dashes."]);
  assert.equal(smart.text, 'Quotes "like this" -- and dashes.');

  const list = findBlock(MD, "x.md", ["one", "one\ntwo"]);
  assert.equal(list.text, "- one\n- two");
});

test("finds a heading by its text and keeps its fixed ID", () => {
  const source = "---\ntitle: x\n---\n\n## 方法 {#method}\n\n本文。\n";
  const block = findBlock(source, "x.md", ["方法"]);
  assert.equal(block.text, "## 方法 {#method}");
});

test("replaces, splits and removes blocks", () => {
  const { start, end, text } = findBlock(MD, "x.md", ["A heading"]);

  const replaced = writeBlock(MD, start, end, text, "## New heading");
  assert.match(replaced, /\n\n## New heading\n\n- one/);

  const removed = writeBlock(MD, start, end, text, "  ");
  assert.match(removed, /example\.com\)\.\n\n- one/);

  assert.throws(() => writeBlock(MD, start, end, "stale", "x"), {
    status: 409,
  });
});
