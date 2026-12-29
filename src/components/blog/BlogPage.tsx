import { createMemo, createSignal } from "solid-js";
import BlogList from "@/components/blog/BlogList";
import { FilterTagList } from "@/components/blog/FilterTagList";
import type { BlogPostSummary, FilterLabels } from "@/components/blog/types";

interface BlogPageProps {
  /** Newest first. */
  posts: BlogPostSummary[];
  allTags: string[];
  labels: FilterLabels;
}

export default function BlogPage(props: BlogPageProps) {
  const [selectedTags, setSelectedTags] = createSignal<string[]>([]);

  const isAllSelected = () => selectedTags().length === props.allTags.length;

  // No selection and a full selection both show every post.

  const filteredPosts = createMemo(() => {
    const tags = selectedTags();
    if (tags.length === 0 || isAllSelected()) return props.posts;

    return props.posts.filter((post) =>
      tags.every((tag) => post.tags.includes(tag)),
    );
  });

  const handleTagToggle = (tag: string) => {
    setSelectedTags((prev) =>
      prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag],
    );
  };

  // Counts follow the selection: each tag shows how many of the posts on
  // screen carry it, which is what selecting it next would leave.

  const tagCounts = createMemo(() => {
    const counts: Record<string, number> = {};
    for (const post of filteredPosts()) {
      for (const tag of post.tags) counts[tag] = (counts[tag] ?? 0) + 1;
    }
    return counts;
  });

  return (
    <div class="space-y-6">
      <FilterTagList
        tags={props.allTags}
        labels={props.labels}
        counts={tagCounts()}
        selectedTagsSignal={selectedTags}
        onTagToggle={handleTagToggle}
        onClear={() => setSelectedTags([])}
      />
      <hr class="border-[var(--color-border)]" />
      <BlogList posts={filteredPosts()} />
    </div>
  );
}
