// Capture-recapture: a fox and a cat each net some of the fish in a pond, and
// the fish caught by both give Chapman's estimate of the pond's total.

const SCALE = 2; // CSS px per native px
const H = 72; // native rows

// Scene time is counted in ticks of 70 ms, the site's sprite frame
// time. Motion runs every display frame and sprite frames stay stepped.

const TICK_MS = 70;

const FISH_COUNT = 24;
const CATCH_CHANCE = { fox: 0.45, cat: 0.75 };

const SURFACE = 30; // water surface and bank top
const BANK = 34; // bank width at each side

// The two catches are not independent. A fish the fox tags rises to the
// shallows, and the cat's net reaches only that deep.

const SHALLOWS = SURFACE + 19;

// Scene colours for the light and the dark page. The dark set is a
// night pond, so the water and banks sit back and the fish stand out.

const THEMES = {
  light: {
    water: {
      top: "#A9D6F2",
      shallow: "#66A3D4",
      o: "#4E8FC4",
      deep: "#3F7CB0",
    },
    earth: { grass: "#7FA850", o: "#8A6A4A", s: "#6E5238" },
    cat: { h: "#6C6680", o: "#47424F", s: "#35313D", r: "#2C2834" },
  },
  dark: {
    water: {
      top: "#6FA3C8",
      shallow: "#2F6390",
      o: "#254F78",
      deep: "#1D3F62",
    },
    earth: { grass: "#4F7A3A", o: "#4A3B30", s: "#382C24" },
    cat: { h: "#8A8399", o: "#5C5668", s: "#474152", r: "#3A3544" },
  },
};

const TAGS = {
  none: { body: "#EAF2F6", tail: "#C5D5DF" },
  fox: { body: "#F2803C", tail: "#CF5F24" },
  cat: { body: "#F6DA52", tail: "#D9B030" },
};

type Theme = (typeof THEMES)["light"];

const FISH_EYE = "#2A1A10";
const WHITE = "#FFFFFF";

// One catch each, then a pause on the result. Times are in ticks.

const PHASES = {
  foxStart: 20,
  foxEnd: 80,
  catStart: 110,
  catEnd: 170,
  loop: 275,
};

const NET_DROP = 6; // ticks a net takes to lower and to lift
const SCARE_RADIUS = 22; // native px around the pointer

// Black cat from the footer scene. Faces front, tail to the right.

const CAT = {
  palette: { p: "#E79AAA", y: "#F6DA52" },
  rows: [
    ".oo............os...........",
    ".ohos........soos...........",
    ".ohpos.oooo.sopos...........",
    ".ohpoooooooooopos...........",
    ".hoooooooooooooos...........",
    ".hoooooooooooooss...........",
    "..oooooooooooooos...........",
    ".ooooooooooooooos...........",
    ".ooooyooooooyooos...........",
    "oooooyooooooyoooos..........",
    "hoooooooppooooooos..........",
    ".hooooooooooooos............",
    "..hoooooooooooss.....hoo....",
    "....ssssssssss......hooos...",
    "....sooooooooos.....ho.oos..",
    "....soooooooooos.......oos..",
    "....sooooooooooos......hos..",
    "....soooooooossos......hos..",
    "....soooooosooooos.....hos..",
    "....soosooosohhoos....hoos..",
    "....soosooosohhoos...hooss..",
    "....soosooosoooooshhoooss...",
    "....srrsrrsssrroosooooss....",
    "...rrrr.rrr.rrrrss..........",
  ],
};

const CAT_EYES = [
  [5, 8],
  [5, 9],
  [12, 8],
  [12, 9],
];

const FOX_W = 28;
const FOX_H = 26;

const foxImage = new Image();
foxImage.src = "/sprites/fox-logo.png";

function gridToCanvas(grid: {
  rows: string[];
  palette: Record<string, string>;
}) {
  const c = document.createElement("canvas");
  c.width = grid.rows[0].length;
  c.height = grid.rows.length;
  const ctx = c.getContext("2d")!;
  grid.rows.forEach((row, y) => {
    [...row].forEach((ch, x) => {
      if (ch === ".") return;
      ctx.fillStyle = grid.palette[ch];
      ctx.fillRect(x, y, 1, 1);
    });
  });
  return c;
}

const catSprites = Object.fromEntries(
  Object.entries(THEMES).map(([name, theme]) => [
    name,
    gridToCanvas({ rows: CAT.rows, palette: { ...CAT.palette, ...theme.cat } }),
  ]),
);

