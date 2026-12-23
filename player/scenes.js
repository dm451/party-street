// Cue numbers follow the original RTF paragraphs, including blank lines.
const quests = {
  24: [
    "home",
    "McMartin pizza",
    "Search the house for all four ingredients.",
    "Hold Z to search a sparkle. Then time each toss with Z.",
  ],
  146: [
    "bus",
    "Cuenca gauntlet",
    "Fight through stray dogs and street chaos to the bus stop.",
    "Hold Z to combo. Tap X to dodge. Press Z at the bus door.",
  ],
  186: [
    "yard",
    "The back way",
    "Activate the numbered pads in order.",
    "X dashes. Z lights pads. Snowflakes freeze traps.",
  ],
  290: [
    "airport",
    "Final call",
    "Search the terminal shops for Gianni and Mary before boarding.",
    "Clear each rush, then ask the clerk. Hold C for the map.",
  ],
  349: [
    "road",
    "Out of Perth",
    "Dodge wildlife on the way to the bush.",
    "Z boosts, X brakes. Three green gates give a shield.",
  ],
  366: [
    "bush",
    "Into the bush",
    "Scout four trails and clear the ambushes.",
    "Clear each ambush. Explore side paths for pizza.",
  ],
  375: [
    "farm",
    "Mind the goats",
    "Defeat the herd and the giant goat.",
    "Lure charges into fences. Strike for double damage.",
  ],
  385: [
    "hall",
    "Lights out",
    "Light the sconces and reach the north doors.",
    "Press Z by each flame. Hold Z to fight off spiders.",
  ],
  420: [
    "hall",
    "Missing Missy",
    "Collect three keys to open the east stairs.",
    "Find three keys. Cut webs with Z or dash through them.",
  ],
  458: [
    "cellar",
    "In the dark",
    "Find six torches and escape through the gate.",
    "Collect each torch. Its flash stuns nearby spiders.",
  ],
  522: [
    "den",
    "Fite me m8",
    "Fight Missy with Gianni and Mary.",
    "Dodge the rings with X. Chain hits to trigger team attacks.",
  ],
  552: [
    "den",
    "The Fab Duo",
    "Defeat both Missy and Frisket.",
    "Reflect shots with Z. Dash across shockwaves with X.",
  ],
};
const events = [
  ...Object.keys(data.script).map(Number),
  ...Object.keys(quests).map(Number),
  64,
  596,
].sort((a, b) => a - b);
const locations = {
  16: "home",
  77: "mary",
  129: "street",
  182: "yard",
  274: "airport",
  320: "plane",
  330: "perth",
  353: "bush",
  370: "farm",
  379: "hall",
  444: "cellar",
  463: "den",
  578: "room",
};
const sceneAt = (id) =>
  Object.keys(locations)
    .map(Number)
    .filter((n) => n <= id)
    .pop();
let knockBeat = 0,
  endStep = 0,
  introTime = 0,
  filmSkip = 0,
  filmArmed = false,
  filmHint = 0;
// Frames Z must be held to skip the film, and frames the hint stays up.
const FILM_HOLD = 90,
  FILM_HINT = 180;
let mode = "title",
  cue = 0,
  time = 0,
  now = 0,
  shake = 0,
  fade = 0,
  shown = 0,
  paused = false,
  practice = false,
  save = {},
  state,
  menuIndex = 0,
  menuKind = "",
  assist = false;
