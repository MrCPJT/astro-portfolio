const text = (node) =>
  node.type === "text" ? node.value : (node.children ?? []).map(text).join("");

const slugify = (value) =>
  value
    .toLowerCase()
    .trim()
    .replace(/[^\w\s-]/g, "")
    .replace(/\s+/g, "-");

/**
 * Wraps each h2 and the content after it in a section, on project pages and
 * posts.
 * The section is named after the heading's fixed ID, or its text if it has none.
 */
export function rehypeProjectSections() {
  return (tree, file) => {
    if (
      !/\/src\/content\/(ja\/)?(projects|drafts|blog)\//.test(file.path ?? "")
    )
      return;

    const children = [];
    let current = null;

    for (const node of tree.children) {
      if (node.type === "element" && node.tagName === "h2") {
        current = {
          type: "element",
          tagName: "section",
          properties: {
            className: ["project-section"],
            dataSection: node.properties.id ?? slugify(text(node)),
          },
          children: [node],
        };
        children.push(current);
      } else if (current) {
        current.children.push(node);
      } else {
        children.push(node);
      }
    }

    // The appendix folds away behind its own heading.

    for (const section of children) {
      if (section.properties?.dataSection !== "appendix") continue;
      const [heading, ...rest] = section.children;
      section.children = [
        {
          type: "element",
          tagName: "details",
          properties: { className: ["project-appendix"] },
          children: [
            {
              type: "element",
              tagName: "summary",
              properties: {},
              children: [heading],
            },
            ...rest,
          ],
        },
      ];
    }

    tree.children = children;
  };
}
