import minDarkBase from "shiki/themes/min-dark.mjs";
import minLightBase from "shiki/themes/min-light.mjs";

/**
 * Code-block palettes: Shiki's min themes, with comments and docstrings in
 * the site's muted text colour so prose inside code stays readable.
 */

const isProse = (rule) => [rule.scope].flat().includes("comment");

const withProse = (base, colour) => ({
  ...base,
  tokenColors: base.tokenColors.map((rule) =>
    isProse(rule) ? { ...rule, settings: { foreground: colour } } : rule,
  ),
});

export const minDark = withProse(minDarkBase, "#a9b0bd");
export const minLight = withProse(minLightBase, "#545a66");
