// The top of the page: three painted scenes that dissolve into each other in
// chunky pixels, with the logo and text box drifting in front as you scroll.
const hero = document.querySelector(".hero"),
  canvas = hero.querySelector(".scene"),
  ctx = canvas.getContext("2d"),
  logo = hero.querySelector(".logo"),
  box = hero.querySelector(".dialogue"),
  still = matchMedia("(prefers-reduced-motion: reduce)");
const W = 400, H = 240; // every painting is this size
const HOLD = 7000, WIPE = 1700, CELL = 4;
// The column to keep in the middle when a narrow screen can't show it all.
const scenes = [["cuenca", 292], ["airport", 312], ["outback", 236]];
const SPARKS = [0xffd6f4ff, 0xff61c6ff, 0xff7462fc]; // cream, gold, pink as ABGR
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

let paint, out, w, h, index = 0, since = 0, drawn = "";

async function load([name, focus]) {
  const img = new Image();
  img.src = `img/bg-${name}.png`;
  await img.decode();
  const c = new OffscreenCanvas(W, H).getContext("2d");
  c.drawImage(img, 0, 0);
  return { pixels: new Uint32Array(c.getImageData(0, 0, W, H).data.buffer), focus };
}

function resize() {
  // Cover the hero with square, equal pixels: whole device pixels per art pixel.
  const dpr = devicePixelRatio || 1,
    bw = hero.clientWidth, bh = hero.clientHeight,
    scale = Math.ceil(Math.max(bw / W, bh / H) * dpr) / dpr;
  w = Math.min(W, Math.ceil(bw / scale));
  h = Math.min(H, Math.ceil(bh / scale));
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w;
    canvas.height = h;
    out = ctx.createImageData(w, h);
  }
  canvas.style.width = w * scale + "px";
  canvas.style.height = h * scale + "px";
  drawn = "";
}

function draw(from, to, t) {
  const px = new Uint32Array(out.data.buffer),
    // Wide screens show the painting dead centre; narrow ones follow its subject.
    left = (s) => Math.round(Math.max(0, Math.min(W - w, w > 260 ? (W - w) / 2 : s.focus - w / 2))),
    ax = left(from), bx = left(to), top = Math.round((H - h) * 0.12), // crop from the bottom: the street covers it anyway
    reach = t * 1.6 - 0.3;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const cx = (x / CELL) | 0, cy = (y / CELL) | 0,
        // The front sweeps corner to corner, broken up by an ordered dither.
        order = 0.62 * (cx * CELL) / w + 0.2 * (1 - (cy * CELL) / h) + 0.18 * (BAYER[(cy & 3) * 4 + (cx & 3)] / 15),
        past = reach - order;
      let sx = x, sy = y;
      if (past > -0.16 && past < 0.2) { // near the front, each cell is one fat pixel
        sx = Math.min(w - 1, cx * CELL + 2);
        sy = Math.min(h - 1, cy * CELL + 2);
      }
      px[y * w + x] = past > 0 && past < 0.05 ? SPARKS[(past * 60) | 0]
        : past > 0 ? to.pixels[(sy + top) * W + sx + bx]
        : from.pixels[(sy + top) * W + sx + ax];
    }
  ctx.putImageData(out, 0, 0);
}

function frame(now) {
  requestAnimationFrame(frame);
  const y = Math.max(0, scrollY);
  if (y > hero.offsetHeight) return;
  if (!still.matches) {
    // Near things move faster than far ones.
    canvas.style.transform = `translateY(${Math.round(y * 0.4)}px)`;
    logo.style.transform = `translateY(${Math.round(y * -0.22)}px)`;
    box.style.transform = `translateY(${Math.round(y * -0.08)}px)`;
  }
  if (now - since > HOLD + WIPE) {
    index = (index + 1) % paint.length;
    since = now;
  }
  const t = still.matches ? 0 : Math.max(0, (now - since - HOLD) / WIPE),
    key = index + ":" + t;
  if (key === drawn) return;
  draw(paint[index], paint[(index + 1) % paint.length], t);
  drawn = key;
}

paint = await Promise.all(scenes.map(load));
new ResizeObserver(resize).observe(hero);
resize();
since = performance.now();
requestAnimationFrame(frame);