const key = "party-st-lpc-v2";
try {
  save = JSON.parse(localStorage.getItem(key)) || {};
} catch {}
assist = !!save.assist;
mute = !!save.mute;
let canSave = true;
function persist() {
  try {
    localStorage.setItem(key, JSON.stringify(save));
  } catch {
    canSave = false;
  }
}
function checkpoint(extra = {}) {
  if (practice) return;
  save.cue = cue;
  save.progress = extra;
  save.furthest = Math.max(save.furthest || 0, cue);
  persist();
}
function startIntro() {
  closeFilm();
  mode = "intro";
  introTime = 0;
  paused = practice = false;
  menuKind = "";
  fade = 0;
  playIntroMusic();
}
const introScratch = document.createElement("canvas");
function drawPixelatedBackdrop(img, blockSize, zoom = 1) {
  const dw = Math.max(1, Math.round(W / blockSize)),
    dh = Math.max(1, Math.round(H / blockSize));
  if (introScratch.width !== dw || introScratch.height !== dh) {
    introScratch.width = dw;
    introScratch.height = dh;
  }
  const sctx = introScratch.getContext("2d");
  sctx.imageSmoothingEnabled = false;
  const sw = img.width / zoom,
    sh = img.height / zoom,
    sx = (img.width - sw) / 2,
    sy = (img.height - sh) / 2;
  sctx.drawImage(img, sx, sy, sw, sh, 0, 0, dw, dh);
  g.drawImage(introScratch, 0, 0, dw, dh, 0, 0, W, H);
}
// Island in The Sun (Intro).mp3 is 14.232s (854 frames @ 60fps):
// 3.000s (180 frames) timed textbox + 4 Cuenca backdrops over the remaining 11.232s (168.5 frames each).
const INTRO_TOTAL_FRAMES = 854,
  INTRO_TEXT_FRAMES = 180;
