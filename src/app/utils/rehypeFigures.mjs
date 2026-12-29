/**
 * Turns a paragraph holding a single image into a numbered figure, on project
 * pages and posts. The image title becomes the caption.
 *
 *   ![Alt text](/figures/x/plot-light.svg "Caption.")
 *
 * A source ending in -light.svg or -light.png gets its -dark twin, and the
 * stylesheet shows the one that matches the theme. A #narrow suffix on the
 * source sets the figure at two thirds of the column.
 *
 * An #illustration suffix marks pixel art. It takes a caption and no number,
 * so figure numbers count data figures only.
 *
 * A JPEG is a photo or a screenshot, so it fills its frame with no panel.
 */

const LIGHT = /-light\.(svg|png)$/;
const PHOTO = /\.jpe?g$/i;

const isBlank = (node) => node.type === "text" && !node.value.trim();

export function rehypeFigures() {
  return (tree, file) => {
    const path = file.path ?? "";
    if (!/\/src\/content\/(ja\/)?(projects|drafts|blog)\//.test(path)) return;

    const japanese = path.includes("/src/content/ja/");
    const label = (n) => (japanese ? `図${n}` : `Figure ${n}.`);

    let count = 0;

    const visit = (parent) => {
      parent.children = parent.children.map((node) => {
        if (node.type !== "element") return node;

        const content = node.children?.filter((child) => !isBlank(child)) ?? [];
        const image = content[0];
        const isFigure =
          node.tagName === "p" &&
          content.length === 1 &&
          image.type === "element" &&
          image.tagName === "img";

        if (!isFigure) {
          if (node.children) visit(node);
          return node;
        }

        const { alt = "", title } = image.properties;
        const [src, flag] = String(image.properties.src).split("#");
        const narrow = flag === "narrow";
        const illustration = flag === "illustration";
        if (!illustration) count += 1;
        const themed = typeof src === "string" && LIGHT.test(src);

        const images = [
          {
            type: "element",
            tagName: "img",
            properties: {
              src,
              alt,
              loading: "lazy",
              className: themed
                ? ["figure-light"]
                : PHOTO.test(src)
                  ? ["figure-photo"]
                  : [],
            },
            children: [],
          },
        ];

        if (themed) {
          images.push({
            type: "element",
            tagName: "img",
            properties: {
              src: src.replace(LIGHT, "-dark.$1"),
              alt,
              loading: "lazy",
              className: ["figure-dark"],
            },
            children: [],
          });
        }

        const caption = {
          type: "element",
          tagName: "figcaption",
          properties: {},
          children: illustration
            ? [{ type: "text", value: title ?? "" }]
            : [
                {
                  type: "element",
                  tagName: "span",
                  properties: { className: ["figure-label"] },
                  children: [{ type: "text", value: label(count) }],
                },
                ...(title ? [{ type: "text", value: ` ${title}` }] : []),
              ],
        };

        return {
          type: "element",
          tagName: "figure",
          properties: illustration
            ? { className: ["project-figure", "project-illustration"] }
            : {
                id: `figure-${count}`,
                className: [
                  "project-figure",
                  ...(narrow ? ["project-figure-narrow"] : []),
                ],
              },
          children: [...images, caption],
        };
      });
    };

    visit(tree);
  };
}
