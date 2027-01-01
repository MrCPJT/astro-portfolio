import { getCollection } from "astro:content";
import type { CollectionEntry } from "astro:content";
import type { Locale } from "@/app/i18n/locale";

/** A news item, with the language its text is in. */
export type NewsItem = CollectionEntry<"news"> & { locale: Locale };

/**
 * News in a locale, newest first. Items with no translation stay in English.
 * Drafts show in dev only.
 */
export async function getAllNews(locale: Locale = "en"): Promise<NewsItem[]> {
  const items = await getCollection(
    "news",
    ({ data }) => import.meta.env.DEV || !data.draft,
  );
  const translations = locale === "ja" ? await getCollection("newsJa") : [];

  return items
    .map((item): NewsItem => {
      const translation = translations.find(({ id }) => id === item.id);
      return translation
        ? {
            ...translation,
            collection: "news",
            data: { ...item.data, ...translation.data },
            locale: "ja",
          }
        : { ...item, locale: "en" };
    })
    .sort((a, b) => b.data.date.getTime() - a.data.date.getTime());
}
