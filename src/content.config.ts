import { defineCollection } from "astro:content";
import { file, glob } from "astro/loaders";
import { z } from "astro/zod";

/**
 * Animated pixel-art scene under a title. src is the animation and still the
 * frame shown to readers who ask for reduced motion, both paths under public/.
 */
const heroSchema = z.object({
  src: z.string(),
  still: z.string(),
  alt: z.string(),
  width: z.number(),
  height: z.number(),
});

const blogSchema = z.object({
  title: z.string(),
  summary: z.string(),
  tags: z.array(z.string()),
  categories: z.string(),
  draft: z.boolean().optional(),
  date: z.coerce.date(),
  /** The day of the last real change to the text. */
  updated: z.coerce.date().optional(),
  hero: heroSchema.optional(),
  /** A quote shown under the title, before the post begins. */
  epigraph: z
    .object({ text: z.string(), source: z.string().optional() })
    .optional(),
});

const blog = defineCollection({
  loader: glob({ pattern: "**/[^_]*.{md,mdx}", base: "./src/content/blog" }),
  schema: blogSchema,
});

const projectSchema = z.object({
  title: z.string(),
  company: z.string(),
  startDate: z.coerce.date(),
  endDate: z.coerce.date().optional(),
  /** The day the page covers the project up to, shown while ongoing. */
  updated: z.coerce.date().optional(),
  domain: z.string().optional(),
  /** The page description and the project card's text. */
  summary: z.string().optional(),
  /** The headline result, shown on the large project card. */
  outcome: z.string().optional(),
  image: z.string().optional(),
  /** Pixel-art thumbnail, 32×24, under public/sprites/projects/. */
  thumbnail: z.string().optional(),
  hero: heroSchema.optional(),
  technologies: z.array(z.string()),
  link: z.string().optional(),
  /** Lists the project ahead of unpinned ones on the projects page. */
  pinned: z.boolean().optional(),
});

const projects = defineCollection({
  loader: glob({
    pattern: "**/[^_]*.{md,mdx}",
    base: "./src/content/projects",
  }),
  schema: projectSchema,
});

/** Layout prototypes of project pages, served under /drafts in dev only. */
const drafts = defineCollection({
  loader: glob({
    pattern: "**/[^_]*.{md,mdx}",
    base: "./src/content/drafts",
  }),
  schema: projectSchema,
});

/** Dated entries on the Changelog page, one per era of the site. */
const changelog = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/changelog" }),
  schema: z.object({
    /** The dates the entry covers, as shown on the page. */
    period: z.string(),
    /** The last day of the period. Entries sort by it, newest first. */
    date: z.coerce.date(),
    draft: z.boolean().optional(),
  }),
});

/** Homepage copy. The body of home.md is the bio on the About page. */
const site = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/site" }),
  schema: z.object({
    name: z.string(),
    tagline: z.string(),
    intro: z.string(),
    /** The short bio under the homepage subtitle. */
    bio: z.string().optional(),
  }),
});

/** Degree modules, grouped by area. */
const modules = z
  .array(z.object({ area: z.string(), names: z.array(z.string()) }))
  .optional();

/** Roles and education on the About page timeline. */
const timeline = defineCollection({
  loader: file("./src/content/timeline.yaml"),
  schema: z.object({
    title: z.string(),
    organisation: z.string(),
    /** Path under public/, e.g. "/logos/npl.png". */
    logo: z.string().optional(),
    location: z.string(),
    start: z.coerce.date(),
    /** Omit for a current role. */
    end: z.coerce.date().optional(),
    description: z.string(),
    award: z.string().optional(),
    modules,
  }),
});

/*
 * Japanese text, under src/content/ja. Each entry shares its ID with an
 * English one and holds only the fields that are translated.
 */

const siteJa = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/ja/site" }),
  schema: z.object({
    name: z.string(),
    tagline: z.string(),
    intro: z.string(),
    bio: z.string().optional(),
  }),
});

const timelineJa = defineCollection({
  loader: file("./src/content/ja/timeline.yaml"),
  schema: z.object({
    title: z.string(),
    organisation: z.string(),
    award: z.string().optional(),
    modules,
  }),
});

const newsJa = defineCollection({
  loader: file("./src/content/ja/news.yaml"),
  schema: z.object({ text: z.string() }),
});

const blogJa = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/ja/blog" }),
  schema: blogSchema.partial().required({ title: true, summary: true }),
});

const changelogJa = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/ja/changelog" }),
  schema: z.object({ period: z.string() }),
});

const projectsJa = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/ja/projects" }),
  schema: projectSchema.partial().required({ title: true }),
});

/** News on the homepage. */
const news = defineCollection({
  loader: file("./src/content/news.yaml"),
  schema: z.object({
    text: z.string(),
    date: z.coerce.date(),
    /** A path on this site, e.g. "/projects/", or a full URL. */
    link: z.string().optional(),
    draft: z.boolean().optional(),
  }),
});

/** Papers listed on the homepage. */
const papers = defineCollection({
  loader: file("./src/content/papers.yaml"),
  schema: z.object({
    title: z.string(),
    venue: z.string(),
    year: z.number(),
    status: z.enum(["published", "preprint", "in-review", "in-prep"]),
    links: z
      .object({
        pdf: z.string(),
        arxiv: z.string(),
        doi: z.string(),
        code: z.string(),
        post: z.string(),
      })
      .partial()
      .optional(),
    draft: z.boolean().optional(),
  }),
});

/** Miscellaneous on the About page: PDFs, links and other writing. */
const misc = defineCollection({
  loader: file("./src/content/misc.yaml"),
  schema: z.object({
    title: z.string(),
    /** A file under public/, e.g. "/misc/paper.pdf", or a full URL. */
    link: z.string().regex(/^(\/|https?:\/\/)/),
    /** When it was written or added. Entries sort by it, newest first. */
    date: z.coerce.date(),
    /** Set for things by someone else. */
    by: z.string().optional(),
    note: z.string().optional(),
    draft: z.boolean().optional(),
  }),
});

export const collections = {
  news,
  papers,
  misc,
  changelog,
  blog,
  projects,
  drafts,
  site,
  timeline,
  siteJa,
  timelineJa,
  newsJa,
  projectsJa,
  blogJa,
  changelogJa,
};
