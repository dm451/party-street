const keys = {},
  heldCodes = new Set(),
  touchKeys = {},
  pad = {},
  pressed = {},
  bindings = {
    ArrowLeft: "l",
    ArrowRight: "r",
    ArrowUp: "u",
    ArrowDown: "d",
    KeyW: "u",
    KeyA: "l",
    KeyS: "d",
    KeyD: "r",
    Enter: "a",
    Space: "a",
    KeyZ: "a",
    KeyX: "b",
    ShiftLeft: "b",
    ShiftRight: "b",
    Escape: "p",
    KeyC: "c",
    KeyM: "m",
    KeyF: "f",
  };
let padMode = false;
function controls(s) {
  if (!padMode) return s;
  return s.replace(/\b[ZXC]\b/g, key => ({ Z: "A", X: "B", C: "X" })[key]);
}
const credits = $("dialog");
$("pre").textContent =
  "Programming, direction, level design & cutscenes   •   Dylan M\nStory, dialogue & game art   •   Missy F\n\nHunny   /   Party Street\nOriginal synthesized score\nLPC art adapted for maps, animation and colour variants.\n\n" +
  data.credits;
function syncKey(k) {
  let on = !!touchKeys[k];
  if (!on) {
    for (const code of heldCodes) {
      if (bindings[code] === k) {
        on = true;
        break;
      }
    }
  }
  keys[k] = on;
}
function clearInputs() {
  heldCodes.clear();
  for (const k in pad) pad[k] = false;
  for (const button of document.querySelectorAll("[data-key].on")) button.classList.remove("on");
  for (let k in touchKeys) touchKeys[k] = false;
  for (let k in keys) keys[k] = false;
  for (let k in pressed) delete pressed[k];
}
function input(k, on, source = "touch") {
  if (!k) return;
  if (on) {
    unlock();
    if (!keys[k]) pressed[k] = true;
  }
  if (source === "touch") {
    touchKeys[k] = on;
    syncKey(k);
  } else {
    keys[k] = on;
  }
}
addEventListener("keydown", (e) => {
  if (credits.open) return;
  if (mode === "movie") filmHint = FILM_HINT;
  let k = bindings[e.code];
  if (!k) return;
  e.preventDefault();
  padMode = false;
  if (!heldCodes.has(e.code)) {
    heldCodes.add(e.code);
    unlock();
    if (!keys[k]) pressed[k] = true;
    syncKey(k);
  }
});
addEventListener("keyup", (e) => {
  let k = bindings[e.code];
  if (!k) return;
  heldCodes.delete(e.code);
  syncKey(k);
});
for (let button of document.querySelectorAll("[data-key]")) {
  button.onpointerdown = (e) => {
    e.preventDefault();
    padMode = false;
    button.setPointerCapture(e.pointerId);
    input(button.dataset.key, true);
    button.classList.add("on");
  };
  button.onlostpointercapture = () => {
    input(button.dataset.key, false);
    button.classList.remove("on");
  };
}
// Tapping anywhere on the film shows the button, which has to be held.
document.querySelector("main").addEventListener("pointerdown", () => {
  if (mode === "movie") filmHint = FILM_HINT;
});
const skipButton = $("#skip");
skipButton.onpointerdown = (e) => {
  e.preventDefault();
  padMode = false;
  skipButton.setPointerCapture(e.pointerId);
  input("a", true);
};
skipButton.onpointerup =
  skipButton.onpointercancel =
  skipButton.onlostpointercapture =
    () => input("a", false);