const channels = new Map<string, number[]>();

function rgb(hex: string): number[] {
  if (!channels.has(hex)) {
    channels.set(
      hex,
      [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)),
    );
  }
  return channels.get(hex)!;
}

function mix(from: number[], to: number[], amount: number) {
  return from.map((v, i) => v + (to[i] - v) * amount);
}

const css = (c: number[]) => `rgb(${c.map(Math.round).join(",")})`;
const clamp = (v: number, lo: number, hi: number) =>
  Math.min(hi, Math.max(lo, v));

// Share of the gap to a target that closes in dt ticks, given the share
// left after one tick. Keeps easing the same at any frame rate.

const ease = (left: number, dt: number) => 1 - Math.pow(left, dt);

const still = matchMedia("(prefers-reduced-motion: reduce)");

type Who = "fox" | "cat";
type Shown = Who | "both";

interface Fish {
  x: number;
  y: number;
  home: number;
  dir: number;
  speed: number;
  v: number;
  face: number;
  lift: number;
  phase: number;
  fox: boolean;
  cat: boolean;
  foxTint: number;
  catTint: number;
  flash: number;
  rolled: Record<Who, boolean>;
}

class Scene {
  stage: HTMLElement;
  canvas: HTMLCanvasElement;
  ctx: CanvasRenderingContext2D;
  out: Record<"n1" | "n2" | "m" | "est", HTMLElement | null>; // absent in a hero
  time = 0;
  fish: Fish[] = [];
  pointer: { x: number; y: number } | null = null;
  show: Shown | null = null; // readout cell under the pointer or focus
  shown: Shown | null = null;
  dim = 0;
  visible = false;
  seen = false;
  W = 0;
  k = 0;

  constructor(figure: HTMLElement) {
    this.stage = figure.querySelector<HTMLElement>(".scene-stage")!;
    this.canvas = figure.querySelector("canvas")!;
    this.ctx = this.canvas.getContext("2d")!;
    this.out = {
      n1: figure.querySelector<HTMLElement>("[data-n1]"),
      n2: figure.querySelector<HTMLElement>("[data-n2]"),
      m: figure.querySelector<HTMLElement>("[data-m]"),
      est: figure.querySelector<HTMLElement>("[data-est]"),
    };

    this.layout();
    this.finish();
    new ResizeObserver(() => this.layout()).observe(this.stage);

    // Play from the start the first time most of the figure is on
    // screen, and stop drawing while it is off screen.

    new IntersectionObserver(
      ([entry]) => {
        this.visible = entry.isIntersecting;
        if (entry.intersectionRatio >= 0.6 && !this.seen) {
          this.seen = true;
          if (!still.matches) this.restart();
        }
        ensureLoop();
      },
      { threshold: [0, 0.6] },
    ).observe(this.canvas);

    this.canvas.addEventListener("pointermove", (e) => {
      const box = this.canvas.getBoundingClientRect();
      this.pointer = {
        x: ((e.clientX - box.left) / box.width) * this.W,
        y: ((e.clientY - box.top) / box.height) * H,
      };
    });
    for (const type of ["pointerleave", "pointercancel"]) {
      this.canvas.addEventListener(type, () => (this.pointer = null));
    }
    this.canvas.addEventListener("click", () => {
      if (!still.matches) this.restart();
    });

    for (const cell of figure.querySelectorAll<HTMLElement>("[data-show]")) {
      const on = () => (this.show = cell.dataset.show as Shown);
      const off = () => (this.show = null);
      cell.addEventListener("pointerenter", on);
      cell.addEventListener("focus", on);
      cell.addEventListener("pointerleave", off);
      cell.addEventListener("blur", off);
    }
  }

  get dark() {
    return document.documentElement.classList.contains("dark");
  }

  get pondLeft() {
    return BANK;
  }

  get pondRight() {
    return this.W - BANK;
  }

  // Size the canvas in device pixels, with a whole number of them to
  // each native pixel, so sprites stay sharp and can move by a single
  // device pixel.

  layout() {
    const dpr = window.devicePixelRatio || 1;
    const k = Math.max(1, Math.round(SCALE * dpr));
    const w = Math.max(150, Math.floor((this.stage.clientWidth * dpr) / k));
    if (w === this.W && k === this.k) return;
    const old = this.W;
    this.W = w;
    this.k = k;
    this.canvas.width = w * k;
    this.canvas.height = H * k;
    this.canvas.style.width = `${(w * k) / dpr}px`;
    this.canvas.style.height = `${(H * k) / dpr}px`;
    this.ctx.imageSmoothingEnabled = false;
    if (!this.fish.length) this.stock();
    else if (old !== w) {
      for (const f of this.fish) {
        f.x = BANK + ((f.x - BANK) / (old - 2 * BANK)) * (w - 2 * BANK);
      }
    }
    this.draw();
  }

