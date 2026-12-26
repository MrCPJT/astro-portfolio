import rss from "@astrojs/rss";
import type { APIContext } from "astro";
import { getAllBlogPosts } from "./blog";
import { localePath, type Locale } from "@/app/i18n/locale";
import { UI } from "@/app/i18n/ui";
import { SITE_DESCRIPTION, SITE_TITLE } from "@/app/static/consts";

/** The RSS feed for a locale. It lists only posts written in that language. */
export async function getFeed({ site }: APIContext, locale: Locale) {
  const t = UI[locale];
  const posts = (await getAllBlogPosts(locale)).filter(
    (post) => post.locale === locale,
  );

  return rss({
    title: locale === "en" ? SITE_TITLE : t.home.title,
    description: locale === "en" ? SITE_DESCRIPTION : t.home.description,
    site: new URL(localePath(locale, "/"), site),
    items: posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.date,
      description: post.data.summary,
      link: localePath(locale, `/blog/${post.id}/`),
      categories: post.data.tags,
    })),
    customData: `<language>${t.feed.language}</language>`,
  });
}
