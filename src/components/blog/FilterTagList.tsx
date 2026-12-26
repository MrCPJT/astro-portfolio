import { For, Show, type Accessor } from "solid-js";
import type { FilterLabels } from "@/components/blog/types";

interface FilterTagListProps {
  tags: string[];
  labels: FilterLabels;
  /** Posts on screen carrying each tag. A tag left out matches none. */
  counts: Record<string, number>;
  selectedTagsSignal: Accessor<string[]>;
  onTagToggle: (tag: string) => void;
  onClear: () => void;
}

// A matrix of tag toggles. Equal-width cells fill each row, so the tags line
// up in columns at any width. A tag that no post on screen carries cannot
// combine with the selection, so it dims, drops its count and stops taking
// clicks.

export function FilterTagList(props: FilterTagListProps) {
  const isSelected = (tag: string) => props.selectedTagsSignal().includes(tag);
  const isAvailable = (tag: string) => (props.counts[tag] ?? 0) > 0;

  return (
    <div>
      <div class="mb-2 flex items-baseline justify-between text-sm">
        <p class="text-[var(--color-text-muted)]">{props.labels.filter}</p>
        <Show when={props.selectedTagsSignal().length > 0}>
          <button
            type="button"
            class="link-accent hover:underline"
            onClick={props.onClear}
          >
            {props.labels.clear}
          </button>
        </Show>
      </div>

      <div
        class="grid grid-cols-[repeat(auto-fill,minmax(9.5rem,1fr))] gap-2"
        role="group"
        aria-label={props.labels.filterLabel}
      >
        <For each={props.tags}>
          {(tag) => (
            <button
              type="button"
              aria-pressed={isSelected(tag)}
              disabled={!isAvailable(tag)}
              onClick={() => props.onTagToggle(tag)}
              class={`flex items-center justify-between gap-2 rounded border px-3 py-1.5 text-left text-sm transition-colors ${
                isSelected(tag)
                  ? "border-[var(--color-primary)] bg-[var(--color-primary)] text-[var(--color-primary-contrast)]"
                  : isAvailable(tag)
                    ? "border-[var(--color-border)] bg-[var(--color-surface)] text-[var(--color-text)] hover:border-[var(--color-primary)]"
                    : "cursor-default border-[var(--color-border)] text-[var(--color-text-muted)] opacity-50"
              }`}
            >
              <span class="truncate">{tag}</span>
              <Show when={isAvailable(tag)}>
                <span class="text-xs opacity-70">{props.counts[tag]}</span>
              </Show>
            </button>
          )}
        </For>
      </div>
    </div>
  );
}