  stock() {
    const span = this.pondRight - this.pondLeft - 18;
    this.fish = Array.from({ length: FISH_COUNT }, (_, i) => {
      const dir = Math.random() < 0.5 ? -1 : 1;
      const speed = 0.2 + Math.random() * 0.4;
      const home = SURFACE + 7 + ((i * 7) % 28) + Math.random() * 2;
      return {
        x: this.pondLeft + 9 + Math.random() * span,
        y: home,
        home,
        dir,
        speed,
        v: dir * speed,
        face: dir,
        lift: 0, // push up or down from the pointer
        phase: Math.random() * 6.28,
        fox: false,
        cat: false,
        foxTint: 0,
        catTint: 0,
        flash: 0,
        rolled: { fox: false, cat: false },
      };
    });
  }

  restart() {
    this.time = 0;
    for (const f of this.fish) {
      f.fox = f.cat = false;
      f.rolled.fox = f.rolled.cat = false;
    }
  }

  // Run to the pause after both catches. This is the frame shown before
  // the figure is first seen and when motion is reduced.

  finish() {
    this.restart();
    while (this.time < 200) this.advance(1);
    this.draw();
  }

  // Net for a sweep in progress, or null. The fox's runs left to right
  // and the cat's right to left. Each eases in and out, and lowers into
  // the water at the start and lifts at the end.

  net(): { who: Who; x: number; drop: number } | null {
    const t = this.time;
    const span = this.pondRight - this.pondLeft;
    for (const who of ["fox", "cat"] as const) {
      const start = PHASES[`${who}Start`];
      const end = PHASES[`${who}End`];
      if (t < start || t >= end) continue;
      const p = 0.5 - 0.5 * Math.cos(Math.PI * ((t - start) / (end - start)));
      return {
        who,
        x: who === "fox" ? this.pondLeft + p * span : this.pondRight - p * span,
        drop: clamp(Math.min(t - start, end - t) / NET_DROP, 0, 1),
      };
    }
    return null;
  }

  depthOf(f: Fish) {
    return clamp(f.y + f.lift, SURFACE + 5, H - 8);
  }

  advance(dt: number) {
    const before = this.net();
    this.time += dt;
    if (this.time >= PHASES.loop) {
      const over = this.time - PHASES.loop;
      this.restart();
      this.time = over;
    }

    const p = this.pointer;
    for (const f of this.fish) {
      f.v += (f.dir * f.speed - f.v) * ease(0.85, dt);

      // Fish dart away from the pointer.

      if (p) {
        const dx = f.x - p.x;
        const dy = this.depthOf(f) - p.y;
        const d = Math.hypot(dx, dy) || 1;
        if (d < SCARE_RADIUS) {
          const push = (1 - d / SCARE_RADIUS) * 1.6 * dt;
          f.v += (dx / d) * push;
          f.lift += (dy / d) * push * 0.8;
          if (Math.abs(f.v) > f.speed) f.dir = Math.sign(f.v);
        }
      }

      f.v = clamp(f.v, -2.5, 2.5);
      f.x += f.v * dt;
      if (f.x < this.pondLeft + 8) f.dir = 1;
      if (f.x > this.pondRight - 8) f.dir = -1;
      f.x = clamp(f.x, this.pondLeft + 5, this.pondRight - 5);
      if (Math.abs(f.v) > 0.05) f.face = Math.sign(f.v);

      const depth = f.fox ? SURFACE + 6 + (f.home % 10) : f.home;
      f.y += (depth - f.y) * ease(0.92, dt);
      f.lift *= Math.pow(0.9, dt);
      f.foxTint += ((f.fox ? 1 : 0) - f.foxTint) * ease(0.7, dt);
      f.catTint += ((f.cat ? 1 : 0) - f.catTint) * ease(0.7, dt);
      f.flash *= Math.pow(0.6, dt);
    }

    // A net catches each fish it passes, within its depth, with a fixed
    // chance. Each fish gets one roll a sweep.

    const after = this.net();
    if (before && after && before.who === after.who) {
      const who = after.who;
      const lo = Math.min(before.x, after.x);
      const hi = Math.max(before.x, after.x);
      for (const f of this.fish) {
        if (f.rolled[who] || f.x < lo || f.x >= hi) continue;
        f.rolled[who] = true;
        if (who === "cat" && this.depthOf(f) >= SHALLOWS) continue;
        if (Math.random() > CATCH_CHANCE[who]) continue;
        f[who] = true;
        f.flash = 1;
      }
    }
    this.settle(dt);
    this.report();
  }

