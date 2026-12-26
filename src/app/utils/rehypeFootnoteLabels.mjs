/**
 * Puts the footnote heading and back links on Japanese pages in Japanese.
 * Markdown writes both in English, and screen readers read them out.
 */

export function rehypeFootnoteLabels() {
  return (tree, file) => {
    if (!(file.path ?? "").includes("/src/content/ja/")) return;

    const visit = (node) => {
      const properties = node.properties ?? {};

      if (properties.id === "footnote-label") {
        node.children = [{ type: "text", value: "脚注" }];
      }
      if ("dataFootnoteBackref" in properties) {
        const number = /[\d-]+$/.exec(properties.ariaLabel ?? "")?.[0] ?? "";
        properties.ariaLabel = `本文の参照箇所${number}に戻る`;
      }
      node.children?.forEach(visit);
    };

    visit(tree);
  };
}
