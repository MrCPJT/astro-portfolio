import { defineCollection, type SchemaContext } from "astro:content";
import { file, glob } from "astro/loaders";
import { z } from "astro/zod";

const blog = defineCollection({
  loader: glob({ pattern: "**/[^_]*.{md,mdx}", base: "./src/content/blog" }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    tags: z.array(z.string()),
    categories: z.string(),
    image: z.string().optional(),
    draft: z.boolean().optional(),
    date: z.coerce.date(),
    /** A quote shown under the title, before the post begins. */
    epigraph: z
      .object({ text: z.string(), source: z.string().optional() })
      .optional(),
  }),
});

const projectSchema = ({ image }: SchemaContext) =>
  z.object({
    title: z.string(),
    company: z.string(),
    startDate: z.coerce.date(),
    endDate: z.coerce.date().optional(),
    domain: z.string().optional(),
    summary: z.string().optional(),
    outcome: z.string().optional(),
    image: z.string().optional(),
    /** Pixel-art thumbnail, 32×24, under public/sprites/projects/. */
    thumbnail: z.string().optional(),
    highlights: z
      .array(
        z.object({
          src: image(),
          /** Dark-theme version of src. Without it, src sits on white in both themes. */
          srcDark: image().optional(),
          alt: z.string(),
          title: z.string(),
          caption: z.string(),
        }),
      )
      .max(4)
      .optional(),
    technologies: z.array(z.string()),
    link: z.string().optional(),
    /** Notebook layout: open sections, figures and equations in the text. */
    notebook: z.boolean().optional(),
    /**
     * Narrative layout: date, company and reading time under the title in
     * place of the summary, and each chart on a panel.
     */
    narrative: z.boolean().optional(),
    /** Pixel-art scene under the title, a path under public/. */
    hero: z
      .object({
        src: z.string(),
        alt: z.string(),
        width: z.number(),
        height: z.number(),
      })
      .optional(),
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
  papers,
  misc,
  changelog,
  blog,
  projects,
  drafts,
  site,
  timeline,
};
