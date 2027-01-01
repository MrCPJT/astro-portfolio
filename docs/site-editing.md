# Minimal Site Editing Guide

Use this when you want to make small manual updates without hunting through the project.

## Common Details

- Home page name, tagline and intro: edit the frontmatter of `src/content/site/home.md`.
- News on the home page: add an entry to `src/content/news.yaml`, and its text to `src/content/ja/news.yaml` for the Japanese page.
- About page bio: edit the body of `src/content/site/home.md`.
- Roles and education on the About page: edit `src/content/timeline.yaml`.
- Degree modules: edit `modules` on the degree's entry in `timeline.yaml`, and in `src/content/ja/timeline.yaml` for the Japanese page. They fold under the degree, and `/about/#modules` links to them open.
- Organisation logos on the timeline: add a square PNG to `public/logos/` and set `logo` on the entry in `timeline.yaml`.
- About page layout and resume card: edit `src/pages/about.astro`. The card links to the PDF below, and `/resume` redirects to `/about`.
- Uploaded resume PDF: replace `public/resume/connor-tynan-resume.pdf`.
- Miscellaneous on the About page: add an entry to `src/content/misc.yaml`. Put PDFs in `public/misc/` and link to them as `/misc/<name>.pdf`, or link to a full URL. The section is hidden while nothing is published.
- Unpublished PDFs for that section: keep them in `public/misc/drafts/`, which git ignores, and set `draft: true` on the entry. To publish, move the PDF up to `public/misc/`, update `link` and remove `draft`.
- Header logo: edit `src/app/components/FoxLogo.astro` and its sprite strip `public/sprites/fox-logo.png`.
- Header keys: edit `src/app/layouts/Header.astro`. The keycap look is `.keycap` in `src/app/styles/global.css`, and the search and menu icons are grids in `src/app/components/PixelIcon.astro`.
- Footer pets: edit `src/app/components/FooterPets.astro` and the walk strips in `public/sprites/pets/`.
- Browser tab icons: replace `public/favicon.svg`, `public/favicon-32.png`, `public/favicon-96.png`, and `public/favicon-192.png`.
- Footer social links: edit `src/app/layouts/Footer.astro`.

## Content Collections

- Blog posts live in `src/content/blog/<post-slug>/index.md`.
- Project pages live in `src/content/projects/<project-slug>/index.md`.

Most content files start with frontmatter between `---` lines. Edit fields such as `title`, `summary`, `date`, `tags`, `technologies`, and `link` there.

## Local Check

Preview locally:

```bash
corepack pnpm run dev -- --host 127.0.0.1
```

Run the full check before deploying:

```bash
corepack pnpm run build
```

If the build passes, the site is in a good state to deploy.
