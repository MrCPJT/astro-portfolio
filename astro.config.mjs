// @ts-check
import { defineConfig } from "astro/config";
import { unified } from "@astrojs/markdown-remark";
import mdx from "@astrojs/mdx";
import sitemap from "@astrojs/sitemap";
import solidJs from "@astrojs/solid-js";
import pagefind from "astro-pagefind";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import { minDark, minLight } from "./src/app/utils/codeThemes.mjs";
import { rehypeCallouts } from "./src/app/utils/rehypeCallouts.mjs";
import { rehypeFigures } from "./src/app/utils/rehypeFigures.mjs";
import { rehypeFootnoteLabels } from "./src/app/utils/rehypeFootnoteLabels.mjs";
import { rehypeHeadingIds } from "./src/app/utils/rehypeHeadingIds.mjs";
import { rehypeProjectSections } from "./src/app/utils/rehypeProjectSections.mjs";
import inlineEdit from "./src/app/inline-edit/integration.mjs";

// https://astro.build/config
export default defineConfig({
  site: "https://cpjt.dev",

  redirects: {
    "/resume": "/about/",
  },

  // English pages keep their addresses. Japanese ones sit under /ja/.

  i18n: { defaultLocale: "en", locales: ["en", "ja"] },

  // CSS goes inline in each page, so the first paint waits on no request.

  build: {
    format: "directory",
    inlineStylesheets: "always",
  },

  // The security policy blocks data: URLs, so no asset is inlined as one.

  vite: { build: { assetsInlineLimit: 0 } },

  // Keeps the space between adjacent inline elements.

  compressHTML: true,

  integrations: [
    mdx(),
    sitemap({
      i18n: { defaultLocale: "en", locales: { en: "en", ja: "ja" } },
    }),
    solidJs(),
    pagefind(),
    inlineEdit(),
  ],
  markdown: {
    processor: unified({
      remarkPlugins: [remarkMath],
      rehypePlugins: [
        rehypeKatex,
        rehypeCallouts,
        rehypeFigures,
        rehypeFootnoteLabels,
        rehypeHeadingIds,
        rehypeProjectSections,
      ],
    }),

    // Both themes are emitted as CSS variables, and global.css picks one by
    // the site theme. Lines never soft-wrap, so indentation always holds.

    shikiConfig: {
      themes: {
        light: minLight,
        dark: minDark,
      },
      defaultColor: false,
      wrap: false,
    },
  },
});
