// Footer scene: a cherry blossom tree sways at the left of the footer track,
// petals blow to the right, and the logo fox and a black cat sit either side
// of a campfire at the right. One canvas, 56 native rows, drawn at 2x.
//
// The art and motion come from art-work/footer-campfire/index.html. This file
// adds the site's lifecycle: one scene per page, rebuilt on each client-side
// page swap, and run only while the canvas is on screen in a visible tab.
//
// Motion runs every display frame and moving parts land on single device
// pixels. The pointer shakes the tree, stirs petals, fans the fire, and gets a
// tail swish from the fox and a blink from the cat.

const CANVAS_SELECTOR = "[data-footer-scene]";

const SCALE = 2; // CSS px per native px
const H = 56; // native rows
const GROUND = H - 1;

// Scene time is counted in ticks of 70 ms, the site's sprite frame time.
// Sprite frames stay stepped at that rate.

const TICK_MS = 70;
const PREWARM_TICKS = 300;
const MAX_FRAME_MS = 100;

const CANOPY = { h: "#FBCBDA", o: "#F29DBB", s: "#D9749B", r: "#B0527C" };
const PETALS = ["#F29DBB", "#F7B6CC", "#D9749B"];

const TRUNK = { h: "#8A6058", o: "#5E3E3A", s: "#432A2A" };
const GRASS = ["#7FA850", "#5E8A40"];
const FLAME = { core: "#FFF4C2", y: "#FFD45A", o: "#F7922A", r: "#E2521C" };

type Grid = { palette: Record<string, string>; rows: string[] };

const LOGS: Grid = {
  palette: { h: "#8A5E3A", l: "#5E3E24", b: "#3A2414", e: "#E2521C" },
  rows: [
    "..hl........lh..",
    ".bllh......hllb.",
    "..bblleelellbb..",
    ".bbbbbbbbbbbbbb.",
  ],
};

// Black kitten in the logo fox's sitting pose, with a bigger head for its
// body. Faces front, tail to the right. Its body is one step lighter on the
// dark page.

type Mode = "light" | "dark";

// prettier-ignore
const CAT_BODY: Record<Mode, Record<string, string>> = {
  light: { h: "#6C6680", o: "#47424F", s: "#35313D", r: "#2C2834" },
  dark: { h: "#8A8399", o: "#5C5668", s: "#474152", r: "#3A3544" },
};

