import type { Locale } from "@/app/i18n/locale";
import { UI } from "@/app/i18n/ui";

const format = (
  date: Date,
  locale: Locale,
  options: Intl.DateTimeFormatOptions,
) =>
  new Intl.DateTimeFormat(UI[locale].dateLocale, {
    ...options,
    timeZone: "UTC",
  }).format(date);

/** Formats a day such as "31 May 2026", or "2026年5月31日" in Japanese. */
export const formatDate = (date: Date, locale: Locale) =>
  format(date, locale, { day: "numeric", month: "short", year: "numeric" });

/**
 * Formats a day in full, such as "26 December 2026", for use in a sentence.
 * Its spaces do not break, so the date stays on one line.
 */
export const formatFullDate = (date: Date, locale: Locale) =>
  format(date, locale, {
    day: "numeric",
    month: "long",
    year: "numeric",
  }).replaceAll(" ", "\u00a0");

const month = (date: Date, locale: Locale) =>
  format(date, locale, { month: "short" });

const monthYear = (date: Date, locale: Locale) =>
  format(date, locale, { month: "short", year: "numeric" });

/** Joins the two ends of a period as each language writes a range. */
export const joinPeriod = (start: string, end: string, locale: Locale) =>
  locale === "ja" ? `${start}〜${end}` : `${start} – ${end}`;

/**
 * Formats a project period such as "Nov – Dec 2023" or "Sept 2022 – May 2023",
 * or "2023年11月〜12月" in Japanese.
 */
export function formatPeriod(
  start: Date,
  end?: Date,
  locale: Locale = "en",
): string {
  if (!end) {
    return joinPeriod(monthYear(start, locale), UI[locale].present, locale);
  }

  const sameYear = start.getUTCFullYear() === end.getUTCFullYear();

  if (sameYear && start.getUTCMonth() === end.getUTCMonth()) {
    return monthYear(start, locale);
  }

  // The shared year is written once, on the end that comes last in English and
  // first in Japanese.

  if (sameYear && locale === "ja") {
    return joinPeriod(monthYear(start, locale), month(end, locale), locale);
  }

  return joinPeriod(
    sameYear ? month(start, locale) : monthYear(start, locale),
    monthYear(end, locale),
    locale,
  );
}
