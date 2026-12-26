// The site's languages. English pages sit at the root, Japanese under /ja/.

export type Locale = "en" | "ja";

/** Narrows Astro.currentLocale, or an html lang attribute, to a site locale. */
export const toLocale = (value: string | undefined): Locale =>
  value === "ja" ? "ja" : "en";

/** The address of an English path in a locale. */
export const localePath = (locale: Locale, path: string) =>
  locale === "ja" ? `/ja${path}` : path;

/** The English path of a page in either language, with its trailing slash. */
export const englishPath = (pathname: string) =>
  pathname.replace(/^\/ja(?=\/|$)/, "").replace(/\/?$/, "/");
