import { getCollection } from "astro:content";
import type { CollectionEntry } from "astro:content";

export type Paper = CollectionEntry<"papers">;

export const PAPER_STATUS: Record<Paper["data"]["status"], string> = {
  published: "Published",
  preprint: "Preprint",
  "in-review": "Under review",
  "in-prep": "In preparation",
};

export const PAPER_LINKS = [
  ["pdf", "PDF"],
  ["arxiv", "arXiv"],
  ["doi", "DOI"],
  ["code", "Code"],
  ["post", "Post"],
] as const;

/** The full publication list. The home page shows recent papers only. */
export const SCHOLAR_URL =
  "https://scholar.google.com/citations?user=-8957KEAAAAJ&hl=en";

/** Papers newest first. Drafts show in dev only. */
export const getAllPapers = async (): Promise<Paper[]> =>
  (
    await getCollection(
      "papers",
      ({ data }) => import.meta.env.DEV || !data.draft,
    )
  ).sort((a, b) => b.data.year - a.data.year);