// prettier-ignore
const CAT: Grid = {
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

// Eye pixels: two-dot eyes like the logo fox's. A blink paints them in the
// body colour.

// prettier-ignore
const CAT_EYES = [[5, 8], [5, 9], [12, 8], [12, 9]];

// Blossom clouds, back to front: x and y from the trunk centre and the canvas
// top, radius, and how far the wind moves the cloud. They form a wide,
// flat-topped crown whose outer clouds droop.

const TREE_X = 37;
const CLUMPS = [
  [-26, 27, 5, 0.9],
  [27, 26, 5, 1.0],
  [-14, 25, 6, 0.5],
  [17, 26, 5, 0.6],
  [8, 22, 6, 0.5],
  [-4, 20, 7, 0.5],
  [-20, 19, 7, 0.8],
  [21, 18, 7, 0.9],
  [-11, 13, 8, 0.9],
  [11, 12, 8, 1.0],
  [0, 9, 8, 1.0],
];

// Limbs as [x0, y0, x1, y1, width at start, width at end], x from the trunk
// centre. A short trunk forks low into three spreading limbs.

const LIMBS = [
  [0, 55, 0, 41, 7, 6],
  [-2, 42, -12, 30, 4, 3],
  [-12, 30, -20, 21, 3, 2],
  [-12, 31, -24, 28, 2, 1],
  [0, 42, 1, 28, 4, 3],
  [1, 28, 2, 14, 3, 2],
  [2, 42, 11, 31, 4, 3],
  [11, 31, 20, 20, 3, 2],
  [11, 32, 25, 28, 2, 1],
];

// Pale horizontal bark marks on the trunk, as [x, y, length].

// prettier-ignore
const LENTICELS = [[-2, 45, 3], [0, 49, 3], [-3, 52, 2]];

const FOX_W = 28;
const FOX_H = 26;

const STIR_RADIUS = 16; // native px around the pointer

const foxImage = new Image();
foxImage.src = "/sprites/fox-logo.png";

function blank(width: number, height: number) {
  const c = document.createElement("canvas");
  c.width = width;
  c.height = height;
  return c;
}

function gridToCanvas(grid: Grid) {
  const c = blank(grid.rows[0].length, grid.rows.length);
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

function hash(n: number) {
  const x = Math.sin(n * 127.1) * 43758.5453;
  return x - Math.floor(x);
}

const clamp = (v: number, lo: number, hi: number) =>
  Math.min(hi, Math.max(lo, v));

const logsSprite = gridToCanvas(LOGS);

const catSprites: Record<Mode, HTMLCanvasElement> = {
  light: gridToCanvas({
    ...CAT,
    palette: { ...CAT.palette, ...CAT_BODY.light },
  }),
  dark: gridToCanvas({ ...CAT, palette: { ...CAT.palette, ...CAT_BODY.dark } }),
};

// Each blossom cloud is drawn once as its own sprite, shaded with light from
// the top left. Drawing them back to front gives every pixel the front-most
// cloud's colour, and lets each cloud sway on its own.

const clumpSprites = CLUMPS.map(([, cy, r], index) => {
  const c = blank(2 * r + 3, 2 * r + 3);
  const ctx = c.getContext("2d")!;
  for (let dy = -r - 1; dy <= r + 1; dy++) {
    for (let dx = -r - 1; dx <= r + 1; dx++) {
      if (dx * dx + dy * dy > r * r + r * 0.5) continue;
      const n = (dx + dy * 1.3) / r;
      let colour = CANOPY.o;
      if (n < -0.6) colour = CANOPY.h;
      else if (n > 0.95 && cy + dy > 22) colour = CANOPY.r;
      else if (n > 0.55) colour = CANOPY.s;

      // Blossom flecks.

      const fleck = hash(dx * 13.7 + dy * 7.3 + index * 3.1);
      if (colour === CANOPY.o && fleck < 0.08) colour = CANOPY.h;
      else if (colour === CANOPY.s && fleck < 0.08) colour = CANOPY.o;
      ctx.fillStyle = colour;
      ctx.fillRect(dx + r + 1, dy + r + 1, 1, 1);
    }
  }
  return c;
});

const still = matchMedia("(prefers-reduced-motion: reduce)");

const mode = (): Mode =>
  document.documentElement.classList.contains("dark") ? "dark" : "light";

type Leaf = {
  x: number;
  y: number;
  vx: number;
  drop: number;
  phase: number;
  colour: number;
  big: boolean;
  age: number;
  ttl: number;
  grounded: boolean;
};

type Spark = { x: number; y: number; vx: number; vy: number; life: number };

// Pointer in native pixels, with how far it has moved since the last frame.

type Pointer = { x: number; y: number; mx: number; my: number; tap: boolean };

type Zone = "tree" | "fox" | "cat" | "fire" | null;

class Scene {
  canvas: HTMLCanvasElement;
  stage: HTMLElement;
  ctx: CanvasRenderingContext2D;
  back = blank(1, 1);
  W = 0;
  k = 0; // device px per native px
  time = 0;
  leaves: Leaf[] = [];
  sparks: Spark[] = [];
  foxSwish = -1;
  nextSwish = 60;
  blinkUntil = 0;
  boost = 0; // extra wind, fades
  shake = 0; // tree shake from the pointer, fades
  flare = 0; // flame flare from the pointer, fades
  pointer: Pointer | null = null;
  zone: Zone = null;
  seen = false;
  resizeObserver: ResizeObserver;

  constructor(canvas: HTMLCanvasElement) {
    this.canvas = canvas;
    this.stage = canvas.parentElement!;
    this.ctx = canvas.getContext("2d")!;
    this.layout();
    this.resizeObserver = new ResizeObserver(() => this.layout());
    this.resizeObserver.observe(this.stage);
  }

  destroy() {
    this.resizeObserver.disconnect();
  }

  get fireX() {
    const margin = this.W > 300 ? 28 : 10;
    return this.W - margin - 38;
  }

  // Sizes the canvas in device pixels, with a whole number of them to each
  // native pixel, so sprites stay sharp and can move by a single device pixel.

  layout() {
    const dpr = window.devicePixelRatio || 1;
    const k = Math.max(1, Math.round(SCALE * dpr));
    const w = Math.max(120, Math.floor((this.stage.clientWidth * dpr) / k));
    if (w === this.W && k === this.k) return;

    this.W = w;
    this.k = k;
    this.canvas.width = w * k;
    this.canvas.height = H * k;
    this.canvas.style.width = `${(w * k) / dpr}px`;
    this.canvas.style.height = `${(H * k) / dpr}px`;
    this.ctx.imageSmoothingEnabled = false;
    this.paintBack();
    this.draw();
  }

  // The parts that never move: grass, trunk, limbs and logs.

  paintBack() {
    this.back = blank(this.W, H);
    const ctx = this.back.getContext("2d")!;
    const px = (x: number, y: number, colour: string) => {
      ctx.fillStyle = colour;
      ctx.fillRect(Math.round(x), Math.round(y), 1, 1);
    };
    const fx = this.fireX;

    for (let x = 2; x < this.W - 2; x++) {
      if (hash(x) > 0.11 || Math.abs(x - fx) < 10) continue;
      const tall = hash(x + 0.5) > 0.5 ? 2 : 1;
      const colour = GRASS[hash(x + 0.25) > 0.5 ? 0 : 1];
      for (let i = 0; i < tall; i++) px(x, GROUND - i, colour);
      if (tall === 2) px(x + 1, GROUND, colour);
    }

    // Limbs: lit on the left edge, shaded on the right.

    for (const [x0, y0, x1, y1, w0, w1] of LIMBS) {
      const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0));
      for (let i = 0; i <= steps; i++) {
        const t = i / steps;
        const w = Math.round(w0 + (w1 - w0) * t);
        const left = Math.round(x0 + (x1 - x0) * t - w / 2);
        const y = Math.round(y0 + (y1 - y0) * t);
        for (let j = 0; j < w; j++) {
          let colour = TRUNK.o;
          if (w >= 3 && j === 0) colour = TRUNK.h;
          else if (w >= 2 && j >= w - Math.ceil(w / 3)) colour = TRUNK.s;
          px(TREE_X + left + j, y, colour);
        }
      }
    }
    for (const dx of [-5, 3]) px(TREE_X + dx, GROUND, TRUNK.s);
    for (const [x, y, n] of LENTICELS) {
      for (let i = 0; i < n; i++) px(TREE_X + x + i, y, TRUNK.h);
    }

    ctx.drawImage(logsSprite, fx - 8, H - logsSprite.height);
  }

  get seconds() {
    return (this.time * TICK_MS) / 1000;
  }

  // Wind strength, 0 to 1 and a little over in a gust. Two slow sines give
  // gusts and lulls.

  gust() {
    const t = this.seconds;
    const base =
      0.5 + 0.35 * Math.sin(t * 0.37) + 0.25 * Math.sin(t * 0.91 + 2);
    return clamp(base, 0, 1) + this.boost;
  }

  // Sideways shift of a blossom cloud, in native pixels.

  clumpOffset(i: number) {
    const t = this.seconds;
    const g = this.gust();
    const weight = CLUMPS[i][3];
    const sway = 0.6 * g + (0.5 + 0.7 * g) * Math.sin(t * 1.9 + i * 1.7);
    const shiver = this.shake * 1.4 * Math.sin(t * 15 + i * 2.3);
    return weight * sway + (0.5 + weight / 2) * shiver;
  }

  point(clientX: number, clientY: number, tap: boolean) {
    const box = this.canvas.getBoundingClientRect();
    const x = ((clientX - box.left) / box.width) * this.W;
    const y = ((clientY - box.top) / box.height) * H;
    if (x < -10 || x > this.W + 10 || y < -16 || y > H + 10) {
      this.pointer = null;
      return;
    }

    const prev = this.pointer;
    this.pointer = {
      x,
      y,
      mx: prev ? prev.mx + x - prev.x : 0,
      my: prev ? prev.my + y - prev.y : 0,
      tap: tap || Boolean(prev?.tap),
    };
  }

  zoneAt(p: Pointer): Zone {
    const fx = this.fireX;
    const foxX = fx - 12 - FOX_W;
    const catX = fx + 11;
    if (p.y < 38 && p.x > TREE_X - 32 && p.x < TREE_X + 34) return "tree";
    if (p.y > H - FOX_H && p.x > foxX && p.x < foxX + FOX_W) return "fox";
    if (p.y > H - 24 && p.x > catX && p.x < catX + 26) return "cat";
    if (p.y > GROUND - 20 && Math.abs(p.x - fx) < 9) return "fire";
    return null;
  }

  react() {
    const p = this.pointer;
    if (!p) {
      this.zone = null;
      return;
    }

    const zone = this.zoneAt(p);
    const entered = zone !== this.zone || p.tap;
    const moved = Math.hypot(p.mx, p.my);
    this.zone = zone;

    if (zone === "tree") {
      this.shake = Math.min(1, this.shake + (p.tap ? 1 : moved * 0.03));
    }
    if (zone === "fox" && entered && this.foxSwish < 0) this.foxSwish = 0;
    if (zone === "cat" && entered) this.blinkUntil = this.time + 3;
    if (zone === "fire") {
      if (entered) {
        this.flare = 1;
        for (let i = 0; i < 4; i++) {
          this.spawnSpark(this.fireX + Math.random() * 7 - 3, GROUND - 14);
        }
      }
      this.flare = Math.max(this.flare, 0.5);
    }

    if (moved > 0) {
      for (const leaf of this.leaves) {
        const d = Math.hypot(leaf.x - p.x, leaf.y - p.y);
        if (d >= STIR_RADIUS) continue;
        const pull = (1 - d / STIR_RADIUS) * 0.7;
        leaf.x += p.mx * pull;
        leaf.y = Math.min(GROUND, leaf.y + p.my * pull);
        leaf.grounded = leaf.y >= GROUND;
      }
    }
    p.mx = p.my = 0;
    p.tap = false;
  }

  // Moves the scene on by dt ticks.

  advance(dt: number) {
    this.time += dt;
    this.boost *= Math.pow(0.97, dt);
    this.shake *= Math.pow(0.9, dt);
    this.flare *= Math.pow(0.85, dt);
    this.react();

    const g = this.gust();
    const fx = this.fireX;

    const rate = 0.06 + 0.16 * g + 0.9 * this.shake;
    if (Math.random() < rate * dt) this.spawnLeaf();

    for (const leaf of this.leaves) {
      leaf.age += dt;
      if (leaf.grounded) {
        leaf.x += 0.8 * clamp((g - 0.5) / 0.2, 0, 1) * dt;
        leaf.ttl -= dt;
      } else {
        const flutter = Math.sin(leaf.age * 0.35 + leaf.phase) * 0.5;
        leaf.x += leaf.vx * (0.5 + g) * dt;
        leaf.y += (leaf.drop + flutter) * dt;
        if (leaf.y >= GROUND) {
          leaf.y = GROUND;
          leaf.grounded = true;
        }
      }

      const inFlame =
        Math.abs(leaf.x - fx) < 6 &&
        leaf.y > GROUND - 17 &&
        leaf.y < GROUND - 2;
      const atLogs = leaf.grounded && Math.abs(leaf.x - fx) < 8;
      if (inFlame || atLogs) {
        leaf.ttl = 0;
        this.spawnSpark(leaf.x, Math.min(leaf.y, GROUND - 6));
        this.spawnSpark(leaf.x, Math.min(leaf.y, GROUND - 6));
      }
    }
    this.leaves = this.leaves.filter((l) => l.ttl > 0 && l.x < this.W + 3);

    if (Math.random() < (0.07 + 0.3 * this.flare) * dt) {
      this.spawnSpark(fx + Math.random() * 5 - 2, GROUND - 15);
    }
    for (const s of this.sparks) {
      s.x += (s.vx + g * 0.6) * dt;
      s.y += s.vy * dt;
      s.life -= dt;
    }
    this.sparks = this.sparks.filter((s) => s.life > 0);

    if (this.foxSwish >= 0) {
      this.foxSwish += 0.75 * dt;
      if (this.foxSwish >= 20) this.foxSwish = -1;
    } else {
      this.nextSwish -= dt;
      if (this.nextSwish <= 0) {
        this.foxSwish = 0;
        this.nextSwish = 90 + Math.random() * 90;
      }
    }
  }

  spawnLeaf() {
    const i = Math.floor(Math.random() * CLUMPS.length);
    const [cx, cy, r] = CLUMPS[i];
    const a = (Math.random() * 2 - 1) * 1.1;
    this.leaves.push({
      x: TREE_X + cx + this.clumpOffset(i) + Math.cos(a) * r,
      y: cy + Math.sin(a) * r,
      vx: 1.3 + Math.random() * 1.3,
      drop: 0.04 + Math.random() * 0.16,
      phase: Math.random() * 6.28,
      colour: Math.floor(Math.random() * PETALS.length),
      big: Math.random() < 0.3,
      age: 0,
      ttl: 60 + Math.random() * 120,
      grounded: false,
    });
  }

  spawnSpark(x: number, y: number) {
    this.sparks.push({
      x,
      y,
      vx: 0.2 + Math.random() * 0.5,
      vy: -0.5 - Math.random() * 0.6,
      life: 8 + Math.random() * 10,
    });
  }

  // Device pixel for a native position. Moving parts pass fractions.

  at(v: number) {
    return Math.round(v * this.k);
  }

  fill(x: number, y: number, w: number, h: number, colour: string) {
    this.ctx.fillStyle = colour;
    this.ctx.fillRect(this.at(x), this.at(y), w * this.k, h * this.k);
  }

  draw() {
    const { ctx, k } = this;
    ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    ctx.drawImage(this.back, 0, 0, this.W * k, H * k);
    this.drawCanopy();
    this.drawCamp();
    this.drawLeaves();
    this.drawSparks();
  }

  drawCanopy() {
    const { ctx, k } = this;
    CLUMPS.forEach(([cx, cy, r], i) => {
      const sprite = clumpSprites[i];
      const x = TREE_X + cx - r - 1 + this.clumpOffset(i);
      // prettier-ignore
      ctx.drawImage(
        sprite,
        this.at(x), (cy - r - 1) * k, sprite.width * k, sprite.height * k,
      );
    });
  }

  drawCamp() {
    const { ctx, k } = this;
    const fx = this.fireX;
    const g = this.gust();

    // Fox: the logo sprite mirrored, so its tail points away from the fire.

    if (foxImage.complete && foxImage.naturalWidth) {
      let frame = 0;
      if (this.foxSwish >= 0) frame = 1 + (Math.floor(this.foxSwish) % 10);
      ctx.save();
      ctx.translate((fx - 12) * k, 0);
      ctx.scale(-1, 1);
      // prettier-ignore
      ctx.drawImage(
        foxImage,
        frame * FOX_W, 0, FOX_W, FOX_H,
        0, (H - FOX_H) * k, FOX_W * k, FOX_H * k,
      );
      ctx.restore();
    }

    const theme = mode();
    const cat = catSprites[theme];
    const catX = fx + 11;
    const catY = H - cat.height;
    ctx.drawImage(cat, catX * k, catY * k, cat.width * k, cat.height * k);
    if (this.time % 64 < 2 || this.time < this.blinkUntil) {
      for (const [ex, ey] of CAT_EYES) {
        this.fill(catX + ex, catY + ey, 1, 1, CAT_BODY[theme].o);
      }
    }

    // Flame: eleven columns whose heights flicker, each on its own beat.
    // Higher rows lean downwind.

    const beat = this.time / 2;
    const base = GROUND - 2;
    for (let i = -5; i <= 5; i++) {
      const flicker =
        1.5 * Math.sin(beat * 1.7 + i * 1.3) +
        0.8 * Math.sin(beat * 2.9 + i * 2.1) +
        0.5 * Math.sin(beat * 4.3 + i * 0.7);
      const flare = this.flare * 4 * (1 - Math.abs(i) / 6);
      const h = Math.max(
        1,
        Math.round(14 - 2.3 * Math.abs(i) + flicker + flare),
      );
      for (let j = 0; j < h; j++) {
        const rel = j / h;
        const lean = j * j * 0.012 * (0.5 + g * 1.5);
        let colour = FLAME.o;
        if (Math.abs(i) <= 1 && rel < 0.3) colour = FLAME.core;
        else if (Math.abs(i) <= 3 && rel < 0.55) colour = FLAME.y;
        else if (rel > 0.78 || Math.abs(i) === 5) colour = FLAME.r;
        this.fill(fx + i + lean, base - j, 1, 1, colour);
      }
    }
  }

  drawLeaves() {
    const { ctx } = this;
    for (const leaf of this.leaves) {
      const colour = PETALS[leaf.colour];
      const turn = leaf.grounded
        ? 0
        : Math.floor(leaf.age / 3 + leaf.phase) % 3;
      ctx.globalAlpha = clamp(leaf.ttl / 8, 0, 1);
      this.fill(leaf.x, leaf.y, 1, 1, colour);
      if (!leaf.big) continue;
      if (turn === 0) this.fill(leaf.x + 1, leaf.y, 1, 1, colour);
      if (turn === 1) this.fill(leaf.x, leaf.y - 1, 1, 1, colour);
    }
    ctx.globalAlpha = 1;
  }

  drawSparks() {
    const { ctx } = this;
    for (const s of this.sparks) {
      const colour = s.life > 10 ? FLAME.y : s.life > 5 ? FLAME.o : FLAME.r;
      ctx.globalAlpha = clamp(s.life / 3, 0, 1);
      this.fill(s.x, s.y, 1, 1, colour);
    }
    ctx.globalAlpha = 1;
  }
}

