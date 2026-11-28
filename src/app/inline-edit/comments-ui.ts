/**
 * Comment overlay: a composer for new comments and numbered pins for
 * existing ones. Comments go to the queue that /site-comments works through.
 */

import { call, isOn, message, setOn } from "./api";

type Status = "open" | "question" | "resolved";

type Anchor = {
  selector: string;
  text: string;
  tag: string;
  file?: string;
  path?: (string | number)[];
  block?: string;
};

type Comment = {
  id: number;
  status: Status;
  page: string;
  anchor: Anchor;
  quote?: string;
  thread: { from: "you" | "claude"; text: string; at: string }[];
};

const STATUS_LABEL: Record<Status, string> = {
  open: "Waiting on Claude",
  question: "Claude has a question",
  resolved: "Done",
};

export const commentStyle = `
.ie-pins { display: none; }
.ie-on .ie-pins { display: block; }
.ie-pin {
  position: absolute; z-index: 9998; width: 1.5rem; height: 1.5rem;
  border-radius: 999px 999px 999px 2px; cursor: pointer; border: 2px solid #fff;
  font: 700 0.7rem/1 system-ui, sans-serif; color: #fff;
  box-shadow: 0 2px 6px rgb(0 0 0 / 0.3);
}
.ie-pin[data-status="open"] { background: var(--color-primary); }
.ie-pin[data-status="question"] { background: #b45309; }
.ie-pin[data-status="resolved"] { background: #15803d; }
.ie-bar .ie-pin { position: static; }
.ie-pop {
  position: absolute; z-index: 10000; width: min(22rem, 90vw); padding: 0.75rem;
  font: 0.85rem/1.45 system-ui, sans-serif; color: var(--color-text);
  background: var(--color-surface); border: 1px solid var(--color-border);
  border-radius: 8px; box-shadow: 0 8px 24px rgb(0 0 0 / 0.25);
}
.ie-pop header { display: flex; justify-content: space-between; gap: 0.5rem;
  margin-bottom: 0.5rem; color: var(--color-text-muted); font-size: 0.75rem; }
.ie-pop blockquote { margin: 0 0 0.5rem; padding-left: 0.5rem; font-style: italic;
  border-left: 3px solid var(--color-primary); color: var(--color-text-muted); }
.ie-pop p { margin: 0 0 0.4rem; white-space: pre-wrap; }
.ie-pop p b { color: var(--color-text-muted); font-weight: 600; }
.ie-pop textarea { width: 100%; min-height: 4.5rem; margin: 0.25rem 0 0.5rem;
  padding: 0.4rem 0.5rem; font: inherit; color: var(--color-text);
  background: var(--color-background); border: 1px solid var(--color-border);
  border-radius: 6px; resize: vertical; }
.ie-pop .ie-actions { display: flex; justify-content: flex-end; gap: 0.4rem; }
.ie-pop button { padding: 0.3rem 0.7rem; border-radius: 6px; cursor: pointer;
  border: 1px solid var(--color-border); background: var(--color-surface);
  color: var(--color-text); }
.ie-pop button[data-primary] { color: var(--color-primary-contrast);
  background: var(--color-primary); border-color: var(--color-primary); }
.ie-select-btn {
  position: absolute; z-index: 10000; padding: 0.3rem 0.6rem; border-radius: 6px;
  font: 600 0.75rem/1 system-ui, sans-serif; cursor: pointer;
  color: var(--color-primary-contrast); background: var(--color-primary);
  border: none; box-shadow: 0 2px 8px rgb(0 0 0 / 0.25);
}
`;

const page = () => location.pathname.replace(/(.)\/$/, "$1");
const squash = (text: string) => text.replace(/\s+/g, " ").trim();

