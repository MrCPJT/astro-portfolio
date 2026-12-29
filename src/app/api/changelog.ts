import { getCollection } from "astro:content";
import type { CollectionEntry } from "astro:content";
import type { Locale } from "@/app/i18n/locale";

/** An entry, with the language its text is in. */
export type ChangelogEntry = CollectionEntry<"changelog"> & { locale: Locale };

/**
 * Changelog entries in a locale, newest first. An entry with no translation
 * stays in English. Drafts show in development only.
 */
export async function getChangelog(
  locale: Locale = "en",
): Promise<ChangelogEntry[]> {
  const entries = await getCollection("changelog", ({ data }) =>
    import.meta.env.PROD ? !data.draft : true,
  );
  const translations =
    locale === "ja" ? await getCollection("changelogJa") : [];

  return entries
    .map((entry): ChangelogEntry => {
      const translation = translations.find(({ id }) => id === entry.id);
      return translation
        ? {
            ...translation,
            collection: "changelog",
            data: { ...entry.data, ...translation.data },
            locale: "ja",
          }
        : { ...entry, locale: "en" };
    })
    .sort((a, b) => b.data.date.getTime() - a.data.date.getTime());
}
