import { toLocale, type Locale } from "./locale";

// Text that browser scripts write into the page. It is separate from ui.ts so
// the scripts do not ship the whole interface.

const en = {
  results: (count: number, term: string) =>
    count === 0
      ? `No results for "${term}"`
      : `${count} ${count === 1 ? "result" : "results"} for "${term}"`,
  searchUnavailable:
    "Search is unavailable. It needs a built site, so run a build first.",
  enlargedImage: "Enlarged image",
  enlarge: (alt: string) => (alt ? `Enlarge image: ${alt}` : "Enlarge image"),
};

const ja: typeof en = {
  results: (count, term) =>
    count === 0
      ? `「${term}」に一致する結果はありません`
      : `「${term}」の検索結果 ${count}件`,
  searchUnavailable:
    "検索を利用できません。ビルド済みのサイトでのみ動作します。",
  enlargedImage: "拡大画像",
  enlarge: (alt) => (alt ? `画像を拡大：${alt}` : "画像を拡大"),
};

const TEXT: Record<Locale, typeof en> = { en, ja };

/** Read at each use, since a client-side page swap can change the language. */
export const scriptText = () => TEXT[toLocale(document.documentElement.lang)];