skipButton.oncontextmenu = (e) => e.preventDefault();
let hits = [];
canvas.onpointerdown = (e) => {
  padMode = false;
  unlock();
  let r = canvas.getBoundingClientRect(),
    x = ((e.clientX - r.left) * 800) / r.width,
    y = ((e.clientY - r.top) * 480) / r.height;
  for (let p of hits)
    if (x >= p.x && x <= p.x + p.w && y >= p.y && y <= p.y + p.h) {
      p.fn();
      return;
    }
  if (y < 55 && x > 741 && mode !== "title") pressed.p = true;
  else if (mode === "brief" && !paused) {
    canvas.setPointerCapture(e.pointerId);
    input("a", true);
    canvas.onlostpointercapture = () => input("a", false);
  } else if (mode === "talk" || mode === "end") pressed.a = true;
};
function poll() {
  let gp;
  try {
    gp = Array.from(navigator.getGamepads?.() || []).find(p => p && p.connected !== false);
  } catch {
    // Embedded players can disallow the Gamepad API.
  }
  if (!gp && padMode) {
    padMode = false;
    if (!paused && ["game", "talk", "movie", "brief"].includes(mode)) pause();
  }
  const b = (i) => gp?.buttons[i]?.pressed;
  // Release nearer the centre so stick noise cannot double-step menus.
  const axis = (i, sign, key) =>
    (gp?.axes[i] || 0) * sign > (pad[key] ? 0.28 : 0.48);
  const v = {
    u: b(12) || axis(1, -1, "u"),
    d: b(13) || axis(1, 1, "d"),
    l: b(14) || axis(0, -1, "l"),
    r: b(15) || axis(0, 1, "r"),
    a: b(0),
    b: b(1),
    c: b(2),
    p: b(9),
  };
  for (let a in v) {
    if (v[a] && !pad[a]) {
      if (!padMode || ac?.state === "suspended") unlock();
      padMode = true;
      pressed[a] = true;
    }
    pad[a] = v[a];
  }
}
function title() {
  stopIntroMusic();
  closeFilm();
  mode = "title";
  titleStart = now;
  paused = practice = false;
  menuKind = "";
  menuIndex = cue = fade = 0;
  score("title");
  loadMap("home");
}
function pause() {
  if (credits.open) return;
  if (mode === "movie") {
    if (paused) {
      paused = false;
      video.hidden = false;
      filmHint = 0;
      playFilm();
      return;
    }
    video.pause();
    video.hidden = $("#skip").hidden = true;
  }
  if (
    mode === "game" ||
    mode === "talk" ||
    mode === "movie" ||
    mode === "brief"
  ) {
    paused = !paused;
    menuKind = "";
    menuIndex = 0;
    if (paused && cue === 290 && !state.finished)
      saveAirportV2(state);
  }
}
addEventListener("blur", () => {
  clearInputs();
  if (!paused && ["game", "movie", "talk"].includes(mode)) pause();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) {
    clearInputs();
    if (!paused && ["game", "talk", "movie"].includes(mode)) pause();
  }
});
function toggleSound() {
  mute = !mute;
  save.mute = mute;
  video.muted = mute;
  if (master) master.gain.value = mute ? 0 : 0.85;
  persist();
}
function restart() {
  let p = practice ? {} : save.progress || {};
  if (state?.expired) p.left = state.returnMode ? sprintTime() : 8 * 3600;
  enter(cue, p);
}
// A setting that appears once the story has been finished.
function canSkip() {
  return !!(save.done && save.skip);
}
function skipSection() {
  if (mode === "movie") {
    finishFilm();
    return;
  }
  if (practice) {
    title();
    return;
  }
  if (mode === "game" || mode === "brief" || mode === "lost") {
    next();
    return;
  }
  let n = events.find(
    (n) =>
      n > cue &&
      (quests[n] || locations[n] || n === 149 || n === 64 || n === 596),
  );
  enter(n || 596);
}
function list(kind) {
  menuKind = kind;
  menuIndex = 0;
}
function options() {
  if (menuKind === "confirm")
    return [
      ["Keep save", () => list("")],
      ["Start over", () => startIntro()],
    ];
  if (menuKind === "arcade") {
    const available = Object.keys(quests)
      .map(Number)
      .filter((n) => n <= save.furthest);
    return [
      ...available.map((n) => [
        quests[n][1],
        () => {
          practice = true;
          enter(n);
        },
      ]),
      ["Back", () => list("")],
    ];
  }
  if (menuKind === "soundtrack") {
    const tracks = soundtrackList();
    return [
      ...tracks.map((t) => [
        (jukeboxSlot === t.slot && !bgm.paused ? "> " : "   ") +
          t.scene +
          " — " +
          t.title,
        () => jukeboxToggle(t.slot),
      ]),
      [
        "Back",
        () => {
          jukeboxStop();
          list("");
        },
      ],
    ];
  }
  if (menuKind === "settings")
    return [
      ["Sound   " + (mute ? "Off" : "On"), toggleSound],
      [
        "Assist   " + (assist ? "On" : "Off"),
        () => {
          assist = !assist;
          save.assist = assist;
          persist();
          if (
            state &&
            ["game", "brief"].includes(mode) &&
            state.max !== (assist ? 12 : 7)
          ) {
            state.max = assist ? 12 : 7;
            state.hp = clamp(state.hp + (assist ? 5 : -5), 1, state.max);
            if (assist) state.helped = true;
          }
        },
      ],
      ...(save.done
        ? [
            [
              "Skip sections   " + (save.skip ? "On" : "Off"),
              () => {
                save.skip = !save.skip;
                persist();
              },
            ],
          ]
        : []),
      ["Fullscreen", fullscreen],
      ["Back", () => list("")],
    ];
  if (mode === "lost")
    return [
      ["Try again", restart],
      [
        "Retry with assist",
        () => {
          save.assist = assist = true;
          persist();
          restart();
        },
      ],
      ...(canSkip() ? [["Skip section", skipSection]] : []),
      ["Main menu", title],
    ];
  if (paused)
    return [
      ["Resume", pause],
      ...(mode === "game" ? [["Retry", restart]] : []),
      ...(canSkip() ? [["Skip section", skipSection]] : []),
      ["Settings", () => list("settings")],
      ["Main menu", title],
    ];
  return [
    ...(save.cue ? [["Continue", () => enter(save.cue, save.progress)]] : []),
    ["New game", () => (save.cue ? list("confirm") : startIntro())],
    ...(save.done ? [["Arcade", () => list("arcade")]] : []),
    ...(save.done ? [["Soundtrack", () => list("soundtrack")]] : []),
    ["Settings", () => list("settings")],
  ];
}
function fullscreen() {
  if (document.fullscreenElement) document.exitFullscreen();
  else document.documentElement.requestFullscreen?.().catch(() => {});
}
function select(i) {
  sound("tick");
  options()[i]?.[1]();
}
function menuInput(tap) {
  let a = options();
  if (tap.u || tap.d) {
    menuIndex = (menuIndex + (tap.d ? 1 : -1) + a.length) % a.length;
    sound("tick");
  }
  if (tap.a) select(menuIndex);
  else if (tap.b || tap.p) {
    if (menuKind === "soundtrack") {
      jukeboxStop();
      list("");
    } else if (menuKind) list("");
    else if (paused) pause();
  }
}
function menu() {
  hits = [];
  let a = options(),
    jukebox = menuKind === "soundtrack",
    large = menuKind === "arcade" || jukebox,
    front = mode === "title" && !large;
  let title =
    {
      settings: "Settings",
      arcade: "Arcade   /   Practice",
      soundtrack: "Soundtrack   /   Jukebox",
      confirm: "Replace checkpoint?",
    }[menuKind] ||
    (mode === "lost"
      ? state.expired
        ? "Flight missed"
        : state.missed
          ? "Bus missed"
          : "Try again?"
      : "Paused");
  const h = jukebox ? 22 : large ? 28 : front ? 32 : 43,
    x = jukebox ? 120 : front ? 50 : 248,
    y = front
      ? 204 + (menuKind ? 44 : 10)
      : round(251 - (a.length * h) / 2),
    w = jukebox ? 560 : front ? 255 : 304;
  if (!front) {
    rect(0, 0, 800, 480, "#0c0923bc");
    box(x - 24, y - 54, w + 48, h * a.length + 74);
    mid(title, 400, y - 25, gold, 21);
  } else {
    const header = menuKind ? 44 : 10;
    box(
      x - 14,
      y - header,
      w + 28,
      a.length * h + header + 8,
      "#211c3e",
      "#9d8ec5",
    );
    if (menuKind) mid(title, x + w / 2, y - 20, gold, 17);
  }
  for (let i = 0; i < a.length; i++) {
    let active = menuIndex === i,
      b = y + i * h;
    if (active) {
      nineSlice("panel_menu_hi", x, b - 2, w, h + 1);
      sprC("ui_hud", "menu_cursor", x + 18 + Math.sin(now * 0.12) * 2, b + h / 2 - 2, 22, 22);
    }
    if (jukebox && i < a.length - 1) {
      text(a[i][0], x + 33, b + h / 2 - 2, active ? ink : paper, 14);
    } else if (large && i < a.length - 1) {
      let record = save.records?.[Object.keys(quests)[i]];
      text(a[i][0], x + 33, b + h / 2 - 2, active ? ink : paper, 15);
      text(
        record
          ? "★".repeat(record.stars) + "  " + clockText(record.seconds * 60)
          : "—",
        x + w - 9,
        b + h / 2 - 2,
        active ? ink : gold,
        14,
        "right",
      );
    } else
      mid(
        a[i][0],
        x + w / 2,
        b + h / 2 - 2,
        active ? ink : paper,
        large ? 15 : 19,
      );
    hits.push({ x, y: b, w, h, fn: () => select(i) });
  }
  if (front) {
    mid(
      padMode ? "D-pad   Choose      A   Select      B   Back" : "↑ ↓   Choose      Z / Enter   Select      X   Back",
      400,
      437,
      paper,
      16,
    );
    mid(
      padMode && !mute && (audioBlocked || ac?.state === "suspended")
        ? "Click or press a key to enable browser audio"
        : !canSave
          ? "Storage unavailable   •   This run will not be saved"
          : menuKind === "settings"
            ? "Assist adds health and longer protection"
            : padMode
              ? "Left stick   Move      Menu   Pause      X   Map"
              : "WASD / Arrows   Move      Esc   Pause      M   Audio      F   Fullscreen",
      400,
      462,
      blue,
      13,
    );
  }
}
// The left panel is a live, paused view of this exact starting position.
const lessons = {
  24: [
    "Hold to search sparkles",
    "Dash between rooms",
    "Tap Z in the gold zone for each toss.",
  ],
  146: [
    "Hold to chain punches",
    "Dodge lunging dogs",
    "Clear each block and follow GO! → to the bus stop.",
  ],
  186: [
    "Activate the next pad",
    "Dash past blades",
    "Snowflakes freeze traps. Lit pads are safe.",
  ],
  290: [
    "Clear waves, then ask clerks",
    "Dash past belts & crowds",
    "Hold C for the map. Sprint back on the belts!",
  ],
  349: [
    "Hold for turbo",
    "Brake into tight gaps",
    "Cross three green gates for a turbo shield.",
  ],
  366: [
    "Strike or reflect thorns",
    "Dash across red trails",
    "Stand on both flags until they turn green.",
  ],
  375: [
    "Strike a dazed goat",
    "Dodge a charge",
    "Bait goats into the fence for double damage.",
  ],
  385: [
    "Light a lamp or attack",
    "Dash past spiders",
    "Explore the passages. Return to the north gate.",
  ],
  420: [
    "Cut webs or attack",
    "Dash through webs",
    "Walk over keys. Hold C for explored paths.",
  ],
  458: [
    "Hold to fight spiders",
    "Dash out of danger",
    "Walk over torches to stun nearby spiders.",
  ],
  522: [
    "Hold to build a combo",
    "Dash through rings",
    "Chain five hits. Stay on green during volleys.",
  ],
  552: [
    "Strike or reflect shots",
    "Dash through rings",
    "Watch for lane changes. Green tiles are safe.",
  ],
};
function brief() {
  const q = state,
    [, name, task] = quests[cue],
    [action, dodge, hint] = lessons[cue];
  const preview = (q.preview ||= document.createElement("canvas"));
  if (preview.width !== 320) {
    preview.width = 320;
    preview.height = 184;
  }
  const ctx = preview.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(canvas, 0, 0, W, H, 0, 0, 320, 184);
  rect(0, 0, W, H, "#110e28e8");
  mid(name, 400, 41, gold, 31);
  mid(task, 400, 82, paper, 21);
  box(32, 112, 332, 196, ink, blue);
  g.drawImage(preview, 38, 118);
  const buttons = padMode ? ["Stick", "A", "B"] : ["← →", "Z", "X"];
  if (!padMode && cue !== 349) buttons[0] = "WASD";
  [
    cue === 349 ? "Steer left or right" : "Move in any direction",
    action,
    dodge,
  ].forEach((line, i) => {
    const y = 144 + 54 * i;
    box(386, y - 20, 78, 40, ink, blue);
    mid(buttons[i], 425, y, blue, 16);
    text(line, 479, y, paper, 18);
  });
  mid(
    controls(hint),
    400,
    332,
    mint,
    18,
  );
  hits.push(
    { x: 32, y: 360, w: 170, h: 94, fn: () => (pressed.l = true) },
    { x: 202, y: 360, w: 172, h: 94, fn: () => (pressed.r = true) },
  );
  const x = 203;
  box(32, 360, 342, 94);
  mid(cue === 349 ? "CHOOSE DRIVER" : "CHOOSE LEADER", x, 381, blue, 14);
  actor(q.lead, 125, 443, 0, true);
  sprC("ui_hud", "chevron_left", 69, 420);
  mid(cap(q.lead), 220, 420, paper, 22);
  sprC("ui_hud", "chevron_right", 338, 420);
  mid("Hold " + buttons[1] + " to start", 582, 390, gold, 22);
  barSlice("bar_track_dark", 433, 409, 298, 12);
  barSlice("bar_fill_mint", 433, 409, (298 * (q.ready || 0)) / 38, 12);
  mid(
    assist
      ? "Assist enabled"
      : "★  Par " + clockText(par[cue] * 60) + "    ★  2 hits or fewer",
    582,
    440,
    blue,
    15,
  );
}
function update() {
  now++;
  if (shake > 0) shake--;
  if (fade > 0) fade--;
  let tap = { ...pressed },
    k = {};
  for (let a in pressed) delete pressed[a];
  for (let a of "udlrabcp") k[a] = keys[a] || pad[a] || tap[a];
  if (credits.open) return;
  if (tap.m) toggleSound();
  if (tap.f) fullscreen();
  if (paused || mode === "title" || mode === "lost") {
    menuInput(tap);
    return;
  }
  if (tap.p) {
    pause();
    return;
  }
  time++;
  if (mode === "intro") {
    introTime++;
    // Cannot be skipped; finishes right as Island in The Sun (Intro) hands off to (Main)!
    if (introTime >= INTRO_TOTAL_FRAMES) enter(16);
    return;
  }
  if (mode === "movie") {
    // Only allow holding Z (action 'a') to skip; arm once released so the tap that entered cue 64 doesn't skip.
    if (!k.a) filmArmed = true;
    filmSkip = filmArmed && k.a ? filmSkip + 1 : 0;
    // The hint stays away until a button is pressed, then fades out again.
    if (filmSkip || Object.keys(tap).length) filmHint = FILM_HINT;
    else if (filmHint) filmHint--;
    const btn = $("#skip");
    btn.hidden = !filmHint;
    if (filmSkip > 0) {
      const filled = Math.min(5, Math.ceil((filmSkip / FILM_HOLD) * 5));
      btn.textContent = "Skipping  " + "■".repeat(filled) + "□".repeat(5 - filled);
    } else {
      btn.textContent = skipHint();
    }
    if (filmSkip >= FILM_HOLD) finishFilm();
    return;
  }
  if (mode === "talk") {
    if (knockBeat) {
      if (cue === 399 && [24, 38, 52].includes(knockBeat)) {
        sound("knock");
        shake = 2;
      }
      if (++knockBeat >= (cue === 398 ? 34 : 103)) next();
      return;
    }
    const [n, s] = data.script[cue];
    if (shown < s.length) {
      shown += k.b ? 2.4 : 0.68;
      if (
        time % 5 === 0 &&
        !k.b &&
        /[a-z0-9]/i.test(s[Math.floor(shown)] || "")
      )
        tone(
          64 + Object.keys(hues).indexOf(n) * 3,
          0.045,
          "sine",
          0.11,
          0,
          59,
        );
    }
    if (tap.a) advanceTalk();
  } else if (mode === "brief") {
    if (tap.l || tap.r) {
      const choices = state.roster;
      chooseLead(
        state,
        choices[
          (choices.indexOf(state.lead) + (tap.r ? 1 : -1) + choices.length) %
            choices.length
        ],
      );
      state.ready = 0;
      tone(76);
    }
    if (!k.a) state.armed = true;
    state.ready = state.armed && k.a && time > 22 ? state.ready + 1 : 0;
    if (state.ready >= 38) {
      mode = "game";
      time = 0;
      sound("bell");
    }
  } else if (mode === "game") {
    state.chart = state.total && k.c && !state.finished;
    if (!state.chart && !(cue === 290 && (k.c || state.showMap)))
      tickGame(state, k, tap);
  } else if (mode === "end" && time > 26 && tap.a) {
    if (endStep < 2) {
      endStep++;
      time = 0;
      sound("bell");
    } else title();
  }
}
function result(q) {
  box(210, 143, 380, 183, "#211d3e", gold);
  mid(q.best ? "NEW RECORD" : "CHALLENGE CLEAR", 400, 175, mint, 19);
  for (let i = 0; i < 3; i++) {
    const lit = i < q.stars && 145 - q.finished > 10 + i * 10;
    sprC("ui_hud", lit ? "star_full" : "star_empty", 345 + 55 * i, 220, 42, 42);
  }
  mid(
    clockText(q.seconds * 60) + "     /     " + q.damage + " hits",
    400,
    266,
    paper,
    19,
  );
  mid(
    q.helped ? "Assist" : "Par   " + clockText(par[cue] * 60),
    400,
    296,
    blue,
    14,
  );
}
function draw() {
  hits = [];
  rect(0, 0, W, H, ink);
  if (mode === "title") {
    titleScene();
    menu();
    return;
  }
  if (mode === "intro") {
    drawIntro();
    return;
  }
  if (mode === "end") {
    skyline();
    if (endStep < 2) {
      rect(0, 0, W, H, "#0e0b22aa");
      box(140, 152, 520, 176, ink, gold);
      if (endStep === 0) {
        mid("Thanks for playing Party Street!", 400, 224, paper, 23);
      } else {
        mid("Merry Christmas, Gianni.", 400, 224, gold, 27);
        for (let i = 0; i < 6; i++) {
          let a = now / 36 + i * 1.05;
          star(400 + Math.cos(a) * 215, 224 + Math.sin(a) * 58, i % 2 ? mint : gold, 3.5);
        }
      }
      if (time > 26) mid(controls("Z   Continue"), 400, 290, blue, 15);
      return;
    }
    box(442, 99, 336, 218);
    logo(228, 44);
    mid("THE END", 610, 150, gold, 34);
    mid("A game by Dylan & Missy", 610, 200, paper, 19);
    mid("★  Arcade & Jukebox unlocked  ★", 610, 234, mint, 14);
    mid("Skip sections: now in Settings", 610, 254, mint, 14);
    mid(controls("Z   Main menu"), 610, 285, paper, 16);
    return;
  }
  if (mode === "talk") drawTalk();
  if (["game", "lost", "brief"].includes(mode)) {
    drawGame(state);
    if (state.finished) result(state);
    if (mode === "brief") brief();
  }
  if (fade) rect(0, 0, 800, 480, "rgba(12,9,31," + fade / 18 + ")");
  if (paused || mode === "lost") {
    hits = [];
    menu();
  }
}
async function boot() {
  g.imageSmoothingEnabled = false;
  await document.fonts?.ready?.catch(() => {});
  mid("PARTY STREET", 400, 225, gold, 28);
  mid("Loading…", 400, 267);
  await Promise.all(
    Object.entries(data.pics).map(async ([id, b]) => {
      let pic = new Image();
      pic.src = "data:image/png;base64," + b;
      await pic.decode();
      art[id] = pic;
    }),
  );
  try {
    const raw = atob(data.film),
      bytes = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
    video.src = URL.createObjectURL(new Blob([bytes], { type: "video/webm" }));
  } catch {
    video.src = "data:video/webm;base64," + data.film;
  }
  video.preload = "auto";
  video.playsInline = true;
  video.onerror = () => {
    $("#skip").textContent = skipHint();
  };
  title();
  let last = performance.now(),
    dt = 0;
  function frame(t) {
    dt += Math.min(100, t - last);
    last = t;
    if (dt >= 1000 / 60) {
      poll();
      while (dt >= 1000 / 60) {
        update();
        dt -= 1000 / 60;
      }
      draw();
    }
    requestAnimationFrame(frame);
  }
  if (location.hash === "#test")
    window.test = {
      get cue() {
        return cue;
      },
    };
  else requestAnimationFrame(frame);
}
boot().catch((err) => {
  mid(err.message, 400, 310, pink);
  console.error(err);
});