function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  props: Record<string, unknown> = {},
  ...children: (Node | string)[]
): HTMLElementTagNameMap[K] {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

// Anchors

function selectorFor(target: Element): string {
  const parts: string[] = [];
  for (
    let node: Element | null = target;
    node && node !== document.body;
    node = node.parentElement
  ) {
    if (node.id) {
      parts.unshift(`#${CSS.escape(node.id)}`);
      return parts.join(" > ");
    }
    const tag = node.tagName.toLowerCase();
    const siblings = [...(node.parentElement?.children ?? [])].filter(
      (sibling) => sibling.tagName === node!.tagName,
    );
    parts.unshift(
      siblings.length > 1
        ? `${tag}:nth-of-type(${siblings.indexOf(node) + 1})`
        : tag,
    );
  }
  return ["body", ...parts].join(" > ");
}

/** Where a comment points, with source details when the text is editable. */
async function anchorFor(target: HTMLElement): Promise<Anchor> {
  const anchor: Anchor = {
    selector: selectorFor(target),
    text: squash(target.textContent ?? "").slice(0, 160),
    tag: target.tagName.toLowerCase(),
  };

  const field = target.closest<HTMLElement>("[data-edit-path]");
  const body = target.closest<HTMLElement>("[data-edit-body]");
  if (field) {
    anchor.file = field.dataset.editFile;
    anchor.path = JSON.parse(field.dataset.editPath!);
  } else if (body) {
    anchor.file = body.dataset.editBody;
    const chain: string[] = [];
    for (let node: Element | null = target; node && node !== body;) {
      chain.push(node.textContent ?? "");
      node = node.parentElement;
    }
    try {
      const block = await call<{ text: string }>("/block/find", {
        file: anchor.file,
        candidates: chain,
      });
      anchor.block = block.text;
    } catch {
      // The file alone is still a useful pointer.
    }
  }
  return anchor;
}

/**
 * The anchored element. An editable field is found by its source address,
 * which survives edits to its text; anything else by selector and text.
 */
function locate(anchor: Anchor): Element | null {
  if (anchor.path) {
    const path = JSON.stringify(anchor.path);
    const field = [
      ...document.querySelectorAll<HTMLElement>("[data-edit-path]"),
    ].find(
      (node) =>
        node.dataset.editFile === anchor.file && node.dataset.editPath === path,
    );
    if (field) return field;
  }

  const start = anchor.text.slice(0, 40);
  const matches = (node: Element | null) =>
    !!node && squash(node.textContent ?? "").startsWith(start);

  const direct = document.querySelector(anchor.selector);
  if (matches(direct)) return direct;
  return [...document.querySelectorAll(anchor.tag)].find(matches) ?? null;
}

// Popovers

function closePopovers() {
  document
    .querySelectorAll(".ie-pop, .ie-select-btn")
    .forEach((n) => n.remove());
  document
    .querySelectorAll(".ie-editing:not([contenteditable])")
    .forEach((n) => n.classList.remove("ie-editing"));
}

/** Puts a popover under a rect, kept inside the viewport's width. */
function place(node: HTMLElement, rect: DOMRect) {
  node.style.top = `${rect.bottom + scrollY + 6}px`;
  document.body.append(node);
  const right = document.documentElement.clientWidth - node.offsetWidth - 8;
  node.style.left = `${Math.max(8, Math.min(rect.left, right)) + scrollX}px`;
}

function keys(area: HTMLTextAreaElement, submit: () => void) {
  area.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) {
      event.preventDefault();
      submit();
    } else if (event.key === "Escape") {
      closePopovers();
    }
  });
}

export function openComposer(target: HTMLElement, quote = "") {
  closePopovers();
  target.classList.add("ie-editing");

  const area = el("textarea", { placeholder: "What should change?" });
  const close = closePopovers;
  const submit = async () => {
    const note = area.value.trim();
    if (!note) return;
    try {
      const comment = await call<Comment>("/comments/add", {
        page: page(),
        anchor: await anchorFor(target),
        quote,
        note,
      });
      close();
      message(`Comment #${comment.id} added`);
      renderPins();
    } catch (error) {
      message((error as Error).message, true);
    }
  };
  keys(area, submit);

  const pop = el(
    "div",
    { className: "ie-pop ie-ui" },
    el(
      "header",
      {},
      el("span", {}, "New comment for Claude"),
      el("span", {}, "⌘↵ to save"),
    ),
    ...(quote ? [el("blockquote", {}, quote)] : []),
    area,
    el(
      "div",
      { className: "ie-actions" },
      el("button", { type: "button", onclick: close }, "Cancel"),
      el("button", { type: "button", onclick: submit }, "Comment"),
    ),
  );
  pop.querySelector<HTMLElement>("button:last-child")!.dataset.primary = "";
  place(pop, target.getBoundingClientRect());
  area.focus();
}

