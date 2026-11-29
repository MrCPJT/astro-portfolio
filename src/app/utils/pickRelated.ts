// FNV-1a. It gives each pair of entries a fixed number that looks random, so
// the order is shuffled per page but the same on every build.

function hash(text: string) {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

/**
 * Picks entries to offer after `current`. Entries sharing the most tags come
 * first. Ties, and entries sharing no tag, fall in shuffled order.
 */
export function pickRelated<T extends { id: string }>(
  current: T,
  entries: T[],
  tagsOf: (entry: T) => string[],
  limit = 3,
) {
  const tags = new Set(tagsOf(current));

  return entries
    .filter((entry) => entry.id !== current.id)
    .map((entry) => ({
      entry,
      shared: tagsOf(entry).filter((tag) => tags.has(tag)).length,
      shuffle: hash(`${current.id}:${entry.id}`),
    }))
    .sort((a, b) => b.shared - a.shared || a.shuffle - b.shuffle)
    .slice(0, limit)
    .map(({ entry }) => entry);
}
