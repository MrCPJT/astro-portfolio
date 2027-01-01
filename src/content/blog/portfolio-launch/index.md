---
title: "How I Built This Site"
summary: "Why I wanted a site of my own, where its pixel-art look comes from, and how building it with Claude Code let taste lead where front-end skill would have held me back."
date: 2026-05-31
updated: 2026-12-30
hero:
  src: "/figures/blog/portfolio-launch/hero.webp"
  still: "/figures/blog/portfolio-launch/hero.png"
  alt: "Two fox paws hold open a sketchbook showing a homepage layout and the pixel fox logo. An origami crane, pencils and a cup of tea sit on the desk."
  width: 368
  height: 88
tags: ["portfolio", "astro", "web design"]
categories: "meta"
draft: false
---

This site is a static Astro build that started life as the [Astro Fox](https://astro.build/themes/details/astro-fox/) theme by ChaeJune Lim. Working with agents has been instrumental in getting the site to where it is now and taught me a lot about the importance of taste along the way. This post talks a little about my motivations and taste in building it into what you see now!

---

## Why build one at all

I have always loved the idea of having a personal website, all the way back to 2007 when a friend had his own, but always lacked the activation energy to get started. Then, from a desire to have somewhere to share my projects and writings, first attempts at a personal site were born. Each attempt taught me a little JavaScript, HTML, and CSS, which I enjoyed, but I never had the time to learn front-end and UX design well enough to make a site that looked and felt how I wanted it to.

## Where it started

Astro Fox is a clean, dark developer blog, which you can see in its [live demo](https://jtfox.dev/), and it ships with a home page, a blog, a short-form log, an about page, Pagefind search, and typography designed around Korean text.

![The original Astro Fox theme home page, with a dark navy background, a fox logo and Home, Blog, Log and About links](./astrofox.jpg "The original theme, as shown on its live demo.")

By early October 2026 my own version had an origami crane for a logo, an orange accent, and a timeline of my career on the home page.

![The home page of this site in early October 2026, with a crane logo, an orange accent rule beside the name, and a career timeline](./current.jpg "The site in early October 2026.")

A month later the crane had given way to a pixel-art fox, and the timeline grouped each role under its organisation.

![The home page of this site in November 2026, with a pixel-art fox logo, an orange accent rule beside the name, and a career timeline that groups roles by organisation](./now.jpg "The site in November 2026, captured at tablet width.")

The fixed header, the narrow reading column, and the search button are the same in all three, because they come from the theme, but almost everything around them has changed in small steps. It has kept changing since the last of these pictures was taken, so the colours are now cool grey and blue, the timeline sits on the About page, and a campfire scene has replaced the animals that used to walk along the footer.

## Comfy and cosy

The look I wanted was comfortable and cosy, and because I love warm lighting, the first accent was a warm orange, set on a dark brown-grey in place of the cool navy that the theme started with. The palette has since cooled to grey and blue.

I have always loved nature, and I have always loved the pixel art in games like Terraria, so the fox in the header, the campfire scene in the footer, and the little thumbnail on each project card are all drawn pixel by pixel in that spirit. The project pages are plainer on purpose. Each one opens with a small animated scene, like the sketchbook at the top of this post, and the rest of the page is left to the work.

## Building with an agent

Most of this site was built in sessions with Claude Code, Anthropic's coding agent. I am not a front-end developer by nature, and on my earlier attempts the programming was always the bottleneck, since I would know what I wanted a page to feel like long before I could make it do that.

With an agent doing most of the typing, I could describe a palette, a layout, or the flick of a tail, look at the result, and push it closer to what I had in mind, without first spending a weekend learning how CSS grid behaves. That let me spend my time on the creative side, which is the part I had been missing.

The site is also one example of how much I now lean on agentic tools in general. Two of the projects on it, Mina and Kintel, are agent pipelines of their own, and even the way I edit the site has changed, because in development I can click any piece of text to rewrite it in place, or leave a comment on part of a page for Claude to pick up in its next session.

## Writing in a new register

Most of my writing at work goes into internal reports and the occasional paper, both of which have firm conventions about structure and tone. Informal technical writing is newer to me, and this site is where I practise it. What I want to get better at is being intentional, so that each explanation is clear and as short as it can be without losing a step, and that goes for how I speak about my work as much as for how I write about it.

## The build, briefly

For anyone who wants to do something similar, these are the changes that mattered most.

- **Fewer pages.** The theme came with Home, Blog, Log, and About, to which I briefly added Projects and Resume. Several of them overlapped, so at launch I cut back until each page had a single job, and the header now reads Home, Writings, Projects, and About.
- **Colour in one file.** The theme's Tailwind classes point at a handful of CSS custom properties, so recolouring the whole site meant editing one file, `src/app/styles/global.css`. Dark mode redefines the same names, which means that no component needs to know which theme is active.
- **Content as data.** Posts, projects, the homepage text, and the career timeline are Astro content collections, each of which checks its fields against a schema when the site builds. A typo in a date then fails the build before it can ship a broken card.
- **Notebooks as posts.** A small script runs `nbconvert` on a Jupyter notebook and turns it into a draft post with its figures, which I then edit down.
- **Search and comments without a server.** Pagefind indexes the built pages, so search works on a static site, and Giscus stores comment threads as GitHub Discussions.
- **Previews before merging.** The site deploys on Vercel, and every pull request gets a preview link, so I can check a change on my phone before it goes live.

Starting from a theme was the right call, because it gave me a working layout, search, and dark mode on the first day. Anyone trying the same thing should decide what each page is for before touching the colours, since most of my early colour changes were undone once I had cut the page list down.
