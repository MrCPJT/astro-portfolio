import { For } from "solid-js";
import { BlogCard } from "@/components/blog/BlogCard";
import type { BlogPostSummary } from "@/components/blog/types";

interface Props {
  posts: BlogPostSummary[];
}

export default function BlogList(props: Props) {
  return (
    <div class="grid grid-cols-1 gap-6">
      <For each={props.posts}>{(post) => <BlogCard post={post} />}</For>
    </div>
  );
}
