/** The fields the blog index needs for one post. Tags drive the filter. */
export interface BlogPostSummary {
  slug: string;
  title: string;
  summary: string;
  tags: string[];
}
