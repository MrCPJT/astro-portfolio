import type { Locale } from "@/app/i18n/locale";

const WORDS_PER_MINUTE = 200;

// Japanese has no spaces between words, so its text counts by character.

const CHARACTERS_PER_MINUTE = 500;
const JAPANESE = /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}ー々]/gu;

const wordCount = (text: string) =>
  text.split(/\s+/).filter((word) => word.length > 0).length;

export default function readingTime(
  content: string,
  locale: Locale = "en",
): string {
  if (locale === "en") {
    const minutes = Math.ceil(wordCount(content) / WORDS_PER_MINUTE);
    return `${Math.max(1, minutes)} min read`;
  }

  const characters = content.match(JAPANESE)?.length ?? 0;

  // What is left is Latin text and numbers. Punctuation is not a word.

  const rest = content.replace(JAPANESE, " ").replace(/[^\p{L}\p{N}]+/gu, " ");
  const minutes = Math.ceil(
    characters / CHARACTERS_PER_MINUTE + wordCount(rest) / WORDS_PER_MINUTE,
  );
  return `約${Math.max(1, minutes)}分で読めます`;
}
