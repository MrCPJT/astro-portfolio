import type { BlogPostSummary } from "./types";

interface BlogCardProps {
  post: BlogPostSummary;
}

export function BlogCard(props: BlogCardProps) {
  const { post } = props;

  return (
    <a
      href={`/blog/${post.slug}/`}
      class="surface-card group block rounded-lg border p-6 shadow-sm transition-transform duration-200 hover:-translate-y-1 hover:border-[var(--color-primary)] dark:shadow-none"
    >
      <h2 class="text-xl font-medium">{post.title}</h2>

      <p class="reading-text mt-3 line-clamp-2 text-sm text-[var(--color-text-muted)]">
        {post.summary}
      </p>
    </a>
  );
}
