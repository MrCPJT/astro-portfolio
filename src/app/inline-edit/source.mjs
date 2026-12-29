/**
 * Reads and rewrites content source files for the inline editor.
 *
 * Every write names the text it expects to replace. If the file no longer
 * holds that text, the write fails with a 409 rather than overwrite it.
 */

import { isScalar, parse, parseDocument } from "yaml";
import { fromMarkdown } from "mdast-util-from-markdown";
import { gfmFromMarkdown } from "mdast-util-gfm";
import { toString } from "mdast-util-to-string";
import { gfm } from "micromark-extension-gfm";

export class EditError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

const FRONTMATTER = /^---\r?\n([\s\S]*?)\r?\n---[^\S\r\n]*(?:\r?\n|$)/;

const isMarkdown = (file) => /\.md$/.test(file);

/** The YAML in a file and its offset: frontmatter for markdown, else the whole file. */
function yamlRegion(source, file) {
  if (!isMarkdown(file)) return { yaml: source, offset: 0 };

  const match = FRONTMATTER.exec(source);
  if (!match) throw new EditError(400, `${file} has no frontmatter`);
  return { yaml: match[1], offset: match[0].indexOf(match[1]) };
}

function stringNode(source, file, path) {
  const { yaml, offset } = yamlRegion(source, file);
  const doc = parseDocument(yaml);
  if (doc.errors.length) throw new EditError(400, doc.errors[0].message);

  const node = doc.getIn(path, true);
  if (!isScalar(node) || typeof node.value !== "string") {
    throw new EditError(404, `${path.join(".")} is not a text field`);
  }
  return { node, offset };
}

export function readField(source, file, path) {
  return stringNode(source, file, path).node.value;
}

const plainSafe = (value) => {
  if (/[\r\n]/.test(value) || value !== value.trim()) return false;
  try {
    return parse(`k: ${value}`)?.k === value;
  } catch {
    return false;
  }
};

/** Writes a value in the field's existing quoting style where YAML allows it. */
function serialise(value, type) {
  if (type === "PLAIN" && plainSafe(value)) return value;
  if (type === "QUOTE_SINGLE") return `'${value.replaceAll("'", "''")}'`;
  return JSON.stringify(value);
}

export function writeField(source, file, path, expected, value) {
  const next = value.replace(/\s+/g, " ").trim();
  if (!next) throw new EditError(400, "A field cannot be empty");

  const { node, offset } = stringNode(source, file, path);
  if (node.value !== expected) {
    throw new EditError(409, "The file changed on disk. Reload and try again.");
  }

  // Block scalars end with their newline, which the quoted value must keep.

  const [start, end] = node.range;
  const old = source.slice(offset + start, offset + end);
  const trail = /\n$/.test(old) ? "\n" : "";
  const updated =
    source.slice(0, offset + start) +
    serialise(next, node.type) +
    trail +
    source.slice(offset + end);

  if (readField(updated, file, path) !== next) {
    throw new EditError(500, "The rewritten field did not read back cleanly");
  }
  return updated;
}

const bodyOffset = (source) => FRONTMATTER.exec(source)?.[0].length ?? 0;

/** Letters and digits only, so smart quotes, dashes and spacing don't matter. */
const key = (text) =>
  text
    .normalize("NFKD")
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]/gu, "");

/** A block's text as the page shows it, without a heading's {#id}. */
const shownText = (node) => {
  const text = toString(node, { includeImageAlt: false });
  return node.type === "heading" ? text.replace(/\s*\{#[\w-]+\}$/, "") : text;
};

/**
 * Finds the top-level markdown block whose text matches a rendered element.
 * Candidates run from the clicked element outwards; the first unique match wins.
 */
export function findBlock(source, file, candidates) {
  if (!isMarkdown(file)) throw new EditError(400, `${file} is not markdown`);

  const offset = bodyOffset(source);
  const tree = fromMarkdown(source.slice(offset), {
    extensions: [gfm()],
    mdastExtensions: [gfmFromMarkdown()],
  });
  const blocks = tree.children.map((node) => ({
    start: offset + node.position.start.offset,
    end: offset + node.position.end.offset,
    key: key(shownText(node)),
  }));

  for (const [index, text] of candidates.entries()) {
    const wanted = key(text);
    if (!wanted) continue;

    const hits = blocks.filter((block) => block.key === wanted);
    if (hits.length > 1) {
      throw new EditError(409, "That text appears twice in the file");
    }
    if (hits.length === 1) {
      const { start, end } = hits[0];
      return { index, start, end, text: source.slice(start, end) };
    }
  }
  throw new EditError(404, "Could not find this text in the source");
}

/** Replaces one block. Blank lines in the new text split it into several. */
export function writeBlock(source, start, end, expected, text) {
  if (source.slice(start, end) !== expected) {
    throw new EditError(409, "The file changed on disk. Reload and try again.");
  }

  const next = text.replace(/\r\n/g, "\n").trim();
  if (next) return source.slice(0, start) + next + source.slice(end);

  // An emptied block is removed with the blank lines around it.

  const before = source.slice(0, start).replace(/\n*$/, "");
  const after = source.slice(end).replace(/^\n*/, "");
  return after ? `${before}\n\n${after}` : `${before}\n`;
}
