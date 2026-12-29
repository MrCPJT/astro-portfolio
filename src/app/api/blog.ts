import { getCollection } from "astro:content";
import type { CollectionEntry } from "astro:content";
import type { Locale } from "@/app/i18n/locale";

/** A post, with the language its text is in. */
export type Post = CollectionEntry<"blog"> & { locale: Locale };

/**
 * Posts in a locale, newest first. A Japanese translation is laid over its
 * post, and a post without one stays in English. Drafts show in development
 * only.
 */
export async function getAllBlogPosts(locale: Locale = "en"): Promise<Post[]> {
  const posts = await getCollection("blog", ({ data }) =>
    import.meta.env.PROD ? !data.draft : true,
  );
  const translations = locale === "ja" ? await getCollection("blogJa") : [];

  return posts
    .map((post): Post => {
      const translation = translations.find(({ id }) => id === post.id);
      return translation
        ? {
            ...translation,
            collection: "blog",
            data: { ...post.data, ...translation.data },
            locale: "ja",
          }
        : { ...post, locale: "en" };
    })
    .sort((a, b) => b.data.date.getTime() - a.data.date.getTime());
}
