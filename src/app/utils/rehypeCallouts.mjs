const TITLES = {
  note: "Note",
  tip: "Tip",
  warning: "Warning",
  question: "Question",
};

const MARKER = /^\[!(\w+)\][ \t]*\n?/;

const isElement = (node, tagName) =>
  node.type === "element" && node.tagName === tagName;

// Reads the marker off the blockquote's first paragraph and removes it.

function takeMarker(blockquote) {
  const paragraph = blockquote.children.find((node) => node.type === "element");
  if (!paragraph || !isElement(paragraph, "p")) return null;

  const [first] = paragraph.children;
  if (first?.type !== "text") return null;

  const type = first.value.match(MARKER)?.[1].toLowerCase();
  if (!type || !(type in TITLES)) return null;

  first.value = first.value.replace(MARKER, "");
  if (first.value === "") paragraph.children.shift();
  if (paragraph.children.length === 0) {
    blockquote.children.splice(blockquote.children.indexOf(paragraph), 1);
  }

  return type;
}

function visit(node) {
  for (const child of node.children ?? []) visit(child);
  if (!isElement(node, "blockquote")) return;

  const type = takeMarker(node);
  if (!type) return;

  node.tagName = "aside";
  node.properties = { className: ["callout"], dataCallout: type };
  node.children.unshift({
    type: "element",
    tagName: "p",
    properties: { className: ["callout-title"] },
    children: [{ type: "text", value: TITLES[type] }],
  });
}

/**
 * Turns a blockquote that opens with [!NOTE], [!TIP], [!WARNING] or
 * [!QUESTION] into a titled callout. Other blockquotes stay as quotes.
 */
export function rehypeCallouts() {
  return (tree) => visit(tree);
}
