---
title: "How I Built This Site"
summary: "Why I wanted a site of my own, where its pixel-art look comes from, and how building it with Claude Code let taste lead where front-end skill would have held me back."
date: 2026-05-31
updated: 2026-12-26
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

I have always loved the idea of having a personal website, all the way back to 2007 when a friend had his own, but always lacked the activation energy to get started. Then, from a desire to have somewhere to share my projects and writings, first attempts at a personal site were born. Each attempt taught me a little JavaScript, HTML and CSS, which I enjoyed, but I never had the time to learn front-end and UX design well enough to make a site that looked and felt how I wanted it to.

## Where it started

Astro Fox is a clean, dark developer blog, which you can see in its [live demo](https://jtfox.dev/). It ships with a home page, a blog, a short-form log, an about page, Pagefind search and Korean-first typography.

![The original Astro Fox theme home page, with a dark navy background, a fox logo and Home, Blog, Log and About links](./astrofox.jpg "The original theme, as shown on its live demo.")

This is an early version, with the first logo, an origami crane:

![The home page of this site in early October 2026, with a crane logo, an orange accent rule beside the name, and a career timeline](./current.jpg "The site in early October 2026.")

And this is how it looked a month later:

![The home page of this site in November 2026, with a pixel-art fox logo, an orange accent rule beside the name, and a career timeline that groups roles by organisation](./now.jpg "The site in November 2026, captured at tablet width.")

The bones are the same in all three, since the fixed header, the narrow reading column and the search button come from the theme. Almost everything on top of them changed, and it changed in small steps. The crane logo became a pixel-art fox, and the timeline now groups each role under its organisation. It has kept moving since. The colours are now cool grey and blue, the timeline sits on the About page, and a campfire scene has replaced the animals that walked along the footer.

## Comfy and cosy

The look I wanted was comfortable and cosy. That is where the first warm orange accent came from, because I love warm lighting, and it sat on a dark brown-grey rather than the cool navy the theme started with. The palette has since cooled to grey and blue.

The pixel art comes from two places. I've always loved nature, and I've always loved the pixel art in games like Terraria. The fox in the header, the campfire scene in the footer and the little thumbnail on each project card are all drawn pixel by pixel in that spirit.

Against that, the project pages are plain on purpose. Each one opens with a small animated scene, like the sketchbook at the top of this post, and from there the warmth stays in the frame and out of the way of the work.

## Taste first, code second

Most of this site was built in sessions with Claude Code, Anthropic's coding agent. I'm not a front-end developer by nature, and on my earlier attempts the programming was always the bottleneck. I would know what I wanted a page to feel like long before I could make it do that.

With an agent doing most of the typing, that order flipped. I could describe a palette, a layout or the flick of a tail, look at the result and push it closer to what I had in mind, without first spending a weekend learning how CSS grid behaves. It let me spend my time on the creative side, which is the part I was missing.

It is also one example of how much I now lean on agentic tools in general. Two of the projects on this site, Mina and Kintel, are agent pipelines of their own. Even the way I edit the site has changed. In development I can click any piece of text to rewrite it in place, or leave a comment on part of a page for Claude to pick up in its next session.

## Writing in a new register

Most of my writing at work goes into internal reports and the occasional paper, and those have firm conventions about structure and tone. Informal technical writing is newer to me, so this site is where I practise it.

What I want to get better at is being intentional, so that each explanation is clear and as short as it can be without losing a step. That goes for how I speak about my work too, not only for how I write about it.

## The build, briefly

For anyone who wants to do something similar, these are the changes that mattered most.

- **Fewer pages.** The theme came with Home, Blog, Log and About, and I briefly added Projects and Resume. Several overlapped, so at launch I cut back to give each page a single job. The header now reads Home, Writings, Projects and About.
- **Colour in one file.** The theme's Tailwind classes point at a handful of CSS custom properties, so recolouring the whole site meant editing `src/app/styles/global.css`. Dark mode redefines the same names, which means no component needs to know which theme is active.
- **Content as data.** Posts, projects, the homepage text and the career timeline are Astro content collections, and each one checks its fields against a schema when the site builds. A typo in a date fails the build before it can ship a broken card.
- **Notebooks become posts.** A small script runs `nbconvert` on a Jupyter notebook and turns it into a draft post with its figures, which I then edit down.
- **Search and comments without a server.** Pagefind indexes the built pages so search works on a static site, and Giscus stores comment threads as GitHub Discussions.
- **Previews before merging.** The site deploys on Vercel, and every pull request gets a preview link, so I can check a change on my phone before it goes live.

Starting from a theme was the right call, because it gave me a working layout, search and dark mode on the first day. If you try this yourself, decide what each page is for before you touch the colours, since most of my early colour changes were undone once I cut the page list down.