  // Fade the readout highlight. Runs even when motion is reduced.

  settle(dt: number) {
    if (this.show) this.shown = this.show;
    const target = this.show ? 1 : 0;
    this.dim = still.matches
      ? target
      : this.dim + (target - this.dim) * ease(0.7, dt);
  }

  report() {
    const n1 = this.fish.filter((f) => f.fox).length;
    const n2 = this.fish.filter((f) => f.cat).length;
    const m = this.fish.filter((f) => f.fox && f.cat).length;

    // Chapman's estimate, shown once both catches are in.

    const done = this.time >= PHASES.catEnd;
    const estimate = Math.round(((n1 + 1) * (n2 + 1)) / (m + 1) - 1);

    const values = { n1, n2, m, est: done ? estimate : "–" };
    for (const [key, value] of Object.entries(values)) {
      const text = String(value);
      const cell = this.out[key as keyof typeof this.out];
      if (cell && cell.textContent !== text) cell.textContent = text;
    }
  }

  // Fill native-pixel cells. x and y may be fractions and land on the
  // nearest device pixel.

  fill(x: number, y: number, w: number, h: number, colour: string) {
    const { k } = this;
    this.ctx.fillStyle = colour;
    this.ctx.fillRect(Math.round(x * k), Math.round(y * k), w * k, h * k);
  }

  draw() {
    const theme = THEMES[this.dark ? "dark" : "light"];
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    this.drawPond(theme);
    this.drawFish();
    this.drawNet();
    this.drawAnimals(theme);
  }

  drawPond({ water, earth }: Theme) {
    const { W } = this;
    const left = this.pondLeft;
    const wide = this.pondRight - left;

    this.fill(0, SURFACE, W, H - SURFACE, earth.o);
    this.fill(0, H - 1, W, 1, earth.s);

    // Three bands of water. The top one is the shallows the cat's net
    // can reach.

    this.fill(left, SURFACE + 1, wide, H - SURFACE - 4, water.o);
    this.fill(left, SURFACE + 1, wide, SHALLOWS - SURFACE - 1, water.shallow);
    this.fill(left, H - 14, wide, 11, water.deep);
    this.fill(left, SURFACE + 1, wide, 1, water.top);

    // Round the pond's bottom corners.

    for (const [dx, dy] of [
      [0, 0],
      [1, 0],
      [0, 1],
    ]) {
      this.fill(left + dx, H - 4 - dy, 1, 1, earth.o);
      this.fill(this.pondRight - 1 - dx, H - 4 - dy, 1, 1, earth.o);
    }

    this.fill(0, SURFACE, left, 2, earth.grass);
    this.fill(this.pondRight, SURFACE, W - this.pondRight, 2, earth.grass);
  }

  drawFish() {
    const { ctx, k } = this;
    const picks: Record<Shown, (f: Fish) => boolean> = {
      fox: (f) => f.fox,
      cat: (f) => f.cat,
      both: (f) => f.fox && f.cat,
    };
    const pick = this.shown && picks[this.shown];

    for (const f of this.fish) {
      const none = TAGS.none;
      const white = rgb(WHITE);
      const tint = (part: "body" | "tail", first: Who, second: Who) => {
        let c = mix(rgb(none[part]), rgb(TAGS[first][part]), f[`${first}Tint`]);
        c = mix(c, rgb(TAGS[second][part]), f[`${second}Tint`]);
        return css(mix(c, white, f.flash));
      };

      // A fish caught by both is orange in front and yellow behind.

      const front = tint("body", "cat", "fox");
      const back = tint("body", "fox", "cat");
      const tail = tint("tail", "fox", "cat");

      ctx.globalAlpha = pick && !pick(f) ? 1 - 0.8 * this.dim : 1;

      // Eight long, nose at three cells ahead, with a back fin. The
      // origin lands on a device pixel and the cells step from it.

      const d = f.face;
      const ox = Math.round(f.x * k);
      const oy = Math.round(
        (this.depthOf(f) + Math.sin(this.time * 0.12 + f.phase)) * k,
      );
      const cell = (i: number, r: number, colour: string) => {
        ctx.fillStyle = colour;
        ctx.fillRect(ox + i * d * k, oy + r * k, k, k);
      };

      for (let i = -2; i <= 3; i++) {
        const rows = i === -2 || i === 3 ? [0] : [-1, 0, 1];
        for (const r of rows) cell(i, r, i >= 1 ? front : back);
      }
      cell(0, -2, tail);
      cell(-3, 0, tail);
      for (const r of [-1, 0, 1]) cell(-4, r, tail);
      cell(2, 0, FISH_EYE);
    }
    ctx.globalAlpha = 1;
  }

