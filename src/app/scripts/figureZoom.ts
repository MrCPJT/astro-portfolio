// Click-to-enlarge for images in post and project text. A click, or Enter or
// Space on a focused image, opens it in a full-window dialog scaled to fit.
// Any click, or Escape, closes it. Images inside a link are left alone.

import { scriptText } from "@/app/i18n/scriptText";

const IMAGE_SELECTOR = "article img";
const DIALOG_CLASS = "figure-zoom";

const zoomable = (target: EventTarget | null) => {
  if (!(target instanceof Element)) return null;

  const image = target.closest<HTMLImageElement>(IMAGE_SELECTOR);
  return image && !image.closest("a") ? image : null;
};

// A client-side page swap replaces the body, so the dialog is rebuilt when
// the one in hand has left the page.

let dialog: HTMLDialogElement | null = null;

function getDialog() {
  if (dialog?.isConnected) return dialog;

  dialog = document.createElement("dialog");
  dialog.className = DIALOG_CLASS;
  dialog.setAttribute("aria-label", scriptText().enlargedImage);
  dialog.append(document.createElement("img"));
  dialog.addEventListener("click", () => dialog?.close());
  document.body.append(dialog);
  return dialog;
}

function open(image: HTMLImageElement) {
  const target = getDialog();
  const enlarged = target.querySelector("img")!;

  enlarged.src = image.currentSrc || image.src;
  enlarged.alt = image.alt;
  target.showModal();
}

// Makes each image reachable and operable from the keyboard.

function label() {
  for (const image of document.querySelectorAll<HTMLImageElement>(
    IMAGE_SELECTOR,
  )) {
    if (image.closest("a")) continue;

    image.tabIndex = 0;
    image.setAttribute("role", "button");
    image.setAttribute("aria-label", scriptText().enlarge(image.alt));
  }
}

document.addEventListener("click", (event) => {
  const image = zoomable(event.target);
  if (image) open(image);
});

document.addEventListener("keydown", (event) => {
  if (event.key !== "Enter" && event.key !== " ") return;

  const image = zoomable(event.target);
  if (!image) return;

  event.preventDefault();
  open(image);
});

document.addEventListener("astro:page-load", label);
