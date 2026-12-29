import { getCollection } from "astro:content";
import { localePath, type Locale } from "./locale";

/** English paths of the pages that also exist in Japanese. */
const translatedPaths = async () => [
  "/",
  "/about/",
  "/blog/",
  "/projects/",
  "/changelog/",
  ...(await getCollection("blogJa")).map(({ id }) => `/blog/${id}/`),
  ...(await getCollection("projectsJa")).map(({ id }) => `/projects/${id}/`),
];

export const isTranslated = async (path: string) =>
  (await translatedPaths()).includes(path);

/** Links to a page in a locale, or to its English version if it has no other. */
export async function linkTo(path: string, locale: Locale) {
  const target = (await isTranslated(path)) ? locale : "en";
  return { href: localePath(target, path), locale: target };
}