  // A net is a strip of mesh three wide, hung from a float at the
  // surface and held down by a weight. The cat's ends at the shallows.

  drawNet() {
    const net = this.net();
    if (!net) return;
    const { body, tail } = TAGS[net.who];
    const full = (net.who === "cat" ? SHALLOWS - 1 : H - 5) - (SURFACE + 1);
    const bottom = SURFACE + 1 + Math.round(full * net.drop);
    const x = net.x;
    for (let y = SURFACE + 1; y < bottom; y++) {
      this.fill(x, y, 1, 1, body);
      this.fill(x + ((y - SURFACE) % 2 ? -1 : 1), y, 1, 1, body);
    }
    this.fill(x - 2, SURFACE - 1, 5, 1, body);
    this.fill(x - 1, SURFACE - 2, 3, 1, body);
    this.fill(x - 2, bottom, 5, 1, tail);
    this.fill(x - 1, bottom + 1, 3, 1, tail);
  }

  drawAnimals(theme: Theme) {
    const { ctx, k } = this;
    const t = this.time;

    // Fox on the left bank, mirrored so its tail points away from the
    // pond. Its tail swishes while its net is out.

    if (foxImage.complete && foxImage.naturalWidth) {
      const sweeping = t >= PHASES.foxStart && t < PHASES.foxEnd;
      const frame = sweeping
        ? 1 + (Math.floor((t - PHASES.foxStart) * 0.75) % 10)
        : 0;
      ctx.save();
      ctx.translate((BANK - 2) * k, 0);
      ctx.scale(-1, 1);
      ctx.drawImage(
        foxImage,
        frame * FOX_W,
        0,
        FOX_W,
        FOX_H,
        0,
        (SURFACE - FOX_H) * k,
        FOX_W * k,
        FOX_H * k,
      );
      ctx.restore();
    }

    const sprite = catSprites[this.dark ? "dark" : "light"];
    const catX = this.pondRight + 3;
    const catY = SURFACE - sprite.height;
    ctx.drawImage(
      sprite,
      catX * k,
      catY * k,
      sprite.width * k,
      sprite.height * k,
    );
    if (t % 64 < 2) {
      for (const [ex, ey] of CAT_EYES)
        this.fill(catX + ex, catY + ey, 1, 1, theme.cat.o);
    }
  }
}

let scenes: Scene[] = [];

// One loop draws every scene that is on screen. It stops when none is,
// or when the tab is hidden.

let raf = 0;
let last = 0;

function frame(now: number) {
  raf = 0;
  const dt = Math.min(now - last, 100) / TICK_MS;
  last = now;
  let active = false;
  for (const scene of scenes) {
    if (!scene.visible) continue;
    active = true;
    if (still.matches) scene.settle(dt);
    else scene.advance(dt);
    scene.draw();
  }
  if (active && !document.hidden) raf = requestAnimationFrame(frame);
}

function ensureLoop() {
  if (raf || document.hidden) return;
  last = performance.now();
  raf = requestAnimationFrame(frame);
}

foxImage.onload = () => scenes.forEach((s) => s.draw());
document.addEventListener("visibilitychange", ensureLoop);
still.addEventListener("change", () => {
  if (still.matches) scenes.forEach((s) => s.finish());
});

// Lay out again when the page moves to a screen with another pixel
// ratio or the browser zoom changes.

function watchPixelRatio() {
  matchMedia(`(resolution: ${window.devicePixelRatio}dppx)`).addEventListener(
    "change",
    () => {
      scenes.forEach((s) => s.layout());
      watchPixelRatio();
    },
    { once: true },
  );
}
watchPixelRatio();

/** Starts the scene in each figure and forgets figures that left the page. */
export function mount(figures: HTMLElement[]) {
  scenes = scenes.filter((scene) => scene.canvas.isConnected);
  for (const figure of figures) scenes.push(new Scene(figure));
}
