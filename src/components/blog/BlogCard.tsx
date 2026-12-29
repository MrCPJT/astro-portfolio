import { Show } from "solid-js";
import type { BlogPostSummary } from "./types";

interface BlogCardProps {
  post: BlogPostSummary;
}

export function BlogCard(props: BlogCardProps) {
  const { post } = props;

  return (
    <a
      href={post.href}
      class="surface-card group block rounded-lg border p-6 shadow-sm transition-transform duration-200 hover:-translate-y-1 hover:border-[var(--color-primary)] dark:shadow-none"
    >
      <h2 class="text-xl font-medium">
        <span lang={post.language}>{post.title}</span>
        <Show when={post.note}>
          <span class="ml-1.5 inline-block whitespace-nowrap rounded border border-[var(--color-border)] px-1 align-middle text-[0.6875rem] font-normal leading-normal text-[var(--color-text-muted)]">
            {post.note}
          </span>
        </Show>
      </h2>

      <p
        lang={post.language}
        class="reading-text mt-3 line-clamp-2 text-sm text-[var(--color-text-muted)]"
      >
        {post.summary}
      </p>
    </a>
  );
}