function openThread(comment: Comment, pin: HTMLElement) {
  closePopovers();

  const area = el("textarea", {
    placeholder: comment.status === "question" ? "Answer Claude" : "Reply",
  });
  const act = async (route: string, body: object, done: string) => {
    try {
      await call(route, { id: comment.id, ...body });
      closePopovers();
      message(done);
      renderPins();
    } catch (error) {
      message((error as Error).message, true);
    }
  };
  const reply = () =>
    area.value.trim() &&
    act("/comments/reply", { text: area.value }, "Sent back to Claude");
  keys(area, reply);

  const pop = el(
    "div",
    { className: "ie-pop ie-ui" },
    el(
      "header",
      {},
      el("span", {}, `#${comment.id}`),
      el("span", {}, STATUS_LABEL[comment.status]),
    ),
    ...(comment.quote ? [el("blockquote", {}, comment.quote)] : []),
    ...comment.thread.map((entry) =>
      el(
        "p",
        {},
        el("b", {}, entry.from === "you" ? "You: " : "Claude: "),
        entry.text,
      ),
    ),
    area,
    el(
      "div",
      { className: "ie-actions" },
      el(
        "button",
        {
          type: "button",
          onclick: () =>
            act("/comments/delete", {}, `Comment #${comment.id} removed`),
        },
        comment.status === "resolved" ? "Dismiss" : "Delete",
      ),
      el("button", { type: "button", onclick: reply }, "Reply"),
    ),
  );
  pop.querySelector<HTMLElement>("button:last-child")!.dataset.primary = "";
  place(pop, pin.getBoundingClientRect());
}

// Pins

let shown = "";

export async function renderPins(force = true) {
  let comments: Comment[];
  try {
    comments = await call<Comment[]>("/comments/list", { page: page() });
  } catch {
    return;
  }

  const key = JSON.stringify(comments);
  if (!force && key === shown) return;
  shown = key;

  document.querySelector(".ie-pins")?.remove();
  document.querySelectorAll(".ie-bar .ie-pin").forEach((n) => n.remove());
  const layer = el("div", { className: "ie-pins ie-ui" });
  const bar = document.querySelector(".ie-bar");

  for (const comment of comments) {
    const pin = el("button", {
      type: "button",
      className: "ie-pin ie-ui",
      title: `#${comment.id}: ${STATUS_LABEL[comment.status]}`,
      textContent: String(comment.id),
    });
    pin.dataset.status = comment.status;
    pin.addEventListener("click", (event) => {
      event.stopPropagation();
      if (!isOn()) setOn(true);
      openThread(comment, pin);
    });

    // Comments whose element has gone sit in the toolbar instead.

    const target = locate(comment.anchor);
    if (target) {
      const rect = target.getBoundingClientRect();
      pin.style.left = `${rect.right + scrollX + 4}px`;
      pin.style.top = `${rect.top + scrollY - 10}px`;
      layer.append(pin);
    } else {
      bar?.append(pin);
    }
  }
  document.body.append(layer);
}

// Text selection

document.addEventListener("mouseup", (event) => {
  if (!isOn() || (event.target as Element).closest?.(".ie-ui")) return;

  setTimeout(() => {
    document.querySelector(".ie-select-btn")?.remove();
    const selection = getSelection();
    const quote = squash(selection?.toString() ?? "");
    if (!selection || selection.isCollapsed || !quote) return;

    const range = selection.getRangeAt(0);
    const common = range.commonAncestorContainer;
    const target = (
      common instanceof Element ? common : common.parentElement
    ) as HTMLElement;

    const button = el(
      "button",
      { type: "button", className: "ie-select-btn ie-ui" },
      "Comment",
    );
    button.addEventListener("mousedown", (e) => e.preventDefault());
    button.addEventListener("click", () => openComposer(target, quote));
    place(button, range.getBoundingClientRect());
  });
});

document.addEventListener("mousedown", (event) => {
  if (!(event.target as Element).closest?.(".ie-ui")) {
    if (document.querySelector(".ie-pop")) closePopovers();
  }
});

let resizeTimer: number | undefined;
addEventListener("resize", () => {
  clearTimeout(resizeTimer);
  resizeTimer = window.setTimeout(renderPins, 200);
});

// Claude's replies show up without a reload while the editor is on.

setInterval(() => {
  if (isOn() && !document.hidden && !document.querySelector(".ie-pop")) {
    renderPins(false);
  }
}, 5000);
