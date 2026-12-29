import { getCollection, getEntry } from "astro:content";
import type { Locale } from "@/app/i18n/locale";

/** The homepage copy, whose body is the bio on the About page. */
export const getHome = async (locale: Locale) =>
  locale === "ja"
    ? (await getEntry("siteJa", "home"))!
    : (await getEntry("site", "home"))!;

/** Roles and education, newest first. Dates and logos come from the English. */
export async function getTimeline(locale: Locale) {
  const entries = (await getCollection("timeline")).sort(
    (a, b) => b.data.start.getTime() - a.data.start.getTime(),
  );
  if (locale === "en") return entries;

  const translations = await getCollection("timelineJa");
  return entries.map((entry) => {
    const translation = translations.find(({ id }) => id === entry.id);
    if (!translation) return entry;

    return {
      ...entry,
      filePath: translation.filePath,
      data: { ...entry.data, ...translation.data },
    };
  });
}