function drawIntro() {
  rect(0, 0, W, H, ink);
  // Phase 0: 3-second unskippable opening text card (180 frames at 60fps)
  if (introTime < INTRO_TEXT_FRAMES) {
    for (let i = 0; i < 24; i++) {
      const sx = (i * 97 + 31) % W,
        sy = (i * 53 + 19) % H;
      if ((now + i * 7) % 40 < 28) rect(sx, sy, 2, 2, i % 3 ? paper : gold);
    }
    box(92, 184, 616, 112, "#1d1b36", "#9486ba");
    mid("A long time ago in a city far, far away...", 400, 240, paper, 21);
    return;
  }
  // Phases 1-4: 4 PixelLab Cuenca backdrops timed to finish on the exact beat Island in The Sun (Main) starts
  const slides = [
    art.backdrop_intro_1,
    art.backdrop_intro_2,
    art.backdrop_intro_3,
    art.backdrop_intro_4,
  ];
  const elapsed = introTime - INTRO_TEXT_FRAMES;
  const perSlide = (INTRO_TOTAL_FRAMES - INTRO_TEXT_FRAMES) / slides.length; // ~168.5 frames (2.81s) each
  const idx = Math.min(slides.length - 1, Math.floor(elapsed / perSlide));
  const local = elapsed - idx * perSlide;
  const cur = slides[idx];
  const prev = idx > 0 ? slides[idx - 1] : null;
  const holdZoom = 1 + 0.045 * clamp(local / perSlide, 0, 1);

  // First 30 frames of each slide: chunky pixel-mosaic zoom transition
  if (local < 30) {
    const p = local / 30;
    if (prev && p < 0.5) {
      const u = p * 2;
      const blk = Math.max(2, Math.round(2 + u * u * 26));
      drawPixelatedBackdrop(prev, blk, 1.045 + u * 0.14);
    } else {
      const u = prev ? (p - 0.5) * 2 : p;
      const blk = Math.max(1, Math.round(28 * Math.pow(1 - u, 2)));
      drawPixelatedBackdrop(cur, blk, 1.08 - u * 0.08);
    }
  } else {
    drawPixelatedBackdrop(cur, 1, holdZoom);
  }
  vignette();
  // Quick crisp fade out over the final 18 frames right into Dylan's house as Main kicks in!
  if (idx === slides.length - 1 && local > perSlide - 18) {
    const a = clamp((local - (perSlide - 18)) / 18, 0, 1);
    rect(0, 0, W, H, "rgba(12,9,31," + a + ")");
  }
}
function enter(id, progress = {}) {
  if (!(introPlaying && id >= 16 && id <= 24)) stopIntroMusic();
  if (id === 316) id = 320; // Retired gate challenge in older saves.
  if (!events.includes(id)) id = 16;
  let old = cue;
  cue = id;
  knockBeat = 0;
  time = shown = shake = 0;
  menuKind = "";
  paused = false;
  if (id === 596) {
    mode = "end";
    endStep = 0;
    score("title");
    sound("win");
    if (!practice) {
      save.done = true;
      save.cue = 0;
      save.furthest = 596;
      persist();
    }
    return;
  }
  checkpoint(progress);
  if (id === 64) {
    mode = "movie";
    filmSkip = 0;
    filmArmed = false;
    filmHint = 0;
    score("");
    video.hidden = false;
    video.currentTime = 0;
    playFilm();
    return;
  }
  const stage = quests[id]?.[0] || locations[sceneAt(id)];
  if (
    stage !== current ||
    !old ||
    quests[id] ||
    quests[old] ||
    [34, 149, 388, 423, 496].includes(id)
  )
    fade = 18;
  loadMap(stage);
  if (quests[id]) {
    mode = "brief";
    state = startGame(id, progress);
    score(
      {
        24: "day",
        186: "run",
        290: "air",
        349: "road",
        385: "dark",
        420: "dark",
        458: "dark",
        375: "boss",
        522: "boss",
        552: "boss",
      }[id] || "run",
    );
    return;
  }
  mode = "talk";
  score(
    id >= 379 && id <= 454
      ? "dark"
      : id >= 463 && id < 526
        ? "run"
        : id >= 274 && id < 330
          ? "air"
          : id >= 578
            ? "title"
            : "day",
  );
  if ([39, 41, 43].includes(id)) sound("ring");
  if ([102, 237, 252].includes(id)) sound("sting");
  if ([101, 268, 270].includes(id)) sound("zoom");
  if ([198, 217].includes(id)) sound("bark");
  if (id === 203) sound("dash");
  if (id === 204) sound("hug");
  if ([165, 173].includes(id)) {
    tone(43, 0.2, "square", 0.07);
    tone(42, 0.2, "square", 0.07, 0.18);
  }
  if ([466, 545].includes(id) || data.script[id][2].includes("angry")) {
    shake = 6;
    sound("hit");
  }
  if (id === 198) shake = 5;
  if ([509, 512].includes(id)) sound("bell");
  if (id === 561 || id === 564) sound("highfive");
}
function next() {
  enter(events[events.indexOf(cue) + 1]);
}
function advanceTalk() {
  const s = data.script[cue][1];
  if (shown < s.length) shown = s.length;
  else if (cue === 398 || cue === 399) {
    if (!knockBeat) knockBeat = 1;
  } else if (time > 6) next();
}
function skipHint() {
  return !padMode && matchMedia("(pointer: coarse)").matches
    ? "Hold to skip"
    : controls("Hold Z to skip");
}
function playFilm() {
  $("#skip").textContent = skipHint();
  video.muted = mute;
  video.volume = 0.8;
  video.play().catch(() => {
    if (mode !== "movie" || paused) return;
    // If browser blocks unmuted play, start muted automatically and unmute on next gesture.
    video.muted = true;
    video.play().catch(() => {});
  });
}
function closeFilm() {
  video.pause();
  video.hidden = $("#skip").hidden = true;
}
function finishFilm() {
  if (mode === "movie") {
    closeFilm();
    next();
  }
}
video.onended = finishFilm;
function vignette() {
  let grad = g.createRadialGradient(400, 217, 130, 400, 217, 491);
  grad.addColorStop(0, "#19162b00");
  grad.addColorStop(1, "#19122f88");
  rect(0, 0, 800, 480, grad);
}
function cast(dry = false) {
  const s = sceneAt(cue),
    t = clamp(time / 35, 0, 1),
    people = [];
  function place(n, x, y, d = 0, walk = false, z = 1) {
    let p = point(x, y);
    people.push({ ...p, n, d, walk, z });
    return p;
  }
  function group(x, y) {
    place("dylan", x - 0.8, y, 2);
    place("gianni", x - 2, y - 0.5, 2);
    place("mary", x + 0.8, y, 1);
    place("missy", x + 2, y - 0.5, 1);
  }
  let focus;
  if (s === 16) {
    if (!dry && cue >= 27 && cue < 34) {
      for (let i = 0; i < 3; i++) {
        let t = (now / 45 + i / 3) % 1;
        sprC(
          "objects_fx",
          "steam_puff",
          176 + 8 * Math.sin(i + t * 5),
          110 - 35 * t,
          6 + t * 8,
          8 + t * 10,
        );
      }
    }
    const meal = cue >= 34;
    place("gianni", meal ? 8 : 7, meal ? 13 : 6, 1);
    focus = place("dylan", meal ? 4 : 5, meal ? 13 : 6, 2);
    if (!dry && meal) {
      tile(T.pizza, 6 * 32, 13 * 32);
      for (let i = 0; i < 7; i++) {
        let a = now / 65 + i * 0.9;
        star(
          208 + 27 * Math.cos(a),
          430 + 17 * Math.sin(a),
          gold,
          3 + Math.sin(now / 11 + i) * 2,
        );
      }
      if (cue >= 37) {
        for (let x of [148, 266]) sprC("ui_hud", "pin_gold", x, 408, 22, 22);
      }
      if (cue >= 39 && cue < 48) {
        box(124 + Math.sin(now / 2) * 3, 336, 40, 30, ink, gold);
        sprC("ui_hud", "icon_music_gold", 144 + Math.sin(now / 2) * 3, 351, 22, 22);
      }
    }
    if (!dry && cue >= 48) {
      box(102, 336, 84, 30, ink, mint);
      sprC("ui_hud", "icon_phone", 120, 351, 20, 20);
      text("Mary", 134, 351, mint, 14);
    }
  }
  if (s === 77) {
    let near = cue === 83 ? t : cue > 83 ? 1 : 0;
    let back = cue === 95 ? t * 0.55 : cue > 95 ? 0.55 : 0;
    focus = place("mary", 15.9, 7.3, 1);
    place("gianni", 12.4 + near * 0.6, 8.1, 2, cue === 83 && t < 1);
    place(
      "dylan",
      13.8 + near * 0.45 - back,
      7.2,
      2,
      (cue === 83 || cue === 95) && t < 1,
    );
  }
  if (s === 129) {
    if (cue < 149) {
      place("mary", 24, 11, 1);
      place("gianni", 22, 12, 2);
      focus = place("dylan", 23, 11, 1);
      if (cue >= 140) {
        sprC("objects_fx", "shadow_actor", 760, 422, 22, 7);
        sprC("ui_hud", "icon_dollar", 760, 414 + Math.sin(now / 12) * 1.5, 22, 22);
        if (now % 24 < 12) star(768, 404, gold, 2.5);
      }
    } else {
      place(
        "mary",
        39,
        10.8 - ([165, 173].includes(cue) ? Math.sin(t * Math.PI) * 0.3 : 0),
        3,
      );
      place("gianni", 40, 12, 1);
      focus = place("dylan", 38, 12, 2);
      if (cue >= 165) sprC("ui_hud", "icon_music_gold", 1250, 280, 26, 26);
    }
  }
  if (s === 182) {
    let before = cue < 189,
      y = before ? 19 : 9;
    focus = place("dylan", 12, y, 2);
    place("gianni", 11, y + (before ? 0.1 : 0.6), 2);
    // Mary faces the boys until Missy comes out (202), sprints to hug on 203-208,
    // then steps down-right and faces everyone naturally from 209 onward.
    const sprint = cue === 203 ? clamp(time / 14, 0, 1) : 1;
    const settle = cue === 209 ? clamp(time / 18, 0, 1) : 1;
    let mx = 14,
      my = y,
      md = cue < 202 ? 1 : 2,
      mwalk = false;
    if (cue === 203) {
      mx = 14 + 1.35 * sprint;
      my = y - 0.35 * sprint;
      md = 2;
      mwalk = sprint < 1;
    } else if (cue >= 204 && cue <= 208) {
      mx = 15.35 + Math.sin(now * 0.5) * 0.06;
      my = y - 0.35;
      md = 2;
    } else if (cue >= 209) {
      mx = 15.35 - 0.15 * settle;
      my = y - 0.35 + 1.45 * settle;
      md = settle < 1 ? 0 : 1;
      mwalk = cue === 209 && settle < 1;
    }
    place("mary", mx, my, md, mwalk);
    if (cue >= 202)
      place(
        "missy",
        cue === 202 ? 13.8 + 2.0 * clamp(time / 20, 0, 1) : 15.8,
        cue === 202 ? 7.2 + 1.45 * clamp(time / 20, 0, 1) : 8.65,
        1,
        cue === 202 && time < 20,
      );
    if (cue >= 198 && cue <= 221)
      place(
        "dog",
        cue === 198
          ? 22 - 10.3 * clamp(time / 24, 0, 1)
          : cue < 217
            ? 11.7
            : cue === 217
              ? 12 + 4 * t
              : 16 + 12 * t,
        9.2,
        cue < 217 ? 1 : 2,
        true,
        1.25,
      );
  }
  if (s === 274) {
    if (cue <= 288) {
      focus = place("dylan", 49, 52, 2);
      place("missy", 51, 52, 1);
      for (let j = 0; j < 4; j++)
        tile(j % 2 ? T.suitcase2 : T.suitcase1, (48 + j) * 32, 53 * 32);
    } else {
      const hurry = cue === 314 ? t : 0;
      group(49.5, 11 - hurry);
      if (hurry)
        for (let p of people) {
          p.walk = t < 1;
          p.dir = 3;
        }
      focus = point(49.5, 11);
    }
    drawTravellers();
  }
  if (s === 320) {
    focus = point(13, 5);
    ["dylan", "missy", "mary", "gianni"].forEach((n, i) =>
      place(n, 10.5 + i * 2, 5, 2),
    );
  }
  if (s === 330) {
    focus = point(11, 10);
    group(11, cue === 330 ? 8.5 + 1.5 * clamp(time / 90, 0, 1) : 10);
    if (cue === 330 && time < 90)
      for (let p of people) {
        p.dir = 0;
        p.walk = true;
      }
    if (cue <= 339) sprC("ui_hud", "icon_music_mint", 390, 265, 24, 24);
  }
  if (s === 353) {
    focus = point(20, 27);
    group(20, 27);
  }
  if (s === 370) {
    focus = point(17, 22);
    group(17, 22);
    place("goat", 14, 18, 2, false, 2);
  }
  if (s === 379 || s === 444) {
    let x = s === 444 ? 5 : cue >= 423 ? 24 : 14.5,
      y = s === 444 ? 17 : cue >= 388 ? 6 : 19;
    focus = point(x, y);
    place("dylan", x, y, 3);
    place("mary", x + 1.4, y + 0.7, 1);
    place("gianni", x - 1.5, y + 0.5, 2);
    if (cue < 388) place("missy", x + 2.5, y, 1);
  }
  if (s === 463) {
    spr("objects_fx", "tv_screen_" + (Math.floor(now / 8) % 6), 368, 68);
    const turn = cue >= 496;
    focus = point(12, 8);
    place("frisket", 12, 5.6, cue < 464 ? 3 : 0);
    place(
      "dylan",
      10.25 + (cue === 466 ? 1.4 * (1 - t) : cue === 545 ? 1.5 * (1 - t) : 0),
      6.6,
      cue >= 554 ? 2 : turn ? 0 : 2,
    );
    place("gianni", 9.2 + (cue === 512 ? 2.9 : 0), 8.5, 2);
    place(
      "mary",
      cue >= 554 ? 13.4 : 14.8,
      cue >= 554 ? 6.2 : 8,
      cue >= 569 ? 0 : cue >= 554 ? 3 : 1,
    );
    if (turn)
      place(
        "missy",
        cue === 509 ? 14 : 12.5,
        cue === 564
          ? 6.2
          : cue === 545
            ? 7.4 + 2 * t
            : cue === 496
              ? 12.8 - 3.4 * t
              : 9.4,
        3,
        cue === 496 && t < 1,
      );
    if ([509, 512, 564, 545, 466].includes(cue) && t < 1) {
      const [x, y] = {
        509: [459, 260],
        512: [409, 262],
        564: [405, 182],
        545: [370, 223],
        466: [387, 174],
      }[cue];
      for (let i = 0; i < 8; i++)
        star(
          x + Math.cos(i * 0.79) * t * 47,
          y + Math.sin(i * 0.79) * t * 47,
          i % 2 ? pink : gold,
          6 - 4 * t,
        );
    }
  }
  if (s === 578) {
    focus = point(9.5, 9);
    place("gianni", 7.6, 9, 2);
    place("mary", 11.5, 9, 1);
    place("missy", 9.5, 7.9, 0);
    place("dylan", 9.5, 10.4, 3);
  }
  return { people, focus };
}
// Keep the original faces, hands and clothing. The seated frame bends
// at the hip, with the near knee and shoe drawn from objects_fx.png.
function seated(a, live) {
  const x = round(a.x),
    y = round(a.y),
    img = art[a.n],
    meta = data.actors?.[a.n];
  g.save();
  g.translate(x, y);
  if (a.d === 1) g.scale(-1, 1);
  if (live) sprC("objects_fx", shadowByActor[a.n], 0, 14, 42, 12);
  if (meta) {
    const fw = meta.frame_w,
      fh = meta.frame_h,
      sc = meta.scale || 2,
      row = a.d ? 2 : 0,
      torso = round(fh * 0.72);
    if (a.d) {
      sprC("objects_fx", "shadow_actor", 7, 15, 28, 8);
      spr("objects_fx", "seated_legs_side", -12, -12);
      g.drawImage(img, 0, row * fh, fw, torso, round((-fw * sc) / 2), round(-torso * sc + 8), fw * sc, torso * sc);
    } else {
      sprC("objects_fx", "shadow_actor", 0, 12, 32, 10);
      spr("objects_fx", "seated_legs_front", -16, -14);
      g.drawImage(img, 0, 0, fw, torso, round((-fw * sc) / 2), round(-torso * sc + 8), fw * sc, torso * sc);
    }
    g.restore();
    return;
  }
  if (a.d) {
    sprC("objects_fx", "shadow_actor", 7, 15, 28, 8);
    spr("objects_fx", "seated_legs_side", -12, -12);
    g.drawImage(img, 0, 128, 64, 47, -33, -48, 64, 47);
  } else {
    sprC("objects_fx", "shadow_actor", 0, 12, 32, 10);
    g.drawImage(img, 0, 47, 64, 17, -32, -1, 64, 15);
    spr("objects_fx", "seated_legs_front", -16, -14);
    g.drawImage(img, 0, 0, 64, 49, -32, -49, 64, 49);
  }
  g.restore();
}
function flightExterior() {
  g.drawImage(art.sky, -104, -38, 1024, 576);
  g.drawImage(art.jet, 122, 48, 576, 216);
}
function drawTalk() {
  let scene = sceneAt(cue);
  const foci = {
    16: cue >= 34 ? [7, 13] : [7, 6],
    77: [14, 7],
    129: cue < 149 ? [23, 11] : [39, 11],
    182: [13, cue < 189 ? 19 : 9],
    274: [49, cue <= 288 ? 52 : 11],
    320: [13, 5.25],
    330: [11, 10],
    353: [20, 27],
    370: [17, 22],
    379: cue >= 423 ? [24, 6] : [14, cue >= 388 ? 6 : 19],
    444: [5, 17],
    463: [12, 6.5],
    578: [10, 9],
  };
  let p = point(...foci[scene]);
  const [who, s, mood] = data.script[cue];
  const zoom = talkZoom();
  const speaker = zoom > 1.01 ? cast(true).people.find((a) => a.n === who) : null;
  const camTarget =
    zoom > 1.01 && speaker
      ? {
          x: p.x + (speaker.x - p.x) * clamp((zoom - 1) / 0.55, 0, 1),
          y: p.y + (speaker.y - 28 - p.y) * clamp((zoom - 1) / 0.55, 0, 1),
        }
      : p;
  g.save();
  // Low staging at the bottom of a map needs empty space beneath it for the text box.
  g.translate(400, 184);
  g.scale(zoom, zoom);
  g.translate(-400, -184);
  view(camTarget.x, camTarget.y + 56, true, zoom);
  const { people } = cast(false);
  for (let a of people.sort((a, b) => a.y - b.y)) {
    let live = a.n === who && !mood.startsWith("no") && !mood.includes("phone");
    // Cabin tiles already contain the seated poses. Keep the speaker marker live.
    if (scene === 320) {
      if (live) pin(a.x, a.y - 56, hues[who]);
      continue;
    }
    const sitting = scene === 16 && cue >= 34;
    if (sitting) seated(a, live);
    else {
      if (live) sprC("objects_fx", shadowByActor[who], a.x, a.y + 6, 46, 14);
      actor(
        a.n,
        a.x,
        a.y - (live && time < 12 ? Math.sin((time * Math.PI) / 12) * 6 : 0),
        a.d,
        a.walk,
        a.z,
      );
    }
    if (live) pin(a.x, a.y - (sitting ? 43 : 51), hues[who]);
    if (time < 40 && [83, 198, 489, 490, 496].includes(cue) && !live)
      sprC("ui_hud", "icon_excl_gold", a.x, a.y - 55, 26, 26);
  }
  finishView();
  g.restore();
  if (scene === 379 || scene === 444)
    dim(400 + (p.x - camera.x - 400) * zoom, 174, 294, 0.8);
  if (scene === 320 && cue >= 323)
    for (let i = 0; i < 5; i++)
      sprC("ui_hud", "icon_music_pink", 452 + 7 * i, 134 - ((now + i * 10) % 52), 14, 14);
  // Hold the still through Mary's K-pop line, then dissolve on Dylan's question.
  if (scene === 320 && (cue < 323 || (cue === 323 && time < 24))) {
    g.save();
    if (cue === 323) g.globalAlpha = 1 - time / 24;
    flightExterior();
    g.restore();
  }
  vignette();
  // Letterbox in screen space. The dialogue sits on the lower matte.
  const framing = cue === 237 ? clamp((55 - time) / 12, 0, 1)
    : clamp((zoom - 1) / 0.22, 0, 1);
  if (framing > 0) {
    rect(0, 0, W, 64 * framing, "#090815");
    const bottom = round(190 * framing);
    rect(0, H - bottom, W, bottom, "#090815");
  }
  const color = hues[who];
  box(42, 321, 716, 138, "#1d1b36", "#9486ba");
  box(56, 302, 142, 38, ink, color);
  mid(cap(who), 127, 321, color, 19);
  let lines = [""],
    index = 0;
  for (const word of s.split(" ")) {
    let a = lines.at(-1);
    if (textWidth(a ? a + " " + word : word, 21) > 637) {
      lines.push(word);
    } else lines[lines.length - 1] = a ? a + " " + word : word;
  }
  for (let [i, l] of lines.entries()) {
    text(
      l.slice(0, Math.max(0, shown - index)),
      70,
      362 + i * 28,
      paper,
      21,
      "left",
      false,
    );
    index += l.length + 1;
  }
  if (shown >= s.length) pin(725, 439, color);
  sprC("ui_hud", "icon_pause", 774, 24, 24, 24);
}
function talkZoom() {
  const ease = (x) => 1 - Math.pow(1 - clamp(x, 0, 1), 3);
  if (cue === 101) return 1 + 0.22 * ease(time / 40);
  if (cue === 102) {
    const base = 1.22 + 0.28 * ease(time / 22);
    const punch = shown > 11 ? 0.36 * ease((shown - 11) / 10) : 0;
    return base + punch;
  }
  if (cue === 252) return 1 + 0.42 * ease(time / 26);
  if (cue === 268 || cue === 270) return 1 + 0.62 * ease(time / 16);
  return 1;
}