// Lifecycle. A client-side page swap replaces the canvas, so each page load
// drops the old scene and its observer and builds a new one. The loop runs
// only while the canvas is on screen and the tab is visible. Under reduced
// motion it never runs, and the scene holds its first frame.
//
// Every listener below is added once, when this module first runs, and acts
// on whichever scene is current. Page swaps add none.

let scene: Scene | null = null;
let onScreen = false;
let frameId = 0;
let last = 0;

const viewObserver = new IntersectionObserver((entries) => {
  const entry = entries.at(-1);
  if (!entry?.target.isConnected || !scene) return;

  onScreen = entry.isIntersecting;
  if (!onScreen) scene.pointer = null;

  // A gust greets the first look.

  if (onScreen && !scene.seen) {
    scene.seen = true;
    scene.boost = 0.7;
  }
  sync();
});

const shouldRun = () =>
  scene !== null && onScreen && !document.hidden && !still.matches;

function loop(now: number) {
  frameId = 0;
  if (!scene || !shouldRun()) return;

  const dt = Math.min(now - last, MAX_FRAME_MS) / TICK_MS;
  last = now;
  scene.advance(dt);
  scene.draw();
  frameId = requestAnimationFrame(loop);
}

// Starts the loop if it should run and is not running. A stopped loop ends
// itself on its next frame.

