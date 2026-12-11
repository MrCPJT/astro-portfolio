// @ts-check
import { defineConfig } from "astro/config";
import { unified } from "@astrojs/markdown-remark";
import mdx from "@astrojs/mdx";
import sitemap from "@astrojs/sitemap";
import solidJs from "@astrojs/solid-js";
import pagefind from "astro-pagefind";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import { rehypeCallouts } from "./src/app/utils/rehypeCallouts.mjs";
import { rehypeProjectSections } from "./src/app/utils/rehypeProjectSections.mjs";
import inlineEdit from "./src/app/inline-edit/integration.mjs";

// https://astro.build/config
export default defineConfig({
  site: "https://cpjt.dev",

  redirects: {
    "/resume": "/about",
  },

  // CSS goes inline in each page, so the first paint waits on no request.

  build: {
    format: "directory",
    inlineStylesheets: "always",
  },

  // Keeps the space between adjacent inline elements.

  compressHTML: true,

  integrations: [mdx(), sitemap(), solidJs(), pagefind(), inlineEdit()],
  markdown: {
    processor: unified({
      remarkPlugins: [remarkMath],
      rehypePlugins: [rehypeKatex, rehypeCallouts, rehypeProjectSections],
    }),

    // Both themes are emitted as CSS variables. global.css picks one by the
    // site theme and sets the block's background.

    shikiConfig: {
      themes: {
        light: "gruvbox-light-medium",
        dark: "gruvbox-dark-medium",
      },
      defaultColor: false,
      wrap: true,
    },
  },
});
