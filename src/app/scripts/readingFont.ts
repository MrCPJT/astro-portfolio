// Reading font toggle. The inline script in Layout.astro sets the font before
// first paint; this module handles clicks and re-applies the font after each
// client-side page swap, which replaces the <html> attributes.

export type ReadingFont = "sans" | "serif";

const STORAGE_KEY = "font";
const TOGGLE_SELECTOR = "[data-font-toggle]";

function preferredFont(): ReadingFont {
  return localStorage.getItem(STORAGE_KEY) === "serif" ? "serif" : "sans";
}

function setFont(font: ReadingFont) {
  document.documentElement.dataset.font = font;

  document.querySelectorAll(TOGGLE_SELECTOR).forEach((button) => {
    button.setAttribute("aria-pressed", String(font === "serif"));
  });
}

document.addEventListener("click", (event) => {
  if (!(event.target instanceof Element)) return;
  if (!event.target.closest(TOGGLE_SELECTOR)) return;

  const font = preferredFont() === "serif" ? "sans" : "serif";
  localStorage.setItem(STORAGE_KEY, font);
  setFont(font);
});

document.addEventListener("astro:after-swap", () => setFont(preferredFont()));

setFont(preferredFont());
