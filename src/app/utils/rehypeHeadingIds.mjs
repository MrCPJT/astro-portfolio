const ID = /\s*\{#([\w-]+)\}\s*$/;

/**
 * Reads a fixed ID off the end of a heading, as in `## 方法 {#method}`. A
 * translated heading keeps its English ID, so links and section styles work
 * in both languages.
 */
export function rehypeHeadingIds() {
  return (tree) => {
    for (const node of tree.children) {
      if (!/^h[1-6]$/.test(node.tagName ?? "")) continue;

      const last = node.children.at(-1);
      const id = last?.type === "text" && last.value.match(ID)?.[1];
      if (!id) continue;

      last.value = last.value.replace(ID, "");
      node.properties.id = id;
    }
  };
}
