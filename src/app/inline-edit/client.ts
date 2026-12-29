/**
 * Inline editor overlay, loaded only under `astro dev`.
 *
 * Fields (`data-edit-path`) are edited in place as plain text. Blocks inside
 * a markdown body (`data-edit-body`) open as their markdown source.
 * Saving writes the file; the dev server then reloads the page.
 * Alt-click, or selecting text, leaves a comment for Claude instead.
 */

import { call, isOn, message, setOn } from "./api";
import { commentStyle, openComposer, renderPins } from "./comments-ui";

const SCROLL_KEY = "inline-edit:scroll";

let busy = false;

// Toolbar and messages

const STYLE = `
.ie-on [data-edit-path], .ie-on [data-edit-body] > :not(section),
.ie-on [data-edit-body] section > * {
  cursor: text; border-radius: 3px; transition: outline-color 0.1s;
  outline: 1px dashed transparent; outline-offset: 3px;
}
.ie-on [data-edit-path]:hover, .ie-on [data-edit-body] > :not(section):hover,
.ie-on [data-edit-body] section > :hover { outline-color: var(--color-primary); }
.ie-editing { outline: 2px solid var(--color-primary) !important; outline-offset: 3px; }
.ie-source {
  display: block; width: 100%; margin: 0.5rem 0; padding: 0.6rem 0.75rem;
  font: 0.9rem/1.55 ui-monospace, SFMono-Regular, Menlo, monospace;
  color: var(--color-text); background: var(--color-surface);
  border: 2px solid var(--color-primary); border-radius: 6px; resize: vertical;
}
.ie-bar {
  position: fixed; left: 1rem; bottom: 1rem; z-index: 9999; display: flex;
  gap: 0.5rem; align-items: center; font: 500 0.8rem/1 system-ui, sans-serif;
}
.ie-bar button {
  padding: 0.5rem 0.8rem; border-radius: 999px; cursor: pointer;
  color: var(--color-text); background: var(--color-surface);
  border: 1px solid var(--color-border); box-shadow: 0 2px 8px rgb(0 0 0 / 0.15);
}
.ie-on .ie-bar button {
  color: var(--color-primary-contrast); background: var(--color-primary);
  border-color: var(--color-primary);
}
.ie-msg {
  padding: 0.45rem 0.7rem; border-radius: 6px; color: var(--color-text);
  background: var(--color-surface); border: 1px solid var(--color-border);
}
.ie-msg[data-error] { color: #fff; background: #b42318; border-color: #b42318; }
`;

function mountBar() {
  if (!document.getElementById("ie-style")) {
    const style = document.createElement("style");
    style.id = "ie-style";
    style.textContent = STYLE + commentStyle;
    document.head.append(style);
  }
  document.documentElement.classList.toggle("ie-on", isOn());
  if (document.querySelector(".ie-bar")) return;

  const bar = document.createElement("div");
  bar.className = "ie-bar ie-ui";
  const toggle = document.createElement("button");
  toggle.type = "button";
  const label = () => (toggle.textContent = isOn() ? "Editing" : "Edit");
  label();
  toggle.addEventListener("click", () => {
    setOn(!isOn());
    label();
    if (isOn()) message("Click outlined text to edit. Alt-click to comment.");
  });
  bar.append(toggle);
  document.body.append(bar);
}

// Saving

async function save(route: string, body: object) {
  busy = true;
  try {
    await call(route, body);
    sessionStorage.setItem(SCROLL_KEY, String(window.scrollY));
    message("Saved");

    // The dev server reloads on content changes; this covers a missed one.

    setTimeout(() => location.reload(), 1500);
    return true;
  } catch (error) {
    message((error as Error).message, true);
    return false;
  } finally {
    busy = false;
  }
}

function restoreScroll() {
  const y = sessionStorage.getItem(SCROLL_KEY);
  if (y === null) return;
  sessionStorage.removeItem(SCROLL_KEY);
  requestAnimationFrame(() => window.scrollTo(0, Number(y)));
}

// Fields

async function editField(el: HTMLElement) {
  const file = el.dataset.editFile!;
  const path = JSON.parse(el.dataset.editPath!);
  const { value: expected } = await call<{ value: string }>("/field/read", {
    file,
    path,
  });

  const rendered = el.innerHTML;
  let done = false;

  const finish = async (commit: boolean) => {
    if (done) return;
    done = true;
    el.removeAttribute("contenteditable");
    el.classList.remove("ie-editing");

    const value = (el.textContent ?? "").trim();
    if (commit && value !== expected) {
      if (await save("/field/write", { file, path, expected, value })) return;
    }
    el.innerHTML = rendered;
  };

  el.textContent = expected;
  el.setAttribute("contenteditable", "plaintext-only");
  el.classList.add("ie-editing");
  el.focus();
  getSelection()?.selectAllChildren(el);
  getSelection()?.collapseToEnd();

  el.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      finish(true);
    } else if (event.key === "Escape") {
      finish(false);
    }
  });

  // Releasing the space key inside a <summary> would also fold its entry.

  el.addEventListener("keyup", (event) => {
    if (event.key === " ") event.preventDefault();
  });
  el.addEventListener("blur", () => finish(true), { once: true });
}

// Markdown blocks

type Block = { index: number; start: number; end: number; text: string };

async function editBlock(target: HTMLElement, container: HTMLElement) {
  const file = container.dataset.editBody!;

  // Candidates run from the clicked element out to the container.

  const chain: HTMLElement[] = [];
  for (let el: HTMLElement | null = target; el && el !== container;) {
    chain.push(el);
    el = el.parentElement;
  }
  const block = await call<Block>("/block/find", {
    file,
    candidates: chain.map((el) => el.textContent ?? ""),
  });
  const el = chain[block.index];

  const area = document.createElement("textarea");
  area.className = "ie-source";
  area.value = block.text;
  area.spellcheck = true;
  const fit = () => {
    area.style.height = "auto";
    area.style.height = `${area.scrollHeight + 4}px`;
  };
  area.addEventListener("input", fit);

  let done = false;
  const finish = async (commit: boolean) => {
    if (done) return;
    done = true;
    if (commit && area.value.trim() !== block.text.trim()) {
      const ok = await save("/block/write", {
        file,
        start: block.start,
        end: block.end,
        expected: block.text,
        text: area.value,
      });
      if (ok) return;
    }
    area.remove();
    el.hidden = false;
  };

  area.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) {
      event.preventDefault();
      finish(true);
    } else if (event.key === "Escape") {
      finish(false);
    }
  });
  area.addEventListener("blur", () => finish(true));

  el.hidden = true;
  el.after(area);
  fit();
  area.focus();
}

// Click routing

document.addEventListener(
  "click",
  (event) => {
    if (!isOn() || busy) return;
    const target = event.target as HTMLElement;
    if (target.closest(".ie-ui, .ie-source, [contenteditable]")) return;

    if (event.altKey) {
      event.preventDefault();
      event.stopPropagation();
      openComposer(target);
      return;
    }

    // A drag that selected text ends in a click; leave it for commenting.

    if (!getSelection()?.isCollapsed) return;

    const field = target.closest<HTMLElement>("[data-edit-path]");
    const body = target.closest<HTMLElement>("[data-edit-body]");
    if (!field && !body) return;

    event.preventDefault();
    event.stopPropagation();

    const start = field ? editField(field) : editBlock(target, body!);
    start.catch((error) => message((error as Error).message, true));
  },
  true,
);

document.addEventListener("astro:page-load", () => {
  mountBar();
  renderPins();
  restoreScroll();
});
mountBar();
renderPins();