function sync() {
  if (!shouldRun() || frameId) return;

  last = performance.now();
  frameId = requestAnimationFrame(loop);
}

function setup() {
  cancelAnimationFrame(frameId);
  frameId = 0;
  viewObserver.disconnect();
  scene?.destroy();
  scene = null;
  onScreen = false;

  const canvas = document.querySelector<HTMLCanvasElement>(CANVAS_SELECTOR);
  if (!canvas) return;

  scene = new Scene(canvas);

  // Start with petals already in the air.

  for (let i = 0; i < PREWARM_TICKS; i++) scene.advance(1);
  scene.draw();
  viewObserver.observe(canvas);
}

// The canvas takes no pointer events, so the window reports the pointer and
// the scene works out where it is.

function report(event: PointerEvent, tap: boolean) {
  if (scene && shouldRun()) scene.point(event.clientX, event.clientY, tap);
}

function forget() {
  if (scene) scene.pointer = null;
}

const passive = { passive: true };

window.addEventListener("pointermove", (e) => report(e, false), passive);
window.addEventListener("pointerdown", (e) => report(e, true), passive);
window.addEventListener("pointercancel", forget, passive);
window.addEventListener(
  "pointerup",
  (e) => {
    if (e.pointerType !== "mouse") forget();
  },
  passive,
);
document.documentElement.addEventListener("pointerleave", forget);

// Lays out again when the page moves to a screen with another pixel ratio or
// the browser zoom changes.

function watchPixelRatio() {
  const query = matchMedia(`(resolution: ${window.devicePixelRatio}dppx)`);
  query.addEventListener(
    "change",
    () => {
      scene?.layout();
      watchPixelRatio();
    },
    { once: true },
  );
}

// The cat's colours follow the theme. The loop redraws every frame, so this
// matters when the loop is stopped.

new MutationObserver(() => scene?.draw()).observe(document.documentElement, {
  attributes: true,
  attributeFilter: ["class"],
});

watchPixelRatio();
foxImage.addEventListener("load", () => scene?.draw());
document.addEventListener("visibilitychange", sync);
still.addEventListener("change", sync);
document.addEventListener("astro:page-load", setup);
