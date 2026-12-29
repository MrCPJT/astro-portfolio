import { getCollection } from "astro:content";
import type { CollectionEntry } from "astro:content";

export type Paper = CollectionEntry<"papers">;

/** A paper's links in the order shown. Their labels are in i18n/ui.ts. */
export const PAPER_LINKS = ["pdf", "arxiv", "doi", "code", "post"] as const;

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
