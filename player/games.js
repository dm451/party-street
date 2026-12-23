// Par times in seconds. Checkpoint splits keep a resumed run comparable.
const par = {
  24: 40,
  146: 75,
  186: 95,
  290: 240,
  349: 115,
  366: 115,
  375: 60,
  385: 90,
  420: 100,
  458: 130,
  522: 55,
  552: 110,
};
const spawns = {
  24: [8, 6],
  146: [4, 11],
  186: [13, 49],
  290: [49, 52],
  349: [0, 0],
  366: [20, 29],
  375: [17, 20],
  385: [14, 20],
  420: [14, 5],
  458: [4, 17],
  522: [12, 15],
  552: [12, 15],
};
function startGame(id, p) {
  const max = assist ? 12 : 7;
  let q = {
    elapsed: p.elapsed || 0,
    damage: p.damage || 0,
    helped: assist || p.helped,
    hero: { ...point(...spawns[id]), dir: 3 },
    hp: max,
    max,
    inv: 0,
    dash: 0,
    cool: 0,
    hit: 0,
    swing: 0,
    combo: 0,
    foes: [],
    shots: [],
    items: [],
    fx: [],
    party: [],
    trail: [],
    msg: "",
    toast: 0,
    stage: p.stage || 0,
    phase: 0,
    score: 0,
    clock: 0,
    chain: 0,
    streak: 0,
  };
  if (id === 24) {
    q.items = [
      [3, 5, T.cheese],
      [20, 8, T.pesto],
      [3, 14, T.basil],
      [19, 14, T.secret_ingredient],
      [9, 4, 0],
      [17, 9, 0],
      [11, 12, 0],
      [7, 8, 0],
    ].map(([x, y, t]) => ({ ...point(x, y), t }));
    q.party = ["gianni"];
    q.bag = [];
  }
  if (id === 146) {
    // Leave the curb clear for the parked cars and market tables.
    loadMap("bus", true, new Set([1471, 1491, 910, 911, 912]));
    cuencaStreet(q);
  }
  if (id === 186) {
    loadMap("garden", true);
    garden(q);
  }
  if (id === 290) {
    // Saves from the retired Classic terminal start the search afresh.
    terminalV2(q, p.first != null ? { lead: p.lead } : p);
    q.elapsed = p.elapsed || 0;
  }
  if (id === 349) initRoad(q);
  if (id === 366) {
    q.party = ["missy", "gianni", "mary"];
    q.items = [point(9, 15), point(34, 17)];
    q.flags = [
      [
        [13, 21],
        [26, 9],
      ],
      [
        [29, 21],
        [9, 9],
      ],
      [
        [7, 19],
        [34, 8],
      ],
      [
        [32, 19],
        [5, 9],
      ],
    ][q.stage].map(([x, y]) => ({ ...point(x, y), charge: 0 }));
    q.hazardTime = 0;
  }
  if (id === 375) {
    for (let x of [10, 14, 20, 24]) spawn(q, "goat", x, 14 + (x % 3), 8);
  }
  if (id === 385 || id === 420 || id === 458) {
    q.party = id === 385 ? ["gianni", "mary", "missy"] : ["gianni", "mary"];
    maze(q, id);
  }
  if (id >= 522) {
    q.party = id === 522 ? ["gianni", "mary"] : ["gianni"];
    spawn(q, "missy", 10, 9, id === 522 ? 164 : 260);
    if (id === 552) spawn(q, "frisket", 16, 9, 240);
  }
  // In order of preference: the first one here leads by default.
  q.roster = [146, 186, 420, 458, 522].includes(id)
    ? ["gianni", "dylan", "mary"]
    : id === 290
      ? ["dylan", "missy"]
      : [24, 552].includes(id)
        ? ["gianni", "dylan"]
        : ["gianni", "dylan", "mary", "missy"];
  q.companions = [...q.party];
  chooseLead(q, q.roster.includes(p.lead) ? p.lead : q.roster[0]);
  return q;
}
function chooseLead(q, name) {
  q.lead = name;
  q.party = q.companions.map((n) => (n === name ? "dylan" : n));
}
// Keep the landmarks and pavement of Party Street. The centre eight rows are
// the playable lane, so parked cars and railings stay outside it.
// Each block has an opening group and reinforcements, decoded in cuencaWave.
const streetBlocks = [
  ["Fountain Square", "ddL", "LdV"],
  ["The crossing", "LVd", "ddLL"],
  ["Market stalls", "VdLV", "LLdV"],
  ["Arcade", "ddVd", "VLLd"],
  ["Last stop", "VdVL", "ddLLV"],
  ["Bus depot", "dVLd", "AVd"],
];
function cuencaStreet(q) {
  const bus = [ground, canopy];
  loadMap("street", true);
  const street = [ground, canopy];
  const w = streetBlocks.length * 25,
    h = 20;
  ground = document.createElement("canvas");
  ground.width = w * 32;
  ground.height = h * 32;
  canopy = ground.cloneNode();
  const ctx = ground.getContext("2d");
  function strip(src, sx, sy, dx, dy, width, height) {
    [ground, canopy].forEach((canvas, i) =>
      canvas
        .getContext("2d")
        .drawImage(
          src[i],
          sx * 32,
          sy * 32,
          width * 32,
          height * 32,
          dx * 32,
          dy * 32,
          width * 32,
          height * 32,
        ),
    );
  }
  for (let x = 0; x < w; x++) {
    for (let y = 8; y < 16; y++) {
      const crosswalk = [23, 62, 92, 119].some((c) => Math.abs(c - x) <= 1);
      tile(y < 10 ? 309 : x < 72 ? 749 + (x % 2) : 428, x * 32, y * 32, ctx);
      if (y >= 10 && crosswalk) tile(434, x * 32, y * 32, ctx);
      if (y === 13 && x >= 72 && !crosswalk) tile(432, x * 32, y * 32, ctx);
    }
  }
  strip(street, 0, 5, 0, 0, 48, 8);
  strip(bus, 18, 0, 48, 0, 12, 8);
  strip(street, 31, 5, 60, 0, 17, 8);
  strip(street, 0, 5, 77, 0, 31, 8);
  strip(bus, 18, 0, 108, 0, 12, 8);
  strip(bus, 0, 0, 120, 0, 30, 8);
  for (let x = 0; x < w; x += 24) strip(street, x % 48, 21, x, 16, 24, 4);
  // Finish whatever a join cut through: end the fences on a post, trim the
  // flower boxes to fit, and complete or clear the tree roots.
  strip(street, 30, 5, 59, 0, 1, 1);
  const lawn = [[350, 351, 352], [192, 193, 212], [213, 306, 349]];
  for (const [x, y, piece] of [
    [48, 5, 454], [60, 4, 452], [60, 5, 0], [77, 5, 454],
    [107, 0, 0], [107, 4, 454], [107, 5, 912],
  ]) {
    tile(lawn[y % 3][x % 3], x * 32, y * 32, ctx);
    if (piece) tile(piece, x * 32, y * 32, ctx);
  }
  // Parked cars and the market's produce tables stay behind the curb.
  for (const x of [51, 111])
    for (let i = 0; i < 3; i++) {
      tile(1621 + i, (x + i) * 32, 6 * 32, ctx);
      tile(1641 + i, (x + i) * 32, 7 * 32, ctx);
    }
  for (const x of [56, 65, 70]) {
    for (let i = 0; i < 3; i++) {
      tile(1341 + i, (x + i) * 32, 6 * 32, ctx);
      tile(1361 + i, (x + i) * 32, 7 * 32, ctx);
    }
    tile(T.pizza, (x + 1) * 32, 6 * 32, ctx);
  }
  // The cropped storefronts stop one row above the streetlamp feet.
  for (const x of [2, 12, 30, 34, 44, 63, 73, 79, 89, 107])
    tile(1303, x * 32, 8 * 32, ctx);
  // Only the bus itself, without the road markings it is parked on.
  const depot = data.maps.bus;
  for (const { name, tiles } of depot.layers)
    if (!/^(ground|inlay|shadow)/.test(name))
      for (let y = 0; y < 3; y++)
        for (let x = 0; x < 6; x++) {
          const t = tiles[(y + 10) * depot.w + x + 9];
          if (t) tile(t, (x + 129) * 32, (y + 8) * 32, ctx);
        }
  const block = new Uint8Array(w * h);
  for (let y = 8; y <= 10; y++) block.fill(1, y * w + 129, y * w + 135);
  map = { w, h, block, water: [], lights: [] };
  current = "bus_long";
  q.party = ["mary", "gianni"];
  q.items = [26, 51, 76, 101, 126].map((x) => point(x, 11));
  Object.assign(q.hero, point(q.stage * 25 + 4, 11));
  cuencaWave(q, q.stage);
}
function cuencaWave(q, idx, second = false) {
  q.round = idx;
  q.second = second;
  q.zoneLock = (idx + 1) * 25;
  const [title, first, reinforcements] = streetBlocks[idx];
  const specs = {
    d: ["stray_dog", 6],
    V: ["cuenca_vendor", 7],
    L: ["cuenca_local", 8],
    A: ["stray_dog", 34],
  };
  const base = idx * 25;
  const fromLeft = second && q.hero.x > (base + 12) * 32;
  [...(second ? reinforcements : first)].forEach((code, i) => {
    const [n, hp] = specs[code];
    const x = base + (fromLeft ? 4 + i * 2 : 21 - i * 2);
    const e = spawn(q, n, x, [12, 14, 11, 15, 13][i], hp);
    e.ranged = code === "V";
    e.alphaDog = code === "A";
  });
  sound(idx === 5 && second ? "phase" : "bark");
  notice(
    q,
    title +
      (second ? (fromLeft ? " • Behind you!" : " • Incoming!") : " • Round 1"),
    95,
  );
}
function spawn(q, n, x, y, hp) {
  const e = {
    ...point(x, y),
    n,
    hp,
    max: hp,
    boss: hp > 10,
    dir: 0,
    wait: 45 + q.foes.length * 21,
    phase: q.foes.length * 13,
    flash: 0,
    charge: 0,
    tell: 0,
    rest: 0,
  };
  // Later waves can arrive next to props. Spawn on the nearest free tile.
  if (n !== "bag" && map.block[y * map.w + x]) {
    const floor = nearbyFloor(x, y);
    if (floor) Object.assign(e, floor);
  }
  q.foes.push(e);
  return e;
}
function garden(q) {
  // garden.json is Missy's yard stretched to 28x52, without its hedges and
  // traps. Flowers along the lawns are only decoration, so keep the yard open.
  const w = map.w;
  for (let y = 9; y <= 48; y++) map.block.fill(0, y * w + 3, y * w + 25);

  // 8 numbered pads climbing south -> north to Missy's back door.
  q.items = [
    [6, 46],
    [21, 40],
    [7, 37],
    [21, 31],
    [6, 29],
    [21, 23],
    [6, 16],
    [21, 15],
  ].map((p) => point(...p));

  q.blades = [45, 38, 30, 22, 16].map((y, i) => ({ y, i }));
  q.lasers = [
    { x: 448, y0: 640, y1: 832 },
    { x: 448, y0: 448, y1: 576 },
  ];

  // 5 horizontal hedge dividers with alternating gaps + interior slalom hedges.
  q.hedges = [];
  q.dividerRows = [43, 35, 27, 19, 13];
  const dividerGaps = [22, 5, 22, 5, 13];
  q.dividerRows.forEach((y, j) => {
    for (let x = 3; x <= 24; x++) {
      const hedge = Math.abs(x - dividerGaps[j]) > 1;
      map.block[y * w + x] = +hedge;
      if (hedge) q.hedges.push([x, y]);
    }
  });
  for (const [x, y] of [
    [11, 39], [11, 40], [17, 37], [17, 38],
    [10, 31], [10, 32], [17, 29], [17, 30],
    [9, 23], [9, 24], [18, 21], [18, 22],
    [10, 15], [10, 16], [17, 15], [17, 16],
  ]) {
    map.block[y * w + x] = 1;
    q.hedges.push([x, y]);
  }

  q.bonuses = [
    [14, 41],
    [13, 32],
    [14, 21],
  ].map((p) => point(...p));

  q.traps = [];
  let rand = rng(186);
  for (const y of [47, 41, 37, 33, 29, 25, 21, 17, 11])
    for (let x = 5; x <= 22; x += 2)
      if (rand() < 0.42)
        q.traps.push({ ...point(x, y), delay: Math.floor(rand() * 145) });

  q.traps = q.traps.filter(
    (t) =>
      !map.block[(t.y >> 5) * w + (t.x >> 5)] &&
      !q.items.some((p) => dist(t, p) < 36) &&
      !q.bonuses.some((p) => dist(t, p) < 36),
  );
  q.hazardTime = 0;
  q.freeze = 0;
}
function notice(q, msg, t = 100) {
  q.msg = msg;
  q.toast = t;
}
function sparks(q, p, c = gold, count = 9) {
  for (let i = 0; i < count; i++)
    q.fx.push({
      x: p.x,
      y: p.y - 16,
      dx: Math.random() * 6 - 3,
      dy: Math.random() * -4,
      c,
      life: 15 + Math.random() * 12,
    });
}
function hurt(q) {
  if (q.inv || q.dash || q.finished || mode !== "game") return;
  q.hp--;
  q.damage++;
  q.inv = assist ? 115 : 71;
  q.chain = 0;
  shake = 7;
  sound("hit");
  sparks(q, q.hero, pink);
  if (!q.hp) {
    mode = "lost";
    menuIndex = 0;
    score("");
  }
}
function win(q) {
  if (q.finished || mode !== "game") return;
  q.finished = 145;
  q.seconds = Math.ceil((q.elapsed + q.clock) / 60);
  q.stars = 1 + Number(q.damage <= 2) + Number(q.seconds <= par[cue]);
  let records = (save.records ??= {});
  const best = records[cue];
  if (
    !q.helped &&
    (!best ||
      best.stars < q.stars ||
      (best.stars === q.stars && best.seconds > q.seconds))
  ) {
    records[cue] = { stars: q.stars, seconds: q.seconds };
    q.best = true;
    persist();
  }
  sound("win");
  sparks(q, q.hero, mint, 32);
  score("");
}
function move(o, dx, dy) {
  let [x0, y0, x1, y1] = {
    146: [state?.foes?.length ? Math.max(2,state.round*25) : 2, 8, state?.foes?.length ? state.zoneLock : map.w, 16],
    186: [3, 7, 25, 50],
    375: [8, 10, 26, 21],
    522: [5, 8, 21, 17],
    552: [5, 8, 21, 17],
    290: [2, 4, V2_W - 1, 41],
    24: [2, 4, 22, 16],
  }[cue] || [0, 0, map.w, map.h];
  const half = o.n === "giant_goat" ? 40 : o.n === "goat" ? 20 : 8;
  const probes = half > 8 ? [-half, -half / 2, 0, half / 2, half] : [-8, 8];
  const can = (x, y) =>
    x >= x0 * 32 + half &&
    x < x1 * 32 - half &&
    y >= y0 * 32 + 6 &&
    y < y1 * 32 - 6 &&
    probes.every((i) =>
      [-5, 5].every((j) => !map.block[((y + j) >> 5) * map.w + ((x + i) >> 5)]),
    );
  let x = o.x,
    y = o.y;
  if (can(x + dx, y)) o.x += dx;
  if (can(o.x, y + dy)) o.y += dy;
  o.walk = o.x !== x || o.y !== y;
  if (dx || dy)
    o.dir = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 2 : 1) : dy > 0 ? 0 : 3;
}
function nearbyFloor(x, y) {
  for (let radius = 1; radius <= 8; radius++)
    for (let j = -radius; j <= radius; j++)
      for (let i = -radius; i <= radius; i++) {
        let col = x + i,
          row = y + j;
        if (
          col >= 0 &&
          col < map.w &&
          row >= 0 &&
          row < map.h &&
          Math.abs(i) + Math.abs(j) === radius &&
          !map.block[row * map.w + col]
        )
          return point(col, row);
      }
}
// Route around furniture instead of skipping a solid tile when a chase stalls.
function detour(e, h) {
  const index = (p) => (p.y >> 5) * map.w + (p.x >> 5);
  const dest = index(h),
    src = index(e),
    prev = new Map([[src, -1]]),
    queue = [src];
  for (let i = 0; i < queue.length && i < 550; i++) {
    const j = queue[i];
    if (j === dest) {
      const path = [];
      for (let at = j; at !== src; at = prev.get(at))
        path.push(point(at % map.w, Math.floor(at / map.w)));
      return path.reverse().slice(0, 4);
    }
    for (let k of [j - 1, j + 1, j - map.w, j + map.w])
      if (
        !prev.has(k) &&
        map.block[k] === 0 &&
        Math.abs((j % map.w) - (k % map.w)) <= 1
      ) {
        prev.set(k, j);
        queue.push(k);
      }
  }
  return [];
}
function punch(q, e, n) {
  if (e.hp <= 0 || q.volley) return;
  if (e.n === "attendant" && !e.open && n !== 4) {
    tone(51, 0.2, "sine");
    return;
  }
  if (e.n === "attendant" && n === 4) {
    e.open = 135;
    notice(q, "Shield down!", 60);
  }
  if (e.boss && e.n !== "attendant" && e.charge) return;
  if (e.boss && e.tell && n !== 4) n = 1;
  if (e.n === "giant_goat" && e.rest > 42) n *= 2;
  if ((cue === 290 || cue === 146) && e.rest && (e.n === "bag" || e.n === "stray_dog")) {
    n += 2;
    sparks(q, e, mint, 5);
  }
  e.hp -= n;
  e.flash = 8;
  shake = 3;
  q.chain++;
  q.streak = 90;
  sound("strike");
  sparks(q, e, e.boss ? pink : gold);
  if (!e.boss) {
    const r = Math.max(1, dist(e, q.hero));
    move(e, ((e.x - q.hero.x) * 15) / r, ((e.y - q.hero.y) * 15) / r);
  }
  if (e.hp <= 0) {
    q.score++;
    tone(74, 0.26, "triangle", 0.11, 0, 93);
  }
}
function shoot(q, e, a, v, kind = "bolt") {
  q.shots.push({
    x: e.x,
    y: e.y,
    dx: v * Math.cos(a),
    dy: v * Math.sin(a),
    life: 205,
    kind,
    owner: e,
  });
}
// The last two fights alternate a brawl with a rhythm of telegraphed
// sweeps. The safe lane changes on the downbeat. A dash also clears a hit.
function finale(q) {
  const h = q.hero;
  if (!q.volley) {
    const sum = q.foes.reduce((n, e) => n + Math.max(0, e.hp), 0);
    if (
      !sum ||
      q.phase >= (cue === 552 ? 4 : 2) ||
      sum >
        (cue === 522
          ? 164 * (q.phase ? 0.32 : 0.7)
          : 500 * (0.8 - q.phase * 0.2))
    )
      return false;
    q.phase++;
    q.volley = 1;
    q.shots = [];
    q.chain = 0;
    for (const [i, e] of q.foes.entries()) {
      e.tell = e.charge = e.flash = 0;
      e.wait = 24;
      e.rest = 0;
      e.dir = 0;
      e.walk = false;
      Object.assign(e, point(q.foes.length === 1 ? 12 : i ? 16 : 9, 9));
    }
    notice(q, "Move to green   •   X to dodge", 86);
    sound("phase");
  }
  for (const e of q.foes) if (e.flash) e.flash--;
  const beats = cue === 552 ? 9 : 5,
    period = assist ? 104 : 80;
  const step = Math.floor(q.volley / period),
    tick = q.volley % period;
  if (step === beats) {
    q.volley = 0;
    q.stripe = null;
    q.inv = 45;
    q.hp = Math.min(q.max, q.hp + 2);
    for (let e of q.foes) e.rest = 90;
    notice(q, "Opening!   •   +2 ♥", 65);
    sound("bell");
    return false;
  }
  const vertical = cue === 552 ? (step + q.phase) % 2 === 0 : q.phase === 2;
  const band =
    cue === 552
      ? [
          [1, 2, 1, 0, 1, 2, 1, 1, 0],
          [2, 0, 1, 1, 0, 2, 1, 1, 2],
          [0, 2, 1, 1, 2, 0, 1, 1, 0],
          [1, 1, 2, 2, 1, 1, 0, 0, 1],
        ][q.phase - 1][step]
      : [1, 2, 1, 0, 1][step];
  q.stripe = { vertical, band, tick, period };
  if (tick === period - 30) sound("volley_warn");
  if (tick === period - 13) {
    sound("volley_slam");
    const lane = Math.floor(
      ((vertical ? h.x : h.y) - (vertical ? 160 : 256)) /
        (vertical ? 512 / 3 : 96),
    );
    if (lane !== band) hurt(q);
    else {
      tone(83);
      sparks(q, h, mint, 5);
    }
    shake = 4;
  }
  q.volley++;
  return true;
}
function floorPattern(q) {
  let { vertical, band, tick, period } = q.stripe;
  for (let j = 0; j < 3; j++) {
    const x = 160 + (vertical ? (j * 512) / 3 : 0),
      y = 256 + (vertical ? 0 : j * 96),
      w = vertical ? 512 / 3 : 512,
      h = vertical ? 288 : 96;
    const safe = band === j,
      c = safe ? mint : pink;
    rect(
      x + 2,
      y + 2,
      w - 4,
      h - 4,
      c + (safe ? "57" : tick >= period - 13 ? "dc" : "40"),
    );
    const f = clamp(tick / (period - 13), 0, 1);
    rect(x + 2, y + 2, (w - 4) * (safe ? 1 : f), 5, c);
    rect(x + 2, y + h - 7, (w - 4) * (safe ? 1 : f), 5, c);
    for (let i = 0; i < 3; i++) {
      let u = x + (vertical ? w / 2 : 85 + i * 171),
        v = y + (vertical ? 48 + i * 96 : h / 2);
      sprC("objects_fx", safe ? "floor_badge_safe" : "floor_badge_danger", u, v);
    }
  }
}
function battle(q) {
  if (cue >= 522 && finale(q)) return;
  const h = q.hero;
  for (const e of q.foes) {
    if (e.hp <= 0) continue;
    const r = dist(e, h),
      a = Math.atan2(h.y - e.y, h.x - e.x);
    if (e.flash) e.flash--;
    if (e.open) e.open--;
    if (e.boss && e.n !== "attendant" && e.hp < e.max * 0.55 && !e.enraged) {
      e.enraged = true;
      sound("phase");
      if (e.n === "giant_goat") sound("goat_bleat");
      sparks(q, e, pink, 28);
      notice(
        q,
        "Phase 2   •   " + (e.n === "giant_goat" ? "Giant goat" : e.alphaDog ? "Alpha stray" : e.n==="bag"?"Oversize luggage":cap(e.n)),
      );
      e.wait = 0;
      e.rest = 0;
      for (let j = 0; j < 10; j++) shoot(q, e, (j * Math.PI) / 5, 2.85);
    }
    if (e.boss && e.enraged && q.clock % 230 === 0)
      for (let j = 0; j < 8; j++) shoot(q, e, (j * Math.PI) / 4 + q.clock, 2.7);

    if (e.rest) {
      e.rest--;
      e.walk = false;
    } else if (e.charge) {
      e.charge--;
      move(e, e.dx, e.dy);
      if (!e.walk) {
        e.charge = 0;
        if (e.n === "goat" || e.n === "giant_goat") {
          e.rest = 95;
          e.wait = 40;
          shake = 5;
          sparks(q, e, gold);
          sound("goat_crash");
          if (e.boss) notice(q, "Stunned!   Double damage", 64);
        }
      }
      if (!e.charge && !e.rest) e.rest = e.boss ? 42 : 28;
    } else if (e.tell) {
      e.tell--;
      if (!e.tell) {
        if (e.move === "dash") {
          e.charge = e.boss ? 24 : 14;
          e.dx = Math.cos(e.angle) * 8;
          e.dy = Math.sin(e.angle) * 8;
          if (e.n === "goat" || e.n === "giant_goat") sound("goat_bleat");
        }
        if (e.move === "wave") {
          q.shots.push({
            x: e.x,
            y: e.y,
            r: 3,
            life: 106,
            kind: "wave",
            owner: e,
          });
          e.rest = 46;
        }
        if (e.move === "fan") {
          const count = e.n === "attendant" ? 5 : e.n === "frisket" ? 7 : 3;
          for (let j = 0; j < count; j++)
            shoot(
              q,
              e,
              a + (j - (count - 1) / 2) * 0.27,
              3.15,
              e.n === "attendant" ? "case" : "bolt",
            );
          e.rest = 29;
        }
        if (e.move === "swing" && r < 56 && !e.flash) hurt(q);
        e.wait = e.enraged ? 18 : e.boss ? 40 : (cue === 290 || cue === 146) ? 45 : 64;
      }
    } else if (r < (e.n === "spider" && cue !== 366 ? 210 : 700)) {
      e.wait--;
      if (
        e.wait <= 0 &&
        (r < 42 ||
          e.boss ||
          e.ranged ||
          ["goat", "kangaroo", "bag", "stray_dog"].includes(e.n))
      ) {
        e.step = (e.step || 0) + 1;
        e.move =
          e.ranged || e.n === "attendant" || e.n === "frisket"
            ? "fan"
            : e.alphaDog
              ? "dash"
              : e.boss
                ? ["wave", "dash", e.n === "missy" ? "fan" : "dash"][e.step % 3]
                : ["goat", "kangaroo", "bag", "stray_dog"].includes(e.n)
                  ? "dash"
                  : "swing";
        e.angle = a;
        if (e.n === "goat" || e.n === "giant_goat") {
          e.dir = h.x < e.x ? 1 : 2;
          sound("goat_charge");
        } else if (e.n === "stray_dog") {
          e.dir = h.x < e.x ? 1 : 2;
          sound("bark");
        } else if (e.n === "missy" || e.n === "frisket") {
          sound("missy_warn");
        }
        e.tell = e.boss ? 37 : 24;
        e.walk = false;
      } else {
        let speed =
          (cue === 290 || cue === 146) ? (e.ranged ? 1.22 : 1.68) : e.n === "goat" || e.n === "spider" ? 1.42 : e.boss ? 1.55 : 1.15;
        let angle =
          a +
          (e.ranged || e.n === "frisket" || e.n === "attendant"
            ? r < 135
              ? 2.1
              : 1.1
            : 0);
        const goat = e.n === "goat";
        const approach = e.n === "giant_goat" ? 56 : goat ? 38 : e.boss ? -1 : 25;
        if (r > approach) {
          if (e.path?.length) {
            const waypoint = e.path[0];
            angle = Math.atan2(waypoint.y - e.y, waypoint.x - e.x);
            if (dist(waypoint, e) < 3) e.path.shift();
          }
          move(e, Math.cos(angle) * speed, Math.sin(angle) * speed);
          e.stuck = e.walk ? 0 : (e.stuck || 0) + 1;
          if (e.stuck > 18) {
            e.stuck = 0;
            e.path = detour(e, h);
          }
        }
      }
    }
    if ((e.n === "goat" || cue === 146 || cue === 290) && !e.charge && !e.tell && !e.rest) {
      // Spread the herd along the ground without interrupting a charge.
      for (const other of q.foes) {
        if (other === e || other.hp <= 0) continue;
        const dx = e.x - other.x, dy = (e.y - other.y) * 1.5;
        const gap = Math.hypot(dx, dy);
        if (gap > 0 && gap < 54) {
          const push = Math.min(1.5, (54 - gap) / 4) / gap;
          const dir = e.dir;
          move(e, dx * push, dy * push);
          e.dir = dir;
        }
      }
    }
    if(e.n==="stray_dog" && !e.charge) e.dir = h.x<e.x ? 1 : 2;
    if (e.charge && r < (e.boss ? 39 : 29)) hurt(q);
  }
  for (let b of q.shots) {
    b.life--;
    if (b.kind === "wave") {
      b.r += 2.85;
      if (Math.abs(dist(h, b) - b.r) < 9) hurt(q);
      continue;
    }
    b.x += b.dx;
    b.y += b.dy;
    if (b.reflected) {
      const angle = Math.atan2(b.owner.y - b.y, b.owner.x - b.x);
      b.dx = Math.cos(angle) * 7;
      b.dy = Math.sin(angle) * 7;
      if (dist(b, b.owner) < 26) {
        punch(q, b.owner, 4);
        b.life = 0;
      }
    } else if (q.swing > 2 && dist(b, h) < 70) {
      const a = Math.atan2(b.owner.y - b.y, b.owner.x - b.x);
      b.dx = Math.cos(a) * 7;
      b.dy = Math.sin(a) * 7;
      b.reflected = true;
      sound("reflect");
    } else if (dist(h, b) < 19) {
      hurt(q);
      b.life = 0;
    }
  }
  q.shots = q.shots.filter((b) => b.life > 0);
  q.foes = q.foes.filter((e) => e.hp > 0);
  if (q.streak > 0) q.streak--;
  else q.chain = 0;
  if (cue >= 522 && q.chain >= 5 && q.foes.length) {
    q.team = 25;
    q.chain = 0;
    sound("combo");
    notice(q, q.party.map(cap).join(" + ") + "   •   Team strike!", 53);
    for (let e of q.foes) {
      punch(q, e, cue === 522 ? 5 : 3);
      q.fx.push({
        x: e.x,
        y: e.y - 18,
        dx: 0,
        dy: -2,
        c: mint,
        life: 26,
        team: true,
      });
    }
  }
}
function tickGame(q, k, tap) {
  // Reading time should not cost a par star or advance hazard patterns.
  if (cue === 290 && q.dialog) {
    searchAirportV2(q, tap);
    return;
  }
  q.clock++;
  if (q.flare) q.flare--;
  if (q.team) q.team--;
  if (q.toast) q.toast--;
  if (q.finished) {
    if (tap.a && q.finished < 100) q.finished = 1;
    if (!--q.finished) {
      if (practice) title();
      else next();
    }
    return;
  }
  if (cue === 349) {
    drive(q, k);
    return;
  }
  const h = q.hero;
  if (cue === 24 && q.phase) {
    const target = [0.62, 0.28, 0.76, 0.45][q.phase - 1];
    q.cursor = 0.5 + 0.49 * Math.sin(q.clock * (0.038 + q.phase * 0.008));
    if (tap.a) {
      if (Math.abs(q.cursor - target) < (assist ? 0.2 : 0.125)) {
        let perfect = Math.abs(q.cursor - target) < 0.046;
        q.perfect = (q.perfect || 0) + Number(perfect);
        notice(q, perfect ? "Perfect!" : "Nice!", 25);
        tone(perfect ? 86 : 78);
        sound("bell");
        sparks(q, h);
        if (++q.phase === 5) win(q);
      } else {
        notice(q, "Try again", 35);
        tone(36);
      }
    }
    return;
  }
  for (let a of ["inv", "cool", "hit", "swing"]) if (q[a]) q[a]--;
  let dx = +!!k.r - !!k.l,
    dy = +!!k.d - !!k.u,
    mag = Math.hypot(dx, dy) || 1;
  dx /= mag;
  dy /= mag;
  if (tap.b && !q.cool) {
    q.dash = 11;
    q.cool = 40;
    // A last-moment dodge through a telegraphed close attack lets
    // the player turn and punish it without waiting for a full cooldown.
    if ((cue===146 || cue === 290) && q.foes.some(e =>
      e.tell>0 && e.tell<=6 && dist(e,h)<76 && (e.move==="dash" || e.move==="swing"))) {
      q.cool=18;
      q.inv=Math.max(q.inv,18);
      q.hit=0;
      sparks(q,h,gold,9);
      notice(q,"Perfect dodge!  •  Quick recharge",48);
    }
    q.vx = dx || dy ? dx : [0, -1, 1, 0][h.dir];
    q.vy = dx || dy ? dy : [1, 0, 0, -1][h.dir];
    sound("dash");
  }
  if (q.dash) {
    q.dash--;
    move(h, q.vx * 7, q.vy * 7);
    sparks(q, h, mint, 1);
  } else {
    const tangled = q.webs?.some((w) => !w.cut && dist(h, w) < 36);
    let v = tangled ? 1.06 : k.b ? 3.35 : 2.38;
    move(h, dx * v, dy * v);
    if (h.walk && q.clock % (k.b ? 12 : 16) === 0) sound("step");
  }
  if (h.walk || !q.trail.length) {
    q.trail.unshift({ ...h });
    q.trail.length = Math.min(110, q.trail.length);
  }
  if (
    cue !== 24 &&
    cue !== 186 &&
    !(cue === 290 && nearAirportV2Talk(q)) &&
    k.a &&
    !q.hit &&
    !q.volley
  ) {
    q.hit = 24;
    q.swing = 13;
    q.combo = (q.combo + 1) % 3;
    sound("slash");
    for (let e of q.foes)
      if (dist(e, h) < (q.combo ? 58 : 75)) punch(q, e, q.combo ? 2 : 3);
  }
  if (q.webs && (q.dash || q.swing)) {
    for (const web of q.webs)
      if (!web.cut && dist(h, web) < (q.dash ? 34 : 60)) {
        web.cut = true;
        q.cool = 0;
        sparks(q, web, blue);
        tone(80);
      }
  }
  battle(q);
  if (mode !== "game") return;
  const near = (x, y, d = 49) => dist(h, point(x, y)) < d;
  if (cue === 24) {
    let item = q.items.find((i) => dist(i, h) < 51);
    q.search = item && k.a ? (q.search || 0) + 1 : 0;
    if (q.search >= 32) {
      q.items.splice(q.items.indexOf(item), 1);
      q.search = 0;
      if (item.t) {
        q.bag.push(item.t);
        sound("bell");
        sparks(q, item);
        notice(
          q,
          ["Cheese", "Pesto", "Basil", "Secret ingredient"][
            [T.cheese, T.pesto, T.basil, T.secret_ingredient].indexOf(item.t)
          ],
        );
      } else {
        tone(45);
        notice(q, "Empty", 52);
      }
      if (q.bag.length === 4) {
        q.phase = 1;
        q.toast = 0;
        Object.assign(h, point(6, 6));
      }
    }
  }
  if (cue === 146) {
    for (const p of q.items) {
      if (!p.taken && q.hp < q.max && dist(h, p) < 30) {
        p.taken = true;
        const gain = Math.min(2, q.max - q.hp);
        q.hp += gain;
        sound("bell");
        sparks(q, p, mint, 12);
        notice(q, "Street pizza!   +" + gain + " ♥", 60);
      }
    }
    if (!q.foes.length) {
      if (!q.second) cuencaWave(q,q.round,true);
      else if (q.round === streetBlocks.length-1) {
        if (near(134,11,52) && tap.a) win(q);
      } else if (h.x >= q.zoneLock*32+8) {
        q.stage = q.round+1;
        checkpoint({ stage:q.stage, lead:q.lead, elapsed:q.elapsed+q.clock,
          damage:q.damage, helped:q.helped });
        cuencaWave(q,q.stage);
      }
    }
  }
  if (cue === 186) {
    for (let b of q.bonuses)
      if (!b.taken && dist(h, b) < 27) {
        b.taken = true;
        q.freeze = 216;
        q.cool = 0;
        sparks(q, b, blue, 18);
        sound("bell");
        notice(q, "Frost   •   Traps off", 80);
      }
    // A lit pad is a safe place to read the next trap cycle.
    if (q.items.some((p, i) => i < q.phase && dist(h, p) < 23))
      q.inv = Math.max(q.inv, 2);
    if (q.freeze > 0) q.freeze--;
    else q.hazardTime++;
    for (let b of q.blades) {
      b.x =
        440 +
        291 * Math.sin(q.hazardTime * (0.018 + 0.0015 * b.i) + b.i * 2.1);
      if (!q.freeze && dist(h, { x: b.x, y: b.y * 32 + 16 }) < 22) hurt(q);
    }
    for (let t of q.traps)
      if (!q.freeze && (q.hazardTime + t.delay) % 145 > 102 && dist(t, h) < 22)
        hurt(q);
    const gate = q.freeze ? 0 : q.hazardTime % 240;
    for (let l of q.lasers || []) {
      if (gate > 155 && Math.abs(h.x - l.x) < 10 && h.y > l.y0 && h.y < l.y1)
        hurt(q);
    }
    if (tap.a && q.items[q.phase] && dist(h, q.items[q.phase]) < 44) {
      sparks(q, q.items[q.phase]);
      sound("bell");
      q.phase++;
      q.inv = Math.max(q.inv, 42);
      if (q.phase % 2 === 0) q.hp = Math.min(q.max, q.hp + 1);
    }
    if (mode === "game" && q.phase === q.items.length && near(13, 7)) win(q);
  }
  if (cue === 290) searchAirportV2(q, tap);
  if (cue === 366) {
    q.hazardTime = (q.clock + 60) % (190 - 12 * q.stage);
    if (q.hazardTime === 112) tone(65, 0.12, "sine", 0.09);
    if (q.hazardTime >= 134 && q.hazardTime < 142 && Math.abs(h.y - 496) < 19)
      hurt(q);
    for (const f of q.flags) {
      if (f.charge < 50 && dist(h, f) < 40 && ++f.charge === 50) {
        sparks(q, f, mint, 20);
        sound("bell");
        q.cool = 0;
        q.hp = Math.min(q.max, q.hp + 1);
        notice(q, "Trail marked   •   +1 ♥", 55);
      }
    }
    for (let i of q.items)
      if (!i.taken && dist(h, i) < 29) {
        i.taken = true;
        q.hp = Math.min(q.max, q.hp + 2);
        sound("bell");
      }
    if (
      (!q.phase && h.y < 23 * 32) ||
      (q.phase === 1 && !q.foes.length && h.y < 12 * 32)
    ) {
      let y = q.phase ? 7 : 18;
      q.phase++;
      notice(q, "Ambush   •   " + q.phase + " / 2");
      for (let i = 0; i < 3 + q.stage; i++) {
        const enemy = spawn(
          q,
          (i + q.stage) % 2 ? "kangaroo" : "spider",
          15 + i * 2,
          y + (i % 2),
          4 + q.stage,
        );
        if (i === 0 || (q.stage >= 2 && i === 2)) enemy.ranged = true;
      }
    }
    if (!q.foes.length && q.phase === 2 && near(20, 1, 79)) {
      if (q.flags.some((f) => f.charge < 50)) return;
      if (q.stage === 3) win(q);
      else nextStage(q);
    }
  }
  if (cue === 375 && !q.foes.length && q.phase < 2) {
    q.phase++;
    q.hp = q.max;
    if (q.phase === 1) {
      for (let i = 0; i < 6; i++)
        spawn(q, "goat", 10 + i * 2, 12 + (i % 2) * 6, 8);
      notice(q, "Herd   •   2 / 2");
    } else {
      spawn(q, "giant_goat", 16, 12, 114);
      notice(q, "Giant goat");
      sound("goat_bleat");
      sound("phase");
    }
  }
  if ([375, 522, 552].includes(cue) && !q.foes.length) win(q);
  if (q.total) {
    for (let p of q.items) {
      if (!p.taken && dist(h, p) < 40 && (cue !== 385 || k.a)) {
        p.taken = true;
        q.phase++;
        sparks(q, p);
        sound("bell");
        q.hp = Math.min(q.max, q.hp + 1);
        if (cue === 458) {
          q.flare = 37;
          q.cool = 0;
          for (let e of q.foes)
            if (dist(e, p) < 186) {
              e.tell = e.charge = 0;
              e.rest = 155;
              punch(q, e, 3);
            }
        }
        if (q.phase === q.total) notice(q, "Gate open   •   Head for the exit");
      }
    }
    explore(q);
    if (q.phase === q.total && dist(h, q.exit) < 38) win(q);
  }
  for (let p of q.fx) {
    p.x += p.dx;
    p.y += p.dy;
    p.dy += 0.16;
    p.life--;
  }
  q.fx = q.fx.filter((p) => p.life > 0);
}
function nextStage(q) {
  let p = {
    lead: q.lead,
    stage: q.stage + 1,
    elapsed: q.elapsed + q.clock,
    damage: q.damage,
    helped: q.helped,
  };
  checkpoint(p);
  state = startGame(cue, p);
  fade = 15;
  sound("win");
  notice(
    state,
    (cue === 186 ? "Garden " : "Bush ") +
      (p.stage + 1) +
      " / " +
      (cue === 186 ? 5 : 4),
  );
}
// Source centers and radii follow the lit edge of each PixelLab frame.
const waveFrames = [
  ["shock_start", 32, 32, 26],
  ["shock_burst", 123, 122, 91],
  ["shock_crest", 124, 122, 84],
  ["shock_fade", 94, 92, 60],
];
function shockwave(b) {
  const stage = b.r < 43 ? 0 : b.r < 96 ? 1 : b.r < 190 ? 2 : 3;
  const blend = clamp(([43, 96, 190, Infinity][stage] - b.r) / 18, 0, 1);
  function drawFrame([key, cx, cy, radius], alpha) {
    const img = art[key], scale = b.r / radius;
    g.globalAlpha = alpha * Math.min(1, b.life / 8);
    g.drawImage(img, round(b.x - cx * scale), round(b.y - cy * scale),
      round(img.width * scale), round(img.height * scale));
  }
  g.save();
  drawFrame(waveFrames[stage], blend);
  if (blend < 1) drawFrame(waveFrames[stage + 1], 1 - blend);
  g.restore();
}
function renderFoe(e) {
  const { x, y, n } = e;
  if (e.n === "attendant" && !e.open) {
    sprC("objects_fx", "shield_blue", x, y - 20, 92, 92, now / 14);
  }
  const giant = n === "giant_goat", goat = n === "goat";
  const head = y - (n==="bag" && e.boss ? 72 : giant ? 120 : goat ? 54 : n==="stray_dog" && !e.boss ? 26 : 43);
  if ((goat || giant) && e.rest > 42)
    for (let i = 0; i < 3; i++)
      star(
        x + Math.sin(now / 8 + i * 2.1) * 20,
        head - 10 + Math.cos(now / 8 + i * 2.1) * 5,
        gold,
        3,
      );
  if (e.tell) {
    if (e.move === "dash") {
      const len = e.boss ? 200 : 115;
      g.save();
      g.translate(x, y);
      g.rotate(e.angle);
      spr("objects_fx", "tell_dash_lane", 0, -16, len, 32);
      g.restore();
    } else {
      const dia = e.move === "swing" ? 104 : 68;
      sprC("objects_fx", "tell_ring_pink", x, y, dia, dia);
    }
    // Leave room for the herd's health bars and avoid the corner HUD.
    const warningY = head - (goat ? 26 : 14);
    const beside = (giant || goat) && warningY < camera.y + 78;
    sprC("ui_hud", "icon_excl_pink",
      beside ? x + (x < 544 ? 1 : -1) * (giant ? 74 : 44) : x,
      beside ? head + 36 : warningY, 28, 28);
  }
  if (e.flash && now % 4 < 2) g.globalAlpha = 0.48;
  if (n === "bag") {
    sprC("objects_fx", "shadow_actor", x, y + 4, 36, 12);
    const z=e.boss?2:1;
    tile(e.boss?T.suitcase2:T.suitcase1, x - 16*z, y + 5 - 32*z, g,z);
    sprC("objects_fx", "bag_marker_pink", x, y - (e.boss?70:43));
  } else actor(n, x, y, e.dir, e.walk, goat || giant ? 2 : e.alphaDog ? 2 : e.boss ? 1.25 : 1, e.phase || 0);
  g.globalAlpha = 1;
  if (!e.boss) {
    let dy = goat ? head - 9 : y - (n === "spider" || n === "stray_dog" ? 35 : 55);
    barSlice("bar_track_dark", x - 15, dy, 30, 7);
    barSlice("bar_fill_pink", x - 14, dy + 1, 28 * Math.max(0, e.hp / e.max), 5);
  }
}
function arrowTo(p, color = gold) {
  if (!p) return;
  let x = p.x - camera.x,
    y = p.y - camera.y;
  if (x > 30 && x < 770 && y > 90 && y < 440) return;
  let a = Math.atan2(y - 240, x - 400);
  sprC(
    "ui_hud",
    color === blue ? "arrow_blue" : "arrow_gold",
    clamp(x, 30, 770),
    clamp(y, 91, 428),
    32,
    32,
    a,
  );
}
function goal(q) {
  if (q.stripe) return null;
  if (cue === 146 && !q.foes.length) {
    return q.round < streetBlocks.length-1 ? point(q.zoneLock+1,11) : point(134,11);
  }
  if (cue === 186) return q.items[q.phase] || point(13, 7);
  if (cue === 290) return airportV2Goal(q);
  if (cue === 366 && !q.foes.length)
    return q.flags.find((f) => f.charge < 50) || point(20, 1);
  if (q.total) return q.phase === q.total ? q.exit : null;
  return q.foes[0];
}
function task(q) {
  if (cue === 24)
    return q.phase
      ? "Time the toss   •   Z   " + Math.min(4, q.phase - 1) + "/4"
      : "Search   •   Hold Z     " + q.bag.length + "/4";
  if (cue === 146)
    return q.foes.length
      ? "Block " + (q.round + 1) + "/" + streetBlocks.length + " • " + (q.second ? "2/2" : "1/2") + " • " + q.foes.length + " left"
      : q.round < streetBlocks.length-1
        ? "GO! →   Head east"
        : "Z • Board at the door";
  if (cue === 186)
    return (
      "Yard   •   " +
      (q.phase === q.items.length
        ? "Back door ↑"
        : "Pad " + (q.phase + 1) + "/" + q.items.length + " Z")
    );
  if (cue === 290) {
    if (q.found.length === 2) return "RACE TO GATE 04! ←";
    if (q.foes.length) return "Rush " + (q.reinforced?2:1) + "/2 • " + q.foes.length + " left";
    const gate = nextGate(q);
    if (gate) return q.cleared.has(gate.id) ? "Ask • "+gate.shop.name : "East → "+gate.shop.name;
    return (
      "Find " +
      ["gianni", "mary"]
        .filter((n) => !q.found.includes(n))
        .map(cap)
        .join(" + ")
    );
  }
  if (cue === 366)
    return (
      "Bush " +
      (q.stage + 1) +
      "/4   •   " +
      (q.foes.length
        ? "Ambush!"
        : q.flags.some((f) => f.charge < 50)
          ? "Flags " + q.flags.filter((f) => f.charge === 50).length + "/2"
          : "Head north")
    );
  if (q.total && q.phase < q.total)
    return (
      { 385: "Light   •   Z", 420: "Keys", 458: "Torches" }[cue] +
      "     " +
      q.phase +
      " / " +
      q.total
    );
  if (q.stripe) return "Dodge   •   Stay on green";
  if (q.total) return cue === 385 ? "North gate open" : "East gate open";
  return quests[cue][1];
}
function drawGarden(q) {
  for (let b of q.blades)
    for (let rx = 148; rx < 730; rx += 32)
      spr("objects_fx", "blade_rail", rx, b.y * 32 + 8, Math.min(32, 730 - rx), 16);
  const dividers = new Set(q.dividerRows || []);
  for (const [x, y] of q.hedges) {
    const i = y * map.w + x;
    const row = dividers.has(y);
    const left = row && x > 3 && map.block[i - 1];
    const right = row && x < 24 && map.block[i + 1];
    const part = !left ? 0 : !right ? 3 : 1 + (x % 2);
    tile(left || right ? T.hedge_row[part] : T.hedge, x * 32, y * 32);
  }
  for (let b of q.bonuses)
    if (!b.taken) {
      const y = b.y + 3 * Math.sin(now / 12);
      glow(b.x, y, 29, "#6ee5ffbb");
      sprC("objects_fx", "frost_pickup", b.x, y);
    }
  for (let p of q.traps) {
    let t = q.freeze ? 0 : (q.hazardTime + p.delay) % 145;
    tile(t > 102 ? T.spikes_up : T.spikes_down, p.x - 16, p.y - 16);
    if (t > 36)
      sprC(
        "objects_fx",
        t > 102 ? "trap_ring_active" : "trap_ring_warn",
        p.x,
        p.y,
        40 + 8 * clamp((t - 36) / 66, 0, 1),
        40 + 8 * clamp((t - 36) / 66, 0, 1),
      );
  }
  const gate = q.freeze ? 0 : q.hazardTime % 240;
  for (let l of q.lasers || []) {
    for (let y of [l.y0 - 8, l.y1])
      sprC("objects_fx", gate > 155 ? "laser_emitter_on" : "laser_emitter_off", l.x, y + 5);
    if (gate > 94)
      spr("objects_fx", gate > 155 ? "laser_beam_on" : "laser_beam_warn", l.x - 8, l.y0, 16, l.y1 - l.y0);
  }
  for (let b of q.blades) {
    let x = b.x || 440,
      y = b.y * 32 + 16;
    sprC(
      "objects_fx",
      q.freeze ? "sawblade_frozen" : Math.floor(q.hazardTime / 4) % 2 ? "sawblade_1" : "sawblade_0",
      x,
      y,
      48,
      48,
      q.hazardTime / 7,
    );
  }
  q.items.forEach(({ x, y }, i) => {
    const sprite = i < q.phase ? "pad_done" : i === q.phase ? "pad_active" : "pad_idle";
    if (i < q.phase) glow(x, y, 33, "#4df2ced6");
    sprC("objects_fx", sprite, x, y);
    if (i < q.phase) sprC("ui_hud", "icon_check", x, y - 2, 22, 22);
    else mid(i + 1, x, y - 2, ink, 17);
  });
}
function drawGame(q) {
  if (cue === 349) {
    drawRoad(q);
    return;
  }
  let h = q.hero;
  if (cue >= 522) view(416, 390);
  else if (cue === 375) {
    // Keep both fences in view. Reserve space above the horns for the tell
    // and below the player's feet for the boss meter.
    const boss = q.foes.find(e => e.n === "giant_goat");
    const focus = boss ? clamp(476, boss.y - 178, boss.y + 52) : 476;
    view(544, clamp(focus, h.y - 156, h.y + 134));
  } else if(cue===146) view(h.x+64,clamp(h.y-70,300,348));
  else view(h.x, h.y, !!q.total);
  if (cue === 186) drawGarden(q);
  if (cue === 366 || cue === 186) {
    let skyTint =
      cue === 366
        ? ["#fff8d900", "#d775482f", "#35296345", "#37235065"]
        : ["#00000000", "#fdae3325", "#5c73ab28", "#b03c572e", "#573b873d"];
    rect(camera.x, camera.y, 800, 480, skyTint[q.stage]);
    if (q.stage > 0)
      for (let i = 0; i < 54; i++) {
        let x = (i * 233 + now * (1 + (i % 3))) % 800,
          y = (i * 127 + now * (cue === 366 ? 0.46 : 4)) % 480;
        sprC(
          "objects_fx",
          cue === 366 ? "bush_leaf" : "rain_drop",
          x + camera.x,
          y + camera.y,
        );
      }
  }
  if (cue === 290) drawTerminalV2(q);
  if (cue >= 522)
    spr("objects_fx", "tv_screen_" + (Math.floor(now / 8) % 6), 368, 68);
  if (cue === 146) {
    if (!q.foes.length && q.round === streetBlocks.length-1) label("Z • BOARD", 134 * 32 + 16, 8 * 32, mint);
    for (const p of q.items) if (!p.taken) tile(T.pizza, p.x - 16, p.y - 16);
  }
  if (cue === 24)
    for (let p of q.items) {
      const pulse = 28 + 6 * Math.sin(now / 9 + p.x);
      sprC("objects_fx", "spark_search", p.x, p.y - 10, pulse, pulse);
    }
  if (q.webs)
    for (const w of q.webs)
      if (!w.cut) {
        const near = dist(h, w) < 48;
        sprC("objects_fx", near ? "spiderweb_near" : "spiderweb", w.x, w.y);
        if (near) label("Z", w.x, w.y - 52);
      }
  if (q.total)
    for (let p of q.items) {
      if (
        (p.taken && cue === 420) ||
        (!p.taken && dist(p, h) > (assist ? 275 : 180))
      )
        continue;
      if (cue === 420) {
        sprC("objects_fx", "key_gold", p.x, p.y);
      } else {
        const tf = Math.floor((now + p.x) / 6) % 6;
        sprC("objects_fx", (p.taken ? "torch_lit_" : "torch_unlit_") + tf, p.x, p.y - 6);
      }
    }
  if (cue === 366) {
    const t = q.hazardTime;
    if (t >= 92 && t < 142) {
      for (let x = 0; x < 1280; x += 96) {
        spr("objects_fx", "hazard_stripe_warn", x, 476);
        sprC("ui_hud", "icon_excl_pink", x + 30, 496, 24, 24);
      }
      if (t >= 134) rect(0, 477, 1280, 38, pink + "bb");
    } else {
      rect(0, 477, 1280, 38, "#ffc45633");
    }
    for (const f of q.flags) {
      sprC("objects_fx", "flag_ring_base", f.x, f.y);
      if (f.charge > 0) {
        g.save();
        g.beginPath();
        g.moveTo(f.x, f.y);
        g.arc(f.x, f.y, 48, -Math.PI / 2, -Math.PI / 2 + (6.283 * f.charge) / 50);
        g.closePath();
        g.clip();
        sprC("objects_fx", f.charge === 50 ? "flag_ring_mint" : "flag_ring_gold", f.x, f.y);
        g.restore();
      }
    }
  }
  if (cue === 366)
    for (let p of q.items) if (!p.taken) tile(T.pizza, p.x - 16, p.y - 16);
  if (q.total) {
    const { x, y } = q.exit,
      color = q.phase === q.total ? mint : pink;
    sprC("objects_fx", q.phase === q.total ? "maze_gate_open" : "maze_gate_locked", x, y - 26);
    label(q.phase === q.total ? "OPEN" : "EXIT", x, y - 26, color);
  }
  let target = goal(q);
  if (target && cue !== 146 && cue !== 290 && !q.foes.includes(target)) {
    sprC("objects_fx", "goal_ring_gold", target.x, target.y);
    pin(target.x, target.y - 23);
  }
  if (cue===146) {
    for (const [x,n] of [[15,"girl"],[27,"guy2"],[40,"granny"],[57,"cuenca_vendor"],[66,"girl"],[71,"granny"],[91,"girl"],[105,"guy"],[139,"attendant"]]){
      if(Math.abs(x*32-h.x)>530) continue;
      const vendor=x>=57 && x<=72;
      actor(n,x*32+16,vendor?186:240,0,false,1,x);
    }
  }
  if (q.stripe) floorPattern(q);
  if (cue === 552) actor("mary", 432, 200, 0);
  for (const shot of q.shots) if (shot.kind === "wave") shockwave(shot);
  let models = q.foes.map((e) => [e.y, () => renderFoe(e)]);
  if (cue === 290) terminalPeopleV2(q, models);
  q.party.forEach((n, i) => {
    let p = q.trail[(i + 1) * 16] || q.trail.at(-1);
    if (!p || q.trail.length < (i + 1) * 16) {
      const a = q.total || cue === 290 || cue===146 ? h : point(...spawns[cue]);
      let side = i % 2 ? 1 : -1;
      p = { x: a.x + side * 35 * (1 + (i >> 1)), y: a.y + 10, dir: 3 };
    }
    if (dist(p, h) < 16) return;

    if (q.team > 0 && cue >= 522 && q.foes[0]) {
      const e = q.foes[0],
        jump = Math.sin((q.team / 25) * Math.PI);
      p = {
        ...p,
        x: p.x + (e.x + 38 * (i ? 1 : -1) - p.x) * jump,
        y: p.y + (e.y - 15 - p.y) * jump,
        dir: i ? 1 : 2,
      };
    }
    models.push([p.y, () => actor(n, p.x, p.y, p.dir, h.walk)]);
  });
  models.push([
    h.y,
    () => {
      if (q.inv > 2 && now % 8 < 4) g.globalAlpha = 0.52;
      const fx = [0, -1, 1, 0][h.dir],
        fy = [1, 0, 0, -1][h.dir];
      const sp = q.swing ? 1 - q.swing / 13 : 0;
      const lungeDist = q.swing ? Math.sin(sp * Math.PI) * 8 : 0;
      actor(
        q.lead,
        h.x + fx * lungeDist,
        h.y + fy * lungeDist,
        h.dir,
        h.walk,
        1,
        0,
        0,
        q.swing ? (q.combo === 2 ? -q.swing : q.swing) : 0,
      );
      g.globalAlpha = 1;
      if (q.swing) {
        const sf = clamp(Math.floor(sp * 6), 0, 5),
          sname = (q.combo ? "slash_white_" : "slash_gold_") + sf,
          r = S.objects_fx[sname],
          sz = q.combo ? 96 : 112,
          ang = [Math.PI / 2, Math.PI, 0, -Math.PI / 2][h.dir];
        g.save();
        g.translate(round(h.x + fx * 22), round(h.y - 16 + fy * 18));
        g.rotate(ang);
        if (q.combo === 2) g.scale(1, -1);
        g.drawImage(art.objects_fx, r.x, r.y, r.w, r.h, round(-sz / 2), round(-sz / 2), sz, sz);
        g.restore();
      }
    },
  ]);
  for (let [, draw] of models.sort((a, b) => a[0] - b[0])) draw();
  for (let b of q.shots) {
    if (b.kind === "wave") continue;
    if (b.kind === "case") tile(T.suitcase1, b.x - 16, b.y - 22);
    else sprC("objects_fx", b.reflected ? "bolt_mint" : "bolt_pink", b.x, b.y - 8, 32, 32, now / 6);
  }
  for (let p of q.fx)
    if (p.team) sprC("objects_fx", "team_burst", p.x, p.y, 108, 108);
    else star(p.x, p.y, p.c, 3);
  finishView();
  if (cue === 290) terminalSignsV2(q);
  if (cue === 366)
    for (const f of q.flags) {
      const x = f.x - camera.x,
        y = f.y - camera.y;
      spr("objects_fx", f.charge === 50 ? "flag_mint" : "flag_gold", x - 12, y - 60);
    }
  // Keep interaction prompts visible behind bookcases and tall plants.
  if (cue === 24)
    for (const p of q.items)
      if (dist(h, p) < 51) {
        const x = p.x - camera.x,
          y = p.y - camera.y;
        label("Z", x, y - 55);
        barSlice("bar_track_dark", x - 16, y - 36, 32, 7);
        barSlice("bar_fill_mint", x - 16, y - 36, q.search, 7);
      }
  if (q.total) {
    dim(
      h.x - camera.x,
      h.y - camera.y - 9,
      (assist ? 310 : 197) + q.phase * 20,
      cue === 458 ? 0.94 : 0.84,
    );
    for (let p of q.items)
      if (!p.taken && dist(p, h) < 155)
        star(
          p.x - camera.x,
          p.y - camera.y - 12,
          gold,
          5 + Math.sin(now / 7) * 2,
        );
    if (q.flare) {
      const x = h.x - camera.x,
        y = h.y - camera.y;
      glow(x, y, 230, "#ffba5c77");
      const dia = 372 * (1 - q.flare / 37);
      sprC("objects_fx", "goal_ring_gold", x, y, dia, dia);
    }
    if (cue !== 420)
      for (let p of q.items)
        if (p.taken) glow(p.x - camera.x, p.y - camera.y, 78, "#56efd434");
  } else vignette();
  arrowTo(target);
  const taskStr = controls(task(q)),
    taskW = Math.min(308, Math.max(281, Math.ceil(textWidth(taskStr, 17)) + 34));
  box(14, 12, taskW, 48);
  text(taskStr, 31, 36, gold, 17);
  if (cue !== 24) {
    box(586, 12, 200, 48);
    // Give both health limits equal margins and align with the cooldown bar.
    const gap = q.max > 8 ? 14 : 24;
    const hs = q.max > 8 ? 14 : 20;
    for (let j = 0; j < q.max; j++)
      sprC(
        "ui_hud",
        j < q.hp ? "heart_full" : "heart_empty",
        686 + (j - (q.max - 1) / 2) * gap,
        31,
        hs,
        hs,
      );
    barSlice("bar_track_dark", 602, 45, 168, 6);
    barSlice("bar_fill_mint", 602, 45, 168 * (1 - q.cool / 40), 6);
  } else if (q.phase && q.phase <= 4) {
    let z = q.bag[q.phase - 1];
    box(260, 105, 280, 226, ink, gold);
    for (let i = 0; i < 4; i++)
      sprC("ui_hud", i < (q.perfect || 0) ? "star_full" : "star_empty", 358 + i * 28, 127, 24, 24);
    sprC("objects_fx", "pizza_base", 400, 260);
    q.bag
      .slice(0, q.phase - 1)
      .forEach((t, j) => tile(t, 350 + j * 30, 236 + 8 * (j % 2)));
    const u = q.cursor || 0;
    tile(z, 291 + u * 172, 151 + 45 * (1 - Math.sin(u * Math.PI)), g, 1.5);
    let x = 200 + [0.62, 0.28, 0.76, 0.45][q.phase - 1] * 400,
      w = assist ? 80 : 50;
    box(174, 381, 452, 77);
    mid(controls("Z   •   Green scores, gold is perfect"), 400, 402, paper, 17);
    barSlice("bar_track_dark", 200, 424, 400, 14);
    barSlice("bar_fill_mint", x - w, 424, w * 2, 14);
    barSlice("bar_fill_gold", x - 18, 424, 36, 14);
    sprC("ui_hud", "bar_cursor", 200 + 400 * q.cursor, 431);
  } else q.bag.forEach((id, i) => tile(id, 316 + i * 36, 20));
  if (cue === 290) airportHUDV2(q);
  if (cue === 146 && !q.foes.length && q.round < streetBlocks.length-1 && Math.floor(now / 18) % 2 === 0) {
    label("GO!  →", 726, 232, gold);
  }
  if (q.freeze) {
    box(320, 14, 160, 40, ink, blue);
    sprC("ui_hud", "icon_frost", 356, 30, 22, 22);
    mid((q.freeze / 60).toFixed(1) + " s", 412, 30, mint, 17);
    barSlice("bar_track_dark", 330, 42, 140, 6);
    barSlice("bar_fill_blue", 330, 42, (140 * q.freeze) / 216, 6);
  }

  if (q.combo && q.chain >= 3 && cue !== 290)
    text(q.chain + "×", 320, 38, paper, 24);
  for (const [i, e] of q.foes.filter((e) => e.boss).entries()) {
    let y = 448 - i * 32;
    box(221, y - 14, 358, 26);
    text(
      { giant_goat: "Giant goat", attendant: "Ticket lady", stray_dog: "Alpha Stray Dog", bag:"Oversize" }[e.n] || cap(e.n),
      234,
      y,
      paper,
      14,
    );
    barSlice("bar_track_dark", 332, y - 6, 232, 12);
    barSlice("bar_fill_pink", 332, y - 6, 232 * Math.max(0, e.hp / e.max), 12);
  }
  if (q.total) chart(q);
  if (q.toast && !(cue === 290 && (keys.c || pad.c || q.showMap)))
    label(q.msg, 400, 85, mint);
}
// Each symbol spans a 3×3 room. Open two-tile corridors between adjacent rooms.
const wings = {
  385: [
    "L..#..E..#..L",
    "##.#.###.#.##",
    "...#..S..#...",
    ".####.#.####.",
    "..S...#...S..",
    "##.##...##.##",
    "L..#..@..#..L",
  ],
  420: [
    "@....#..S..#..E",
    ".###.#.###.#.#.",
    ".#L#...#.....#.",
    ".#.#.###.#####.",
    "S..#...#..S..#.",
    "##.###.#####.#.",
    "...#...#L....#S",
    ".###.###.#####.",
    "..L..#...S.....",
  ],
  458: [
    "L....#..L..#..E",
    "####.#.###.#.#.",
    "..S..#...#...#L",
    ".###.###S#####.",
    ".#L..#...#..S..",
    ".#####.#.#.###.",
    "...S...#...#...",
    ".###.#####.#.##",
    "@..#...L..S#..L",
  ],
};
function maze(q, id) {
  const rows = wings[id],
    w = 4 * rows[0].length + 1,
    h = 4 * rows.length + 1;
  current = "maze";
  const block = new Uint8Array(w * h).fill(1);
  map = { w, h, block, water: [], lights: [] };
  q.seen = new Set();
  q.webs = [];
  rows.forEach((row, j) =>
    [...row].forEach((c, i) => {
      if (c === "#") return;
      const x = i * 4 + 2,
        y = j * 4 + 2,
        p = point(x, y);
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++) block[(y + dy) * w + x + dx] = 0;
      if (i && row[i - 1] !== "#")
        block[y * w + x - 2] = block[(y + 1) * w + x - 2] = 0;
      if (j && rows[j - 1][i] !== "#")
        block[(y - 2) * w + x] = block[(y - 2) * w + x + 1] = 0;
      if (c === "@") Object.assign(q.hero, p);
      if (c === "E") q.exit = p;
      if (c === "L") q.items.push(p);
      if (c === "S") spawn(q, "spider", x, y, 7);
      if (c === "." && id === 420 && (i + j) % 4 === 1) q.webs.push(p);
    }),
  );
  q.total = q.items.length;
  explore(q);
  ground = document.createElement("canvas");
  ground.width = w * 32;
  ground.height = h * 32;
  canopy = ground.cloneNode();
  const ctx = ground.getContext("2d"),
    cellar = id === 458;
  block.forEach((wall, n) => {
    const x = (n % w) * 32,
      y = Math.floor(n / w) * 32;
    if (!wall) {
      tile(cellar ? T.cellar_floor : T.hall_floor, x, y, ctx);
      if (block[n - w]) rect(x, y, 32, 10, "#100d285e", ctx);
      if (block[n - 1]) rect(x, y, 6, 32, "#100d283d", ctx);
      // Coloured runners mark junctions and help distinguish the wings.
      if (
        (x / 32) % 4 === 2 &&
        (y / 32) % 4 === 2 &&
        !block[n + 2] &&
        !block[n - 2]
      ) {
        spr(
          "objects_fx",
          cellar ? "maze_runner_blue" : x < w * 16 ? "maze_runner_red" : "maze_runner_teal",
          x,
          y,
          32,
          32,
          ctx,
        );
      }
      if (n % 17 === 0) rect(x + 13, y + 13, 6, 6, "#ffdb893a", ctx);
      return;
    }
    spr("objects_fx", cellar ? "maze_wall_cellar" : "maze_wall_hall", x, y, 32, 32, ctx);
    if (block[n + w] === 0) {
      tile(cellar ? T.cellar_wall : T.hall_wall, x, y, ctx);
      rect(x, y, 32, 3, gold + "88", ctx);
    }
  });
}
function explore(q) {
  const x = q.hero.x >> 5,
    y = q.hero.y >> 5;
  for (let j = -4; j <= 4; j++)
    for (let i = -4; i <= 4; i++) {
      const n = (y + j) * map.w + x + i;
      if (x + i >= 0 && x + i < map.w && !map.block[n] && i * i + j * j <= 16)
        q.seen.add(n);
    }
}
function chart(q) {
  if (!q.chart) return label("C   •   Explored paths", 400, 451, blue);
  const x = 400 - map.w * 5,
    y = 240 - map.h * 5;
  box(x - 10, y - 10, map.w * 10 + 20, map.h * 10 + 20, ink, blue);
  for (const n of q.seen)
    rect(
      x + (n % map.w) * 10,
      y + Math.floor(n / map.w) * 10,
      10,
      10,
      "#716e92",
    );
  for (const p of [q.exit, ...q.items, q.hero]) {
    const i = p.x >> 5,
      j = p.y >> 5;
    if (p === q.hero || (p === q.exit && q.seen.has(j * map.w + i)) || p.taken)
      sprC("ui_hud", p === q.hero ? "map_dot_mint" : "map_dot_gold", x + i * 10 + 5, y + j * 10 + 5, 14, 14);
  }
}
