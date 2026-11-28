/**
 * Data attributes that mark page text as editable by the inline editor.
 * They render only under `astro dev`, so production HTML carries none.
 */

type Attrs = Record<string, string>;

/** A string field: frontmatter in a markdown file, or a value in a YAML file. */
export const editField = (
  file: string | undefined,
  ...path: (string | number)[]
): Attrs =>
  import.meta.env.DEV && file
    ? { "data-edit-file": file, "data-edit-path": JSON.stringify(path) }
    : {};

/** A container holding the rendered body of a markdown file. */
export const editBody = (file: string | undefined): Attrs =>
  import.meta.env.DEV && file ? { "data-edit-body": file } : {};
