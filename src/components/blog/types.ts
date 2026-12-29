import type { Locale } from "@/app/i18n/locale";

/** The fields the blog index needs for one post. Tags drive the filter. */
export interface BlogPostSummary {
  href: string;
  title: string;
  summary: string;
  tags: string[];
  /** The language the post is in. */
  language: Locale;
  /** Shown beside the title when the post is not in the page's language. */
  note?: string;
}

/** The tag filter's text, in the page's language. */
export interface FilterLabels {
  filter: string;
  filterLabel: string;
  clear: string;
}
