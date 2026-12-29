import fs from "node:fs";
import { getCollection } from "astro:content";
import type { CollectionEntry } from "astro:content";

export type MiscEntry = CollectionEntry<"misc">;

/** Entries newest first. Drafts show in dev only. */
export const getAllMisc = async (): Promise<MiscEntry[]> =>
  (
    await getCollection(
      "misc",
      ({ data }) => import.meta.env.DEV || !data.draft,
    )
  ).sort((a, b) => b.data.date.getTime() - a.data.date.getTime());

export const isExternal = (link: string) => link.startsWith("http");

/**
 * What a link opens: the site for a URL, the type and size for a file.
 * A missing file fails the build. Dev only labels it, because draft PDFs
 * are kept out of git.
 */
export const describeLink = (link: string): string => {
  if (isExternal(link)) return new URL(link).hostname.replace(/^www\./, "");

  const path = `public${link}`;
  const type = link.split(".").at(-1)!.toUpperCase();
  if (import.meta.env.DEV && !fs.existsSync(path)) return `${type}, missing`;

  const { size } = fs.statSync(path);
  return size < 1024 * 1024
    ? `${type}, ${Math.ceil(size / 1024)} KB`
    : `${type}, ${(size / 1024 / 1024).toFixed(1)} MB`;
};
