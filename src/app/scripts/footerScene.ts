// Footer scene: a cherry blossom tree sways at the left of the footer track,
// petals blow to the right, and the logo fox and a black cat sit either side
// of a campfire at the right. One canvas, 56 native rows, drawn at 2x.
//
// The art and motion come from art-work/footer-campfire/index.html. This file
// adds the site's lifecycle: one scene per page, rebuilt on each client-side
// page swap, and stepped only while the canvas is on screen in a visible tab.

const CANVAS_SELECTOR = "[data-footer-scene]";

const SCALE = 2;
const H = 56; // native rows
const TICK_MS = 70;
const GROUND = H - 1;
const PREWARM_TICKS = 300;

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
// body. Faces front, tail to the right.

// prettier-ignore
const CAT: Grid = {
  palette: {
    h: "#6C6680", o: "#47424F", s: "#35313D", r: "#2C2834",
    p: "#E79AAA", y: "#F6DA52",
  },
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

const foxImage = new Image();
foxImage.src = "/sprites/fox-logo.png";

function gridToCanvas(grid: Grid) {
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

const catSprite = gridToCanvas(CAT);
const logsSprite = gridToCanvas(LOGS);

function hash(n: number) {
  const x = Math.sin(n * 127.1) * 43758.5453;
  return x - Math.floor(x);
}

const clamp = (v: number, lo: number, hi: number) =>
  Math.min(hi, Math.max(lo, v));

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

class Scene {
  canvas: HTMLCanvasElement;
  ctx: CanvasRenderingContext2D;
  W = 0;
  tick = 0;
  leaves: Leaf[] = [];
  sparks: Spark[] = [];
  foxSwish = -1;
  nextSwish = 60;
  resizeObserver: ResizeObserver;

  constructor(canvas: HTMLCanvasElement) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d")!;
    this.resize();
    this.resizeObserver = new ResizeObserver(() => this.resize());
    this.resizeObserver.observe(canvas);
  }

  destroy() {
    this.resizeObserver.disconnect();
  }

  resize() {
    const w = Math.max(120, Math.floor(this.canvas.clientWidth / SCALE));
    if (w === this.W) return;
    this.W = w;
    this.canvas.width = w;
    this.canvas.height = H;
    this.draw();
  }

  // Wind strength, 0 to 1. Two slow sines give gusts and lulls.

  gust() {
    const t = (this.tick * TICK_MS) / 1000;
    return clamp(
      0.5 + 0.35 * Math.sin(t * 0.37) + 0.25 * Math.sin(t * 0.91 + 2),
      0,
      1,
    );
  }

  clumpOffset(i: number) {
    const t = (this.tick * TICK_MS) / 1000;
    const g = this.gust();
    const sway = 0.6 * g + (0.5 + 0.7 * g) * Math.sin(t * 1.9 + i * 1.7);
    return Math.round(CLUMPS[i][3] * sway);
  }

  get fireX() {
    const margin = this.W > 300 ? 28 : 10;
    return this.W - margin - 38;
  }

  step() {
    this.tick++;
    const g = this.gust();
    const fx = this.fireX;

    if (Math.random() < 0.06 + 0.16 * g) this.spawnLeaf();

    for (const leaf of this.leaves) {
      leaf.age++;
      if (leaf.grounded) {
        if (g > 0.6) leaf.x += 0.8;
        leaf.ttl--;
      } else {
        leaf.x += leaf.vx * (0.5 + g);
        leaf.y += leaf.drop + Math.sin(leaf.age * 0.35 + leaf.phase) * 0.5;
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

    if (Math.random() < 0.07) {
      this.spawnSpark(fx + Math.random() * 5 - 2, GROUND - 15);
    }
    for (const s of this.sparks) {
      s.x += s.vx + g * 0.6;
      s.y += s.vy;
      s.life--;
    }
    this.sparks = this.sparks.filter((s) => s.life > 0);

    if (this.foxSwish >= 0) {
      this.foxSwish += 0.75;
      if (this.foxSwish >= 20) this.foxSwish = -1;
    } else if (--this.nextSwish <= 0) {
      this.foxSwish = 0;
      this.nextSwish = 90 + Math.random() * 90;
    }
  }

  spawnLeaf() {
    const i = Math.floor(Math.random() * CLUMPS.length);
    const [cx, cy, r] = CLUMPS[i];
    const a = (Math.random() * 2 - 1) * 1.1;
    this.leaves.push({
      x: TREE_X + cx + Math.cos(a) * r,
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

  px(x: number, y: number, colour: string) {
    this.ctx.fillStyle = colour;
    this.ctx.fillRect(Math.round(x), Math.round(y), 1, 1);
  }

  draw() {
    this.ctx.clearRect(0, 0, this.W, H);
    this.drawGrass();
    this.drawTree();
    this.drawCamp();
    this.drawLeaves();
    this.drawSparks();
  }

  drawGrass() {
    const fx = this.fireX;
    for (let x = 2; x < this.W - 2; x++) {
      if (hash(x) > 0.11 || Math.abs(x - fx) < 10) continue;
      const tall = hash(x + 0.5) > 0.5 ? 2 : 1;
      const colour = GRASS[hash(x + 0.25) > 0.5 ? 0 : 1];
      for (let k = 0; k < tall; k++) this.px(x, GROUND - k, colour);
      if (tall === 2) this.px(x + 1, GROUND, colour);
    }
  }

  drawTree() {
    // Limbs: lit on the left edge, shaded on the right.

    for (const [x0, y0, x1, y1, w0, w1] of LIMBS) {
      const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0));
      for (let i = 0; i <= steps; i++) {
        const t = i / steps;
        const w = Math.round(w0 + (w1 - w0) * t);
        const left = Math.round(x0 + (x1 - x0) * t - w / 2);
        const y = Math.round(y0 + (y1 - y0) * t);
        for (let k = 0; k < w; k++) {
          let colour = TRUNK.o;
          if (w >= 3 && k === 0) colour = TRUNK.h;
          else if (w >= 2 && k >= w - Math.ceil(w / 3)) colour = TRUNK.s;
          this.px(TREE_X + left + k, y, colour);
        }
      }
    }
    for (const dx of [-5, 3]) this.px(TREE_X + dx, GROUND, TRUNK.s);
    for (const [x, y, n] of LENTICELS) {
      for (let k = 0; k < n; k++) this.px(TREE_X + x + k, y, TRUNK.h);
    }

    // Canopy: each pixel takes the front-most clump that covers it and shades
    // by where it sits on that clump, with light from top left.

    const pal = CANOPY;
    const offsets = CLUMPS.map((_, i) => this.clumpOffset(i));
    for (let y = 0; y < 38; y++) {
      for (let x = TREE_X - 34; x <= TREE_X + 36; x++) {
        let hit = -1;
        for (let i = CLUMPS.length - 1; i >= 0; i--) {
          const [cx, cy, r] = CLUMPS[i];
          const dx = x - (TREE_X + cx + offsets[i]);
          const dy = y - cy;
          if (dx * dx + dy * dy <= r * r + r * 0.5) {
            hit = i;
            break;
          }
        }
        if (hit < 0) continue;
        const [cx, cy, r] = CLUMPS[hit];
        const dx = x - (TREE_X + cx + offsets[hit]);
        const dy = y - cy;
        const n = (dx + dy * 1.3) / r;
        let colour = pal.o;
        if (n < -0.6) colour = pal.h;
        else if (n > 0.95 && y > 22) colour = pal.r;
        else if (n > 0.55) colour = pal.s;

        // Blossom flecks, fixed to the clump so they sway with it.

        const fleck = hash(dx * 13.7 + dy * 7.3 + hit * 3.1);
        if (colour === pal.o && fleck < 0.08) colour = pal.h;
        else if (colour === pal.s && fleck < 0.08) colour = pal.o;
        this.px(x, y, colour);
      }
    }
  }

  drawCamp() {
    const { ctx } = this;
    const fx = this.fireX;
    const g = this.gust();

    // Fox: the logo sprite mirrored, so its tail points away from the fire.

    if (foxImage.complete && foxImage.naturalWidth) {
      let frame = 0;
      if (this.foxSwish >= 0) frame = 1 + (Math.floor(this.foxSwish) % 10);
      const x = fx - 12 - FOX_W;
      ctx.save();
      ctx.translate(x + FOX_W, 0);
      ctx.scale(-1, 1);
      // prettier-ignore
      ctx.drawImage(
        foxImage,
        frame * FOX_W, 0, FOX_W, FOX_H,
        0, H - FOX_H, FOX_W, FOX_H,
      );
      ctx.restore();
    }

    const catX = fx + 11;
    ctx.drawImage(catSprite, catX, H - catSprite.height);
    if (this.tick % 64 < 2) {
      const top = H - catSprite.height;
      for (const [ex, ey] of CAT_EYES) {
        this.px(catX + ex, top + ey, CAT.palette.o);
      }
    }
    ctx.drawImage(logsSprite, fx - 8, H - logsSprite.height);

    // Flame: eleven columns whose heights flicker. Higher rows lean downwind.

    const ff = Math.floor(this.tick / 2);
    const base = GROUND - 2;
    for (let i = -5; i <= 5; i++) {
      const flicker = Math.round(
        1.5 * Math.sin(ff * 1.7 + i * 1.3) + 0.8 * Math.sin(ff * 2.9 + i * 2.1),
      );
      const h = Math.max(1, Math.round(14 - 2.3 * Math.abs(i)) + flicker);
      for (let k = 0; k < h; k++) {
        const rel = k / h;
        const lean = Math.round(k * k * 0.012 * (0.5 + g * 1.5));
        let colour = FLAME.o;
        if (Math.abs(i) <= 1 && rel < 0.3) colour = FLAME.core;
        else if (Math.abs(i) <= 3 && rel < 0.55) colour = FLAME.y;
        else if (rel > 0.78 || Math.abs(i) === 5) colour = FLAME.r;
        this.px(fx + i + lean, base - k, colour);
      }
    }
  }

  drawLeaves() {
    for (const leaf of this.leaves) {
      const colour = PETALS[leaf.colour];
      const x = Math.round(leaf.x);
      const y = Math.round(leaf.y);
      const turn = leaf.grounded
        ? 0
        : Math.floor(leaf.age / 3 + leaf.phase) % 3;
      this.px(x, y, colour);
      if (!leaf.big) continue;
      if (turn === 0) this.px(x + 1, y, colour);
      if (turn === 1) this.px(x, y - 1, colour);
    }
  }

  drawSparks() {
    for (const s of this.sparks) {
      const colour = s.life > 10 ? FLAME.y : s.life > 5 ? FLAME.o : FLAME.r;
      this.px(s.x, s.y, colour);
    }
  }
}

// Lifecycle. A client-side page swap replaces the canvas, so each page load
// drops the old scene and its observers and builds a new one. The loop runs
// only while the canvas is on screen and the tab is visible. Under reduced
// motion it never runs, and the scene holds its first frame.

const still = matchMedia("(prefers-reduced-motion: reduce)");

let scene: Scene | null = null;
let onScreen = false;
let frameId = 0;
let last = 0;
let owed = 0;

const viewObserver = new IntersectionObserver((entries) => {
  const entry = entries.at(-1);
  if (!entry?.target.isConnected) return;

  onScreen = entry.isIntersecting;
  sync();
});

const shouldRun = () =>
  scene !== null && onScreen && !document.hidden && !still.matches;

function loop(now: number) {
  frameId = 0;
  if (!scene || !shouldRun()) return;

  owed = Math.min(owed + now - last, TICK_MS * 4);
  last = now;
  let stepped = false;
  while (owed >= TICK_MS) {
    owed -= TICK_MS;
    scene.step();
    stepped = true;
  }
  if (stepped) scene.draw();
  frameId = requestAnimationFrame(loop);
}

// Starts the loop if it should run and is not running. A stopped loop ends
// itself on its next frame.

function sync() {
  if (!shouldRun() || frameId) return;

  last = performance.now();
  owed = 0;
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

  for (let i = 0; i < PREWARM_TICKS; i++) scene.step();
  scene.draw();
  viewObserver.observe(canvas);
}

foxImage.addEventListener("load", () => scene?.draw());
document.addEventListener("visibilitychange", sync);
still.addEventListener("change", sync);
document.addEventListener("astro:page-load", setup);
