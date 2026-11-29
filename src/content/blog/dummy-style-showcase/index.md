---
title: "Style Showcase: Everything a Post Can Do"
summary: "Dummy post that uses every piece of formatting a blog post supports, from epigraphs to footnotes."
date: 2026-11-29
tags: ["portfolio", "web design"]
categories: "dummy"
draft: true
epigraph:
  text: "The epigraph is set in the frontmatter and sits under the title, before the post begins."
  source: "The epigraph field, with an optional source"
---

Dummy post. It exists to show each piece of formatting a post can use, and it stays a draft so it never ships. The title, the reading time, the tags and the epigraph above all come from the frontmatter.

## Text

A paragraph can carry **bold text**, _italic text_, **_both at once_**, ~~struck-through text~~, `inline code` and [a link to the blog index](/blog). A bare address such as https://cpjt.dev turns into a link without any markup.

Keyboard keys use the `kbd` tag, so <kbd>Ctrl</kbd> + <kbd>K</kbd> opens search. Text can also sit <sub>below</sub> or <sup>above</sup> the line.

A line that ends with two spaces  
breaks without starting a new paragraph.

## Headings

Markdown has six heading levels, one per `#`. The post's title is the page's first-level heading, so real posts start their sections at the second level. All six are shown here so each can be judged.

# First level heading

A first-level heading inside the body is larger and heavier than the post's own title above. Real posts leave this level to the title.

## Second level heading

Second-level headings name the main sections of a post. Every section heading in this post is one.

### Third level heading

Third-level headings split a section into parts.

#### Fourth level heading

Fourth-level headings are the deepest that still read clearly as headings.

##### Fifth level heading

Fifth-level headings have no style of their own. They come out at body size and weight, and only the sans font sets them apart.

###### Sixth level heading

Sixth-level headings are the same. Neither is worth using in a post.

## Quotes

> A blockquote sets a passage apart from the text around it.
>
> It can run to several paragraphs, and it can hold **bold**, _italic_ and `code`.

> A quote can also name where it came from.
>
> – A source line, written as the quote's last paragraph

## Callouts

A blockquote that opens with a marker becomes a callout. The markers are `[!NOTE]`, `[!TIP]`, `[!WARNING]` and `[!QUESTION]`.

> [!NOTE]
> A note adds context the reader can skip without losing the thread.

> [!TIP]
> A tip offers a shortcut, such as running `corepack pnpm run dev` to preview a draft.

> [!WARNING]
> A warning flags something that can go wrong. It can run to several paragraphs.
>
> It can also hold **bold**, _italic_, `code` and lists.

## Questions

A question block states a question and then answers it. The first paragraph is the question, and the paragraphs after it are the answer.

> [!QUESTION]
> How much of a leaderboard gap is noise?
>
> Less than it looks. Two submissions a few thousandths apart on the public split often swap places on the private one, because each split is a small sample of the same test set.

## Lists

Unordered lists nest:

- Search
- Screening
  - Title and abstract
  - Full text
- Extraction

Ordered lists number themselves:

1. Write the brief.
2. Run the search.
3. Screen the results.

Task lists show what is done:

- [x] Draft the post
- [x] Add the figures
- [ ] Publish

## Code

A fenced block names its language and gets syntax highlighting. Long lines wrap instead of scrolling.

```python
import numpy as np


def interval(samples: np.ndarray, level: float = 0.95) -> tuple[float, float]:
    """Return the central interval that holds `level` of the samples."""
    tail = (1 - level) / 2
    low, high = np.quantile(samples, [tail, 1 - tail])
    return float(low), float(high)


print(interval(np.random.default_rng(0).normal(size=10_000)))
```

Shell commands work the same way:

```bash
corepack pnpm run dev
```

A `diff` block marks lines added and removed:

```diff
- const recentPosts = posts.slice(0, 3);
+ const recentPosts = posts.slice(0, 5);
```

A block with no language, or with `text`, stays plain:

```text
src/content/blog/my-first-post/index.md
```

## Maths

Inline maths sits between single dollar signs, so $\hat{y} = f_\theta(x)$ runs with the text. A display equation sits between double dollar signs on their own lines:

$$
u_c^2(y) = \sum_{i=1}^{N} \left( \frac{\partial f}{\partial x_i} \right)^2 u^2(x_i)
$$

A long display equation scrolls sideways on a narrow screen instead of breaking the page.

## Tables

Columns can align left, centre or right.

| Stage      |    Agent     | Papers in | Papers out |
| :--------- | :----------: | --------: | ---------: |
| Search     | paper-finder |         0 |        412 |
| Screening  |   screener   |       412 |         96 |
| Extraction |  extractor   |        96 |         88 |

## Images

An image takes alt text and a path. A file beside the post uses a relative path, and a file under `public/` uses a path from the site root.

![The site's social card, showing the name Connor Tynan and the pixel-art fox](/og-card.png)

_A caption is a line of italic text straight after the image._

## Footnotes

A claim can point to a footnote.[^first] Footnotes are numbered in the order they appear, whatever their labels say.[^note]

[^first]: The footnote text sits at the foot of the post, with a link back to where it was cited.

[^note]: A footnote can hold `code`, **bold** and [links](/blog) too.

## Folded sections

A `details` block hides its contents until the reader opens it. Leave a blank line after the `summary` so the Markdown inside still renders.

<details>
<summary>Show the full configuration</summary>

```json
{
  "rounds": 3,
  "screen": { "threshold": 6, "recheck": 0.1 },
  "snowball": { "levels": 2 }
}
```

</details>

## Dividers

Three dashes on their own line draw a rule.

---

The text carries on below it.
