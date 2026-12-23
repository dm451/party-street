const $ = (s) => document.querySelector(s),
  canvas = $("canvas"),
  g = canvas.getContext("2d"),
  video = $("video"),
  W = 800,
  H = 480;
const ink = "#17142e",
  paper = "#fff3d5",
  gold = "#ffce5a",
  pink = "#ff657e",
  mint = "#63efd3",
  blue = "#91bcff";
const art = {},
  T = data.tiles,
  S = data.sprites,
  solid = new Set(data.solids),
  round = Math.round,
  clamp = (x, a, b) => Math.min(b, Math.max(a, x)),
  dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const point = (x, y) => ({ x: x * 32 + 16, y: y * 32 + 16 });
function rng(seed) {
  return () =>
    (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296;
}
function rect(x, y, w, h, c, ctx = g) {
  ctx.fillStyle = c;
  ctx.fillRect(round(x), round(y), round(w), round(h));
}
function oval(x, y, w, h, c) {
  g.fillStyle = c;
  g.beginPath();
  g.ellipse(round(x), round(y), w, h, 0, 0, 7);
  g.fill();
}
function path(points, c) {
  g.fillStyle = c;
  g.beginPath();
  for (let [x, y] of points) g.lineTo(round(x), round(y));
  g.closePath();
  g.fill();
}
function stroke(x, y, r, c, w = 2, a = 0, b = 7) {
  g.beginPath();
  g.arc(x, y, r, a, b);
  g.lineWidth = w;
  g.strokeStyle = c;
  g.stroke();
}
const fontCache = {};
function normText(s) {
  return String(s)
    .replace(/[‘’]/g, "'")
    .replace(/[“”]/g, '"')
    .replace(/…/g, "...")
    .replace(/[–—]/g, "-");
}
function fontScale(size) {
  return size >= 28 ? 3 : size >= 15 ? 2 : 1;
}
function fontTint(col) {
  if (!fontCache[col]) {
    const img = art.font_pixel,
      c = document.createElement("canvas");
    c.width = img.width;
    c.height = img.height;
    const ctx = c.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(img, 0, 0);
    ctx.globalCompositeOperation = "source-in";
    ctx.fillStyle = col;
    ctx.fillRect(0, 0, c.width, c.height);
    fontCache[col] = c;
  }
  return fontCache[col];
}
function textWidth(s, size = 16) {
  const F = data.font;
  if (!art.font_pixel || !F) {
    g.font = "bold " + size + "px monospace";
    return g.measureText(s).width;
  }
  const sc = fontScale(size),
    str = normText(s);
  let w = 0;
  for (const ch of str) {
    if (ch === " ") w += F.space;
    else {
      const m = F.glyphs[ch] || F.glyphs["?"];
      w += m[2] + F.gap;
    }
  }
  return Math.max(0, w - F.gap) * sc;
}
function drawPixelText(s, x, y, col, sc, ctx = g) {
  const F = data.font,
    atlas = fontTint(col),
    cell = F.cell,
    cols = F.cols;
  let cx = round(x),
    cy = round(y - (cell * sc) / 2);
  for (const ch of s) {
    if (ch === " ") {
      cx += F.space * sc;
      continue;
    }
    const m = F.glyphs[ch] || F.glyphs["?"];
    const [idx, ox, gw] = m;
    const sx = (idx % cols) * cell + ox,
      sy = Math.floor(idx / cols) * cell;
    ctx.drawImage(atlas, sx, sy, gw, cell, cx, cy, gw * sc, cell * sc);
    cx += (gw + F.gap) * sc;
  }
}
function text(s, x, y, col = paper, size = 16, align = "left", bold = true) {
  if (!art.font_pixel || !data.font) {
    g.font = (bold ? "bold " : "") + size + "px monospace";
    g.textAlign = align;
    g.textBaseline = "middle";
    g.fillStyle = col;
    g.fillText(s, round(x), round(y));
    return;
  }
  const str = normText(s),
    sc = fontScale(size),
    w = textWidth(str, size);
  let sx = x;
  if (align === "center") sx = x - w / 2;
  else if (align === "right") sx = x - w;
  if (col !== ink) drawPixelText(str, sx + sc, y + sc, ink, sc);
  drawPixelText(str, sx, y, col, sc);
}
function mid(s, x, y, col, size) {
  text(s, x, y, col, size, "center");
}
function spr(sheet, name, x, y, w, h, ctx = g) {
  const r = S[sheet][name];
  ctx.drawImage(
    art[sheet],
    r.x,
    r.y,
    r.w,
    r.h,
    round(x),
    round(y),
    round(w ?? r.w),
    round(h ?? r.h),
  );
}
function sprC(sheet, name, cx, cy, w, h, rot = 0, flipX = false, ctx = g) {
  const r = S[sheet][name],
    dw = w ?? r.w,
    dh = h ?? r.h;
  ctx.save();
  ctx.translate(round(cx), round(cy));
  if (rot) ctx.rotate(rot);
  if (flipX) ctx.scale(-1, 1);
  ctx.drawImage(art[sheet], r.x, r.y, r.w, r.h, round(-dw / 2), round(-dh / 2), round(dw), round(dh));
  ctx.restore();
}
function nineSlice(name, x, y, w, h, ctx = g) {
  const r = S.ui_hud[name],
    img = art.ui_hud;
  x = round(x);
  y = round(y);
  w = round(w);
  h = round(h);
  const s = r.slice || 16;
  const ds = Math.min(Math.ceil(s * 0.75), Math.floor(w / 2), Math.floor(h / 2));
  const sw = r.w - 2 * s,
    sh = r.h - 2 * s;
  const mw = Math.max(0, w - 2 * ds),
    mh = Math.max(0, h - 2 * ds);
  // 4 corners
  ctx.drawImage(img, r.x, r.y, s, s, x, y, ds, ds);
  ctx.drawImage(img, r.x + r.w - s, r.y, s, s, x + w - ds, y, ds, ds);
  ctx.drawImage(img, r.x, r.y + r.h - s, s, s, x, y + h - ds, ds, ds);
  ctx.drawImage(img, r.x + r.w - s, r.y + r.h - s, s, s, x + w - ds, y + h - ds, ds, ds);
  // Tile edges & center (1:1 pixel texture, never stretched blocky)
  for (let dx = 0; dx < mw; dx += sw) {
    const cw = Math.min(sw, mw - dx);
    ctx.drawImage(img, r.x + s, r.y, cw, s, x + ds + dx, y, cw, ds);
    ctx.drawImage(img, r.x + s, r.y + r.h - s, cw, s, x + ds + dx, y + h - ds, cw, ds);
  }
  for (let dy = 0; dy < mh; dy += sh) {
    const ch = Math.min(sh, mh - dy);
    ctx.drawImage(img, r.x, r.y + s, s, ch, x, y + ds + dy, ds, ch);
    ctx.drawImage(img, r.x + r.w - s, r.y + s, s, ch, x + w - ds, y + ds + dy, ds, ch);
  }
  for (let dy = 0; dy < mh; dy += sh) {
    const ch = Math.min(sh, mh - dy);
    for (let dx = 0; dx < mw; dx += sw) {
      const cw = Math.min(sw, mw - dx);
      ctx.drawImage(img, r.x + s, r.y + s, cw, ch, x + ds + dx, y + ds + dy, cw, ch);
    }
  }
}
function barSlice(name, x, y, w, h, ctx = g) {
  w = round(w);
  h = round(h);
  if (w <= 0 || h <= 0) return;
  const r = S.ui_hud[name],
    img = art.ui_hud,
    sx = r.slice_x || 6,
    sw = r.w - 2 * sx,
    ds = Math.min(sx, Math.floor(w / 2));
  x = round(x);
  y = round(y);
  ctx.drawImage(img, r.x, r.y, sx, r.h, x, y, ds, h);
  const mw = w - 2 * ds;
  for (let dx = 0; dx < mw; dx += sw) {
    const cw = Math.min(sw, mw - dx);
    ctx.drawImage(img, r.x + sx, r.y, cw, r.h, x + ds + dx, y, cw, h);
  }
  ctx.drawImage(img, r.x + r.w - sx, r.y, sx, r.h, x + w - ds, y, ds, h);
}
function panelFor(c, edge) {
  if (edge === gold) return "panel_gold";
  if (edge === mint) return "panel_mint";
  if (edge === blue) return "panel_blue";
  if (edge === pink) return "panel_pink";
  if (edge === "#bf9aff") return "panel_purple";
  if (edge === "#758fb0") return "panel_slate";
  if (edge === "#9486ba" || edge === "#9d8ec5") return "panel_dialog";
  return "panel_default";
}
function box(x, y, w, h, c = "#211e3a", edge = "#67618d") {
  nineSlice(panelFor(c, edge), x, y, w + 2, h + 4);
}
function sparkName(c) {
  if (c === mint) return "spark_mint";
  if (c === pink) return "spark_pink";
  if (c === paper) return "spark_paper";
  return "spark_gold";
}
function star(x, y, c = gold, s = 4) {
  const sz = Math.max(4, round(s * 2.5));
  sprC("objects_fx", sparkName(c), x, y, sz, sz);
}
// Typeset both halves together with the same 2x font grid as the world.
const signText = {
  1657: ["FLY", "#1e2533", mint],
  1659: ["Perth", "#1d4e89", paper],
  1752: ["BUS", "#2b5c9e", paper],
  1754: ["CAR", "#2e7d32", paper],
};
function tile(t, x, y, ctx = g, z = 1) {
  const k = data.ids[t];
  ctx.drawImage(
    art.atlas,
    (k % 32) * 32,
    (k >> 5) * 32,
    32,
    32,
    round(x),
    round(y),
    32 * z,
    32 * z,
  );
  if (signText[t] && z === 1) {
    const [name, bg, fg] = signText[t];
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    rect(x - 28, y + 6, 56, 20, bg, ctx);
    drawPixelText(name, x - 2 * round(textWidth(name, 16) / 4), y + 16, fg, 2, ctx);
    ctx.restore();
  }
}
let map,
  ground,
  canopy,
  camera = { x: 0, y: 0 },
  current = "";
const lightTileSet = new Set(T.lights),
  yardHideSet = new Set(T.yard_hide_decor);
function loadMap(id, force = false, omit = null) {
  if (id === current && !force) return;
  current = id;
  map = data.maps[id];
  ground = document.createElement("canvas");
  ground.width = map.w * 32;
  ground.height = map.h * 32;
  canopy = ground.cloneNode();
  map.block = new Uint8Array(map.w * map.h);
  map.water = [];
  map.lights = [];
  for (const { name, tiles, above, shadow, opacity } of map.layers) {
    const ctx = (above ? canopy : ground).getContext("2d");
    let shade;
    if (shadow || opacity !== 255) {
      shade = ground.cloneNode();
    }
    const target = shade ? shade.getContext("2d") : ctx;
    tiles.forEach((t, i) => {
      if (!t || omit?.has(t) || (id === "yard" && name === "decor" && yardHideSet.has(t)))
        return;
      if (solid.has(t)) map.block[i] = 1;
      const x = (i % map.w) * 32,
        y = Math.floor(i / map.w) * 32 +
          (id === "home" && (t === 1269 || t === 1289) ? 8 : 0);
      if (t === T.water) map.water.push({ x, y });
      if (lightTileSet.has(t))
        map.lights.push({ x: x + 16, y: y + 14, torch: t === T.torch_tile });
      // Contact shadows underneath counter fronts and low furniture.
      if (name === "walls" || name === "supports") {
        const offset = T.shadow_offsets[t] || 0;
        if (offset) {
          rect(x + 2, y + offset - 2, 30, 5, "#20153838", target);
          rect(x + 4, y + offset + 3, 28, 2, "#24153826", target);
        }
      }
      tile(t, x, y, target);
    });
    if (shade) {
      if (shadow) {
        target.globalCompositeOperation = "source-in";
        rect(0, 0, shade.width, shade.height, "#201535", target);
      }
      ctx.save();
      ctx.globalAlpha = opacity / 255;
      ctx.drawImage(shade, 0, 0);
      ctx.restore();
    }
  }
}
function view(x, y, overscan = false, zoom = 1) {
  const limit = (v, dim, w) =>
    dim < w ? (dim - w) / 2 : clamp(v - w / 2, 0, dim - w);
  // Clamp the visible part of a zoomed shot, including on small maps.
  const visible = W / zoom;
  camera.x = round(limit(x, ground.width, visible) - (W - visible) / 2);
  camera.y = round(overscan ? y - H / 2 : limit(y, ground.height, H));
  g.save();
  g.translate(
    -camera.x + (shake ? round(Math.sin(now * 18) * shake) : 0),
    -camera.y + (shake ? round((Math.cos(now * 13) * shake) / 2) : 0),
  );
  g.drawImage(ground, 0, 0);
  for (let { x, y } of map.water) {
    if (
      x < camera.x - 32 ||
      x > camera.x + W ||
      y < camera.y - 32 ||
      y > camera.y + H
    )
      continue;
    const t = now / 28 + x * 0.03 + y * 0.075;
    if (Math.sin(t) > 0.4) {
      sprC("objects_fx", "water_ripple", x + 14 + Math.sin(t) * 5, y + 14 + Math.cos(t) * 6);
    }
  }
  if (current === "airport" || current === "street") {
    const fountains =
      current === "airport"
        ? [
            [70, 29],
            [30, 41],
            [50, 35],
          ]
        : [[16, 11]];
    for (let [x, y] of fountains)
      for (let i = 0; i < 10; i++) {
        let t = ((now + i * 9) % 47) / 47;
        sprC(
          "objects_fx",
          "water_drop",
          x * 32 + Math.sin(i * 2.3) * t * 32,
          y * 32 - 19 + t * t * 30,
        );
      }
  }
}
function finishView() {
  g.drawImage(canopy, 0, 0);
  for (let l of map.lights) {
    if (
      Math.abs(l.x - camera.x - 400) > 540 ||
      Math.abs(l.y - camera.y - 240) > 370
    )
      continue;
    glow(
      l.x,
      l.y,
      95 + 4 * Math.sin(now / 10 + l.x),
      l.torch ? "#ff863f66" : "#ffe2953c",
    );
  }
  if (current === "home" || current === "hall") {
    const x = current === "home" ? 560 : 208;
    const y = current === "home" ? 112 : 88;
    glow(x, y, 128 + 7 * Math.sin(now / 5), "#ff983c52");
    for (let i = 0; i < 6; i++) {
      const t = ((now + i * 17) % 60) / 60;
      sprC("objects_fx", "ember", x + Math.sin(i * 2 + t * 4) * 11, y + 4 - t * 18);
    }
  }
  if (current === "den") glow(413, 91, 140, "#8986ff3b");
  if (current === "mary") glow(433, 140, 133, "#7ad4ff38");
  g.restore();
}
function glow(x, y, r, c) {
  const a = g.createRadialGradient(x, y, 0, x, y, r);
  a.addColorStop(0, c);
  a.addColorStop(1, "#fee79000");
  rect(x - r, y - r, r * 2, r * 2, a);
}
function dim(x, y, r = 195, deep = 0.93) {
  const grd = g.createRadialGradient(x, y, 20, x, y, r);
  grd.addColorStop(0, "#19143400");
  grd.addColorStop(0.55, "#17143052");
  grd.addColorStop(1, "rgba(9,7,28," + deep + ")");
  rect(0, 0, W, H, grd);
}
const hues = {
  dylan: gold,
  gianni: mint,
  mary: pink,
  missy: "#bf9aff",
  frisket: blue,
};
const shadowByActor = {
  dylan: "shadow_gold",
  gianni: "shadow_mint",
  mary: "shadow_pink",
  missy: "shadow_purple",
  frisket: "shadow_blue",
};
const cap = (s) => s[0].toUpperCase() + s.slice(1);
// Only tint clothing pixels. Keep hair, skin and outline colours intact.
const looks = {};
function travelLook(img, name, tint) {
  const key = name + tint;
  if (!looks[key]) {
    const fh = data.actors?.[name]?.frame_h || 64,
      yMin = Math.round(fh * 0.52),
      yMax = Math.round(fh * 0.8);
    let pic = document.createElement("canvas");
    pic.width = img.width;
    pic.height = img.height;
    let ctx = pic.getContext("2d");
    ctx.drawImage(img, 0, 0);
    let pixels = ctx.getImageData(0, 0, img.width, img.height),
      a = pixels.data;
    for (let i = 0; i < a.length; i += 4) {
      let y = Math.floor(i / 4 / img.width) % fh;
      if (!a[i + 3] || y < yMin || y > yMax) continue;
      let [r, g, b] = [a[i], a[i + 1], a[i + 2]],
        hi = Math.max(r, g, b),
        lo = Math.min(r, g, b);
      if (hi < 48 || hi - lo < 22 || (r > g && g > b && r > 155)) continue;
      const palette = [
        [29, 126, 141],
        [201, 77, 105],
        [227, 161, 52],
        [96, 87, 185],
        [76, 136, 64],
        [34, 91, 168],
      ][tint % 6];
      for (let j = 0; j < 3; j++)
        a[i + j] = Math.min(245, lo + (palette[j] * (hi - lo)) / 177);
    }
    ctx.putImageData(pixels, 0, 0);
    looks[key] = pic;
  }
  return looks[key];
}
function actor(
  name,
  x,
  y,
  dir = 0,
  walk = false,
  z = 1,
  phase = 0,
  tint = 0,
  swing = 0,
) {
  const img = art[name],
    meta = data.actors?.[name];
  if (meta) {
    const fw = meta.frame_w,
      fh = meta.frame_h,
      sc = z >= 2 ? meta.menu_scale || 3 : (meta.scale || 2) * z,
      foot = meta.foot_y || fh - 5;
    let row = dir,
      frame = 0;
    if (swing && meta.attack_frames) {
      row = meta.attack_row + dir;
      frame = clamp(
        Math.floor((1 - Math.abs(swing) / 13) * meta.attack_frames),
        0,
        meta.attack_frames - 1,
      );
    } else if (walk) {
      row = dir;
      frame = 1 + (Math.floor((now + phase) / 5) % meta.walk_frames);
    } else if (meta.idle_frames) {
      row = meta.idle_row + dir;
      frame = Math.floor((now + phase) / 14) % meta.idle_frames;
    }
    g.save();
    g.translate(round(x), round(y));
    sprC("objects_fx", "shadow_actor", 0, 5 * z, 22 * sc, 6 * sc);
    const sheet = tint ? travelLook(img, name, tint) : img;
    const left = round((-fw * sc) / 2),
      top = round((5 - foot) * sc);
    if (name === "missy" && walk && !swing && (dir === 0 || dir === 3)) {
      // PixelLab's frontal strides lift both hands together. Sample the
      // right sleeve half a cycle later, keeping head and feet in phase.
      const cut = dir === 0 ? 27 : 26;
      const opposite =
        1 + ((frame - 1 + meta.walk_frames / 2) % meta.walk_frames);
      for (const [x, y, w, h, f] of [
        [0, 0, fw, 21, frame],
        [0, 21, cut, 8, frame],
        [cut, 21, fw - cut, 8, opposite],
        [0, 29, fw, fh - 29, frame],
      ])
        g.drawImage(
          sheet,
          f * fw + x,
          row * fh + y,
          w,
          h,
          left + x * sc,
          top + y * sc,
          w * sc,
          h * sc,
        );
    } else
      g.drawImage(
        sheet,
        frame * fw,
        row * fh,
        fw,
        fh,
        left,
        top,
        round(fw * sc),
        round(fh * sc),
      );
    g.restore();
    return;
  }
  const beast = img.height < 256,
    w = beast ? img.height : 64,
    cols = beast ? Math.max(1, Math.floor(img.width / w)) : 9;
  const frame =
    name === "stray_dog" && !walk
      ? 2
      : beast
        ? Math.floor((now + phase) / (cols >= 6 ? (walk ? 5 : 10) : 12)) % cols
        : swing
          ? swing > 0
            ? 3
            : 7
          : walk
            ? 1 + (Math.floor((now + phase) / 6) % 8)
            : 0;
  g.save();
  g.translate(round(x), round(y));
  if (beast && dir === 1) g.scale(-1, 1);
  const hoof = name === "goat" || name === "giant_goat";
  sprC(
    "objects_fx",
    "shadow_actor",
    0,
    hoof ? 7 : 6 * z,
    w * z * 0.72,
    hoof ? 16 : 14 * z,
  );
  g.drawImage(
    tint ? travelLook(img, name, tint) : img,
    frame * w,
    beast ? 0 : dir * w,
    w,
    w,
    round((-w * z) / 2),
    round(
      hoof
        ? 10 - w * z
        : name === "stray_dog"
          ? (6 - [35, 35, 36, 35, 36, 36][frame]) * z
          : (8 - w) * z,
    ),
    round(w * z),
    round(w * z),
  );
  g.restore();
}
function label(s, x, y, c = gold) {
  s = controls(s);
  const w = Math.ceil(textWidth(s, 15)) + 30;
  box(round(x - w / 2), y - 16, w, 32, ink, c);
  mid(s, x, y, c, 15);
}
function pinName(c) {
  if (c === mint) return "pin_mint";
  if (c === pink) return "pin_pink";
  if (c === "#bf9aff") return "pin_purple";
  if (c === blue) return "pin_blue";
  return "pin_gold";
}
function pin(x, y, c = gold) {
  y += Math.sin(now * 0.09) * 4;
  sprC("ui_hud", pinName(c), x, y - 3);
}
function logo(cx, y) {
  const sign = art.title_logo;
  g.drawImage(sign, cx - sign.width, y, sign.width * 2, sign.height * 2);
}
function skyline() {
  g.drawImage(art.backdrop_ending, 0, 0, W, H);
  for (const [i, n] of ["gianni", "dylan", "mary", "missy"].entries()) {
    let x = 184 + 88 * i,
      y = 450 + (i % 2) * 6;
    actor(n, x, y, 0, true, 2, i * 11);
  }
}
