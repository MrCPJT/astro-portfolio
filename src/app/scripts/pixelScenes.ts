// Pixel-art scenes in a write-up. A figure names its scene in data-scene, and
// the scene's script loads only on pages that hold one.

const SCENES: Record<
  string,
  () => Promise<{ mount: (figures: HTMLElement[]) => void }>
> = {
  "capture-recapture": () => import("./scenes/captureRecapture"),
};

function mountScenes() {
  for (const [name, load] of Object.entries(SCENES)) {
    const figures = [
      ...document.querySelectorAll<HTMLElement>(
        `[data-scene="${name}"]:not([data-mounted])`,
      ),
    ];
    if (figures.length === 0) continue;
    for (const figure of figures) figure.dataset.mounted = "";
    load().then((scene) => scene.mount(figures));
  }
}

document.addEventListener("astro:page-load", mountScenes);

export {};
