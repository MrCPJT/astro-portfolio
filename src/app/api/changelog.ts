import { getCollection } from "astro:content";
import type { CollectionEntry } from "astro:content";

/** Changelog entries, newest first. Drafts show in development only. */
export async function getChangelog(): Promise<CollectionEntry<"changelog">[]> {
  const entries = await getCollection("changelog", ({ data }) =>
    import.meta.env.PROD ? !data.draft : true,
  );

  return entries.sort((a, b) => b.data.date.getTime() - a.data.date.getTime());
}
