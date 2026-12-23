// A concourse links five courts. Each court has a public gate lounge
// opposite a shop. The two farthest rooms are the reunion point.
const V2_W = 196,
  V2_H = 44;
const v2Shops = [
  [
    "cafe",
    "Cafe Quito",
    "girl",
    62,
    5,
    "Two friends? One ordered five coffees. The other took him down to Duty-Free.",
  ],
  [
    "dutyfree",
    "Duty-Free",
    "granny",
    3,
    5,
    "Mary tried every perfume. Follow the cloud of jasmine to Terminal Books.",
  ],
  [
    "books",
    "Terminal Books",
    "guy2",
    22,
    5,
    "Gianni wanted sheet music. I sent him to the fellow at Andes Gifts.",
  ],
  [
    "souvenirs",
    "Andes Gifts",
    "guy",
    81,
    25,
    "They split up at the food court. Ask the chef. He sees everything.",
  ],
  [
    "food",
    "Food Court",
    "girl",
    3,
    25,
    "Gianni followed the guitars to Andes Music. Mary went across to the boutique. Here, eat!",
  ],
].map(([id, name, n, sx, sy, clue], i) => {
  const doorX = 23 + 32 * i,
    north = i % 2 === 0;
  return {
    id,
    name,
    sx,
    sy,
    doorX,
    x: doorX - 8,
    y: north ? 5 : 28,
    w: 16,
    h: 12,
    side: north ? "N" : "S",
    keeper: { x: doorX, y: north ? 10 : 36, n, tint: i + 1 },
    lines: (lead, mate) => [
      [
        lead,
        [
          "Have you seen Mary and Gianni? We're missing half our group.",
          "Did Mary and Gianni come through here together?",
          "I'm looking for two people who should be on a plane.",
          "Did a guy looking for sheet music stop here with Mary?",
          "Please tell me you've seen Mary and Gianni.",
        ][i],
      ],
      [["barista", "clerk", "bookseller", "vendor", "chef"][i], clue],
      [
        mate,
        [
          "Five coffees? That's Gianni. Let's go!",
          "Jasmine. Got it.",
          "Gifts next. Keep moving!",
          "Of course he found the food court.",
          "Music and clothes. We should've guessed.",
        ][i],
      ],
    ],
  };
});
const v2Destinations = [
  {
    id: "music",
    name: "Andes Music",
    sx: 81,
    sy: 5,
    x: 175,
    y: 5,
    w: 16,
    h: 12,
    doorX: 183,
    side: "N",
    who: "gianni",
    px: 183,
    py: 10,
  },
  {
    id: "boutique",
    name: "Andes Boutique",
    sx: 3,
    sy: 5,
    x: 175,
    y: 28,
    w: 16,
    h: 12,
    doorX: 183,
    side: "S",
    who: "mary",
    px: 183,
    py: 34,
  },
];
const v2Gates = v2Shops.map((shop, id) => ({
  id,
  shop,
  x: shop.doorX + 13,
  triggerX: shop.doorX - 7,
  y0: 19,
  y1: 25,
  label: id === 4 ? "EAST GALLERY" : "GATE 0" + (id + 5),
}));
const v2Belts = v2Gates.map(({ x }, i) => ({
  x0: x - 5,
  x1: x + 8,
  y0: i % 2 ? 23 : 20,
  y1: i % 2 ? 24 : 21,
}));
function counterSpot(s) {
  return point(s.doorX, s.side === "N" ? 13 : 33);
}
function buildAirportV2Map() {
  loadMap("airport");
  const classic = map,
    source = [ground, canopy];
  const rugs = classic.layers.find((l) => l.name === "ground2").tiles;
  const w = V2_W,
    h = V2_H,
    block = new Uint8Array(w * h).fill(1);
  ground = document.createElement("canvas");
  ground.width = w * 32;
  ground.height = h * 32;
  canopy = ground.cloneNode();
  const ctx = ground.getContext("2d");
  rect(0, 0, ground.width, ground.height, ink, ctx);
  function stamp(sx, sy, x, y, width, height, solid = true) {
    [ground, canopy].forEach((c, i) =>
      c
        .getContext("2d")
        .drawImage(
          source[i],
          sx * 32,
          sy * 32,
          width * 32,
          height * 32,
          x * 32,
          y * 32,
          width * 32,
          height * 32,
        ),
    );
    for (let j = 0; j < height; j++)
      for (let i = 0; i < width; i++)
        block[(y + j) * w + x + i] = solid
          ? classic.block[(sy + j) * classic.w + sx + i]
          : 0;
  }
  function lay(x, y, t, wall = false) {
    tile(t, x * 32, y * 32, ctx);
    block[y * w + x] = Number(wall);
  }
  // Use the terminal's framed glass and steel posts for solid partitions.
  // The plain plaster tiles share too many colours with the walking surface.
  function partition(x, y) {
    lay(x, y, x % 5 === 0 ? 948 : 850, true);
  }
  function windows(x0, y, count) {
    for (let x = x0; x < x0 + count; x++)
      for (let row = 0; row < 2; row++) {
        lay(x, y + row, 948, true);
        if (x % 5 < 3) lay(x, y + row, row ? 772 : 752, true);
      }
  }
  // The courtyards' side doors led into the first terminal's halls. Here
  // there is nothing behind them, so glaze them over.
  function closeCourtyard(x, y) {
    lay(x, y + 3, 947, true);
    lay(x, y + 4, 947, true);
  }
  const supports = classic.layers.find(l => l.name === "supports").tiles;
  // Windowed transfer corridors, widening into carpeted departure halls.
  for (let x = 3; x <= 192; x++) {
    const narrow = v2Gates.some((g) => Math.abs(x - g.x) <= 4);
    const top = narrow ? 19 : 17,
      bottom = narrow ? 25 : 27;
    for (let y = top; y <= bottom; y++)
      lay(x, y, y === top || y === bottom || y === 22 ? 1015 : 1031);
    for (let y = 0; y < 2; y++) {
      lay(x, top - 2 + y, 948, true);
      if (x % 6 < 4) lay(x, top - 2 + y, y ? 772 : 752, true);
    }
    partition(x, bottom + 1);
  }
  // Original terminal rooms include the shelves, guitar stands, tables,
  // check-in furniture, plants and their separate overhead layers.
  for (const s of [...v2Shops, ...v2Destinations]) {
    const north = s.side === "N";
    stamp(s.sx, s.sy, s.x, s.y, 16, 12);
    windows(s.x, s.y - 2, 16);
    for (let x = s.x; x < s.x + 16; x++) {
      const edge = north ? 16 : 28;
      if (Math.abs(x - s.doorX) <= 1) {
        canopy
          .getContext("2d")
          .clearRect(
            x * 32,
            (north ? edge : edge - 2) * 32,
            32,
            north ? 32 : 96,
          );
        for (let y = north ? 16 : 26; y <= (north ? 16 : 28); y++)
          lay(x, y, 1015);
      } else if (north) {
        // The front row of the original shop contains the register bases.
        const base = supports[(s.sy + 11) * classic.w + s.sx + x - s.x];
        if (base) block[16 * w + x] = 1;
        else partition(x, 16);
      }
    }
    if (!s.keeper) continue;
    // Keep the approach clear even in the bakery's original table layout.
    for (let dx = -1; dx <= 1; dx++) {
      const x = s.doorX + dx;
      for (let y = north ? 10 : 29; y <= (north ? 15 : 36); y++) {
        const t = rugs[(s.sy + y - s.y) * classic.w + s.sx + 8 + dx];
        if (t) lay(x, y, t);
        canopy.getContext("2d").clearRect(x * 32, y * 32, 32, 32);
      }
      const counterY = north ? 11 : 34;
      lay(x, counterY, 1342 + dx, true);
      lay(x, counterY + 1, 1362 + dx, true);
    }
    // Each shop faces a courtyard or a blue lounge. Lounges to the south
    // include two rows of hall, to reach them past the vending machines.
    const courtyard = s.id === "dutyfree" || s.id === "food",
      loungeY = north ? 29 : 9,
      hall = north && !courtyard ? 2 : 0;
    stamp(courtyard ? 62 : 22, 25 - hall, s.x, loungeY, 16, 8 + hall);
    if (courtyard)
      for (const x of [s.x, s.x + 15]) closeCourtyard(x, loungeY);
    if (north)
      for (let x = s.x; x < s.x + 16; x++) partition(x, loungeY + 8 + hall);
    else windows(s.x, loungeY - 2, 16);
    for (let x = s.doorX - 1; x <= s.doorX + 1; x++) {
      lay(x, north ? 28 : 16, 1015);
      canopy.getContext("2d").clearRect(x * 32, (north ? 28 : 16) * 32, 32, 32);
    }
  }
  // Frame the lounge openings, leaving the centre aisle clear.
  for (const s of v2Shops) {
    const edge = s.side === "N" ? 28 : 16;
    for (let x = s.x; x < s.x + s.w; x++)
      if (Math.abs(x - s.doorX) > 1) partition(x, edge);
  }
  // Gate 04 uses the original check-in islands and waiting area.
  for (const [sx, y] of [[22, 9], [62, 28]]) {
    stamp(sx, 25, 3, y, 11, 8);
    // Only part of the room fits, so end it on a glass wall.
    canopy.getContext("2d").clearRect(13 * 32, y * 32, 32, 8 * 32);
    for (let j = 0; j < 8; j++) {
      lay(13, y + j, rugs[(25 + j) * classic.w + sx + 10]);
      lay(13, y + j, [0, 2, 5, 7].includes(j) ? 948 : 947, true);
    }
  }
  windows(3, 7, 11);
  closeCourtyard(3, 28);
  for (let x = 3; x <= 13; x++) partition(x, 36);
  for (const x of [5, 10]) {
    stamp(25, 49, x, 18, 4, 2);
    stamp(25, 49, x, 25, 4, 2);
    lay(x, 20, T.suitcase1, true);
    lay(x + 3, 24, T.suitcase2, true);
  }
  for (const x of [4, 10]) {
    lay(x, 17, 1656, true);
    lay(x + 1, 17, 1657, true);
  }
  for (const s of v2Shops) {
    const north = s.side === "N";
    // Departure boards, paired banks of seats and baggage at the court edges.
    for (const x of [s.x + 1, s.x + 12]) {
      const y = north ? 26 : 18;
      for (let i = 0; i < 3; i++) lay(x + i, y, north ? 1526 : 1527, true);
      lay(x + 1, north ? 27 : 17, T.suitcase2, true);
      const boardY = north ? 28 : 16;
      lay(x, boardY, 1656, true);
      lay(x + 1, boardY, 1657, true);
    }
  }
  // The two boarding lanes stay open all the way to the west wall.
  for (let y = 17; y <= 27; y++) lay(3, y, y === 17 ? 948 : 947, true);
  // Close the far end of the east gallery.
  for (let y = 15; y <= 28; y++) {
    if (y >= 17 && y <= 27) lay(193, y, 1015);
    lay(193, y, y > 17 && y < 28 ? 947 : 948, true);
  }
  current = "airport_v2";
  map = { w, h, block, water: [], lights: [] };
}

function setV2GateBlocked(gate, blocked) {
  for (let y = gate.y0; y <= gate.y1; y++) {
    map.block[y * map.w + gate.x] = blocked ? 1 : 0;
  }
}

function buildV2Plan() {
  const c = document.createElement("canvas");
  c.width = V2_W * 3;
  c.height = V2_H * 3;
  const ctx = c.getContext("2d");
  for (let y = 0; y < V2_H; y++) {
    for (let x = 0; x < V2_W; x++) {
      const b = map.block[y * V2_W + x];
      rect(x * 3, y * 3, 3, 3, b ? "#181a22" : "#5a6072", ctx);
    }
  }
  // Highlight moving walkways on minimap
  for (const b of v2Belts) {
    rect(
      b.x0 * 3,
      b.y0 * 3,
      (b.x1 - b.x0 + 1) * 3,
      (b.y1 - b.y0 + 1) * 3,
      "#368d9e",
      ctx,
    );
  }
  // Gate 04 highlight
  rect(3 * 3, 14 * 3, 12 * 3, 16 * 3, "#4b6958", ctx);
  return c;
}

function terminalV2(q, p) {
  buildAirportV2Map();
  q.found = [...(p.found || [])];
  q.party = ["missy", ...q.found];
  // Ignore coordinates and partial waves from older terminal layouts.
  const resumed = p.layout === 3;
  q.checkedShops = new Set(resumed ? p.checkedShops : []);
  q.gatesOpen = new Set(resumed ? p.gatesOpen : []);
  if (q.found.length)
    for (const gate of v2Gates) {
      q.gatesOpen.add(gate.id);
      q.checkedShops.add(gate.shop.id);
    }
  q.cleared = new Set(resumed ? p.cleared : []);
  q.left =
    q.found.length === 2 ? sprintTime() : (resumed && p.left) || 8 * 3600;
  q.dialog = null;
  q.returnMode = q.found.length === 2;
  q.showMap = false;
  q.carts = [];
  q.raceStart = p.raceStart || (q.returnMode ? point(183, 22) : null);

  // Apply security barriers for unopened gates
  for (const gate of v2Gates) {
    setV2GateBlocked(gate, !q.gatesOpen.has(gate.id));
  }

  Object.assign(
    q.hero,
    (resumed && p.pos) || (q.found.length ? point(183, 22) : point(8, 22)),
  );
  // Earlier builds let players save on the new counter fronts.
  if (resumed && p.pos) {
    for (const s of v2Shops) {
      const spot = counterSpot(s);
      if (Math.abs(spot.x - q.hero.x) < 56 && Math.abs(spot.y - q.hero.y) < 54 &&
          [-8, 8].some(dx => [-5, 5].some(dy =>
            map.block[((q.hero.y + dy) >> 5) * map.w + ((q.hero.x + dx) >> 5)])))
        Object.assign(q.hero, spot);
    }
  }
  q.hero.dir = 2;

  q.targets = v2Destinations.map((d) => ({
    ...point(d.px, d.py),
    n: d.who,
    shopName: d.name,
  }));

  // Ambient terminal travellers strolling the hallways
  const rand = rng(902);
  travellers = [];
  for (let i = 0; i < 48; i++) {
    const tx = 16 + Math.floor(rand() * 170);
    const ty = i % 2 ? 19 : 25;
    if (
      map.block[ty * V2_W + tx] ||
      travellers.some((p) => dist(p, point(tx, ty)) < 80)
    )
      continue;
    travellers.push({
      ...point(tx, ty),
      n: ["guy", "girl", "guy2", "granny"][i % 4],
      dir: i % 2 ? 1 : 2,
      tint: Math.floor(rand() * 6),
      phase: i * 17,
      walk: true,
    });
  }

  q.plan = buildV2Plan();
  notice(
    q,
    q.returnMode
      ? "Final call • One minute to reach Gate 04!"
      : "Clear each rush, then ask the clerk",
    130,
  );
}

function saveAirportV2(q) {
  if (q.dialog) return;
  checkpoint({
    lead: q.lead,
    elapsed: q.elapsed + q.clock,
    damage: q.damage,
    helped: q.helped,
    found: [...q.found],
    checkedShops: [...q.checkedShops],
    gatesOpen: [...q.gatesOpen],
    layout: 3,
    raceStart: q.raceStart,
    cleared: [...q.cleared],
    // A pause during final call must not strand a Continue with a
    // fraction of a second remaining. Retry the sprint from the reunion.
    pos: q.returnMode ? q.raceStart : { x: q.hero.x, y: q.hero.y },
    left: q.returnMode ? sprintTime() : Math.max(q.left, 1),
  });
}

function startV2Dialog(q, lines, onDone = null) {
  q.dialog = { lines, i: 0, onDone };
  sound("tick");
}

function sprintTime() {
  return 60 * 60;
}
function nextGate(q) {
  return v2Gates.find((g) => !q.gatesOpen.has(g.id));
}
function spawnV2Wave(q, gate, second = false) {
  q.reinforced = second;
  // b = charging case, r = ranged passenger, g = melee passenger.
  const groups = [
    ["gbb", "rbg"],
    ["bbrg", "gbbr"],
    ["grbg", "rbbr"],
    ["bbbr", "ggrb"],
    ["rbrbg", "bgrbb"],
  ];
  const x = gate.shop.doorX;
  const reverse = second && q.hero.x > (x - 2) * 32;
  [...groups[gate.id][+second]].forEach((type, i) => {
    const n =
      type === "b"
        ? "bag"
        : type === "r"
          ? gate.id % 2
            ? "granny"
            : "girl"
          : i % 2
            ? "guy"
            : "guy2";
    const heavy = gate.id === 4 && second && !i;
    const e = spawn(
      q,
      n,
      x + (reverse ? -1 : 1) * (7 - i * 2),
      [22, 19, 24, 20, 23][i],
      heavy ? 30 : (type === "b" ? 6 : 8) + Math.floor(gate.id / 2),
    );
    e.ranged = type === "r";
  });
  sound("sting");
  notice(
    q,
    second
      ? "More luggage! Dodge, then counter!"
      : "Gate 0" + (5 + gate.id) + " • Clear the crowd!",
    95,
  );
}

function onV2Belt(p) {
  const tx = p.x / 32,
    ty = p.y / 32;
  return v2Belts.some(
    (b) => tx >= b.x0 && tx <= b.x1 + 1 && ty >= b.y0 && ty <= b.y1 + 1,
  );
}

function searchAirportV2(q, tap) {
  const h = q.hero;

  // Shopkeeper / discovery dialogue overlay (pauses countdown while reading)
  if (q.dialog) {
    if (tap.a) {
      q.dialog.i++;
      sound("tick");
      if (q.dialog.i >= q.dialog.lines.length) {
        const cb = q.dialog.onDone;
        q.dialog = null;
        if (cb) cb();
      }
    }
    return;
  }

  if (--q.left <= 0) {
    q.expired = true;
    mode = "lost";
    menuIndex = 0;
    q.left = q.returnMode ? sprintTime() : 8 * 3600;
    if (q.returnMode) Object.assign(h, q.raceStart);
    saveAirportV2(q);
    score("");
    return;
  }
  if (!q.returnMode && q.clock % 600 === 0) saveAirportV2(q);

  if (q.returnMode) {
    if (q.left <= 5 * 60 && q.left % 60 === 0) tone(76, 0.12, "sine", 0.12);
    // A cart approaches from the west in the runner's lane. The warning
    // locks to that lane, giving time to sidestep or dash through.
    if (
      !q.carts.length &&
      h.x > 19 * 32 &&
      h.y > 19 * 32 &&
      h.y < 26 * 32 &&
      (!q.nextCart || q.clock >= q.nextCart)
    ) {
      q.carts.push({ x: h.x - 390, y: h.y, warn: 42 });
      q.nextCart = q.clock + 210;
    }
    for (const c of q.carts) {
      if (c.warn) {
        c.warn--;
        continue;
      }
      c.x += 4.6;
      if (
        !c.hit &&
        !q.dash &&
        !q.inv &&
        Math.abs(h.x - c.x) < 54 &&
        Math.abs(h.y - c.y) < 26
      ) {
        c.hit = true;
        q.left = Math.max(1, q.left - 90);
        q.inv = 55;
        sparks(q, h, pink, 10);
        sound("hit");
        notice(q, "Cart collision! -1.5 s", 55);
      }
    }
    q.carts = q.carts.filter((c) => c.x < h.x + 470 && c.x < 191 * 32);
  }
  // Westbound belts resist the search party and speed up on final call.
  if (onV2Belt(h) && !q.dash) {
    const push = q.returnMode ? -3.6 : -2.1;
    const facing = h.dir;
    move(h, push, 0);
    h.dir = facing;
    if (q.returnMode && q.clock % 5 === 0) sparks(q, h, mint, 1);
  }

  const gate = nextGate(q);
  if (gate && !q.cleared.has(gate.id) && !q.foes.length) {
    if (q.reinforced) {
      q.cleared.add(gate.id);
      q.reinforced = q.fighting = false;
      q.shots = [];
      notice(q, "All clear! Ask at " + gate.shop.name, 115);
      saveAirportV2(q);
    } else if (q.fighting) spawnV2Wave(q, gate, true);
    else if (h.x >= gate.triggerX * 32) {
      q.fighting = true;
      spawnV2Wave(q, gate);
    }
  }

  // Shopkeeper interactions (ask for Gianni / Mary!)
  const mate = q.lead === "dylan" ? "missy" : "dylan";
  const nearShop = v2Shops.find((s) => {
    const kp = counterSpot(s);
    return !q.returnMode && dist(h, kp) < 62;
  });
  if (tap.a && nearShop && !q.foes.length) {
    startV2Dialog(q, nearShop.lines(q.lead, mate), () => {
      if (gate?.shop === nearShop && q.cleared.has(gate.id)) {
        q.checkedShops.add(nearShop.id);
        q.gatesOpen.add(gate.id);
        setV2GateBlocked(gate, false);
        q.plan = buildV2Plan();
        q.hp = Math.min(q.max, q.hp + 2);
        sound("bell");
        sparks(q, h, mint, 16);
        notice(q, gate.label + " open!", 100);
      }
      saveAirportV2(q);
    });
    return;
  }

  // Rescue Mary & Gianni in the far-east shops!
  const nearTarget = q.targets.find(
    (t) => !q.found.includes(t.n) && dist(h, t) < 64,
  );
  if (tap.a && !gate && nearTarget) {
    q.found.push(nearTarget.n);
    q.party.push(nearTarget.n);
    sound("win");
    sparks(q, nearTarget, mint, 22);
    q.hp = q.max;
    const both = q.found.length === 2;
    const lines =
      nearTarget.n === "gianni"
        ? [
            [
              "gianni",
              "Whoa, look at this guitar — it's to die for! Wait, are we boarding?!",
            ],
            [q.lead, "GIANNI! The plane is literally leaving!"],
          ]
        : [
            ["mary", "Oh! I was just browsing this shop and you guys left me!"],
            [
              q.lead,
              // Only Missy calls her Maz.
              `Grab your stuff, ${q.lead === "missy" ? "Maz" : "Mary"} — we gotta run!`,
            ],
          ];
    if (both) {
      lines.push([
        q.lead,
        q.lead === "missy"
          ? "Quick! Jump on the moving walkways — race back to Gate 04!"
          : "Quick! Let's use the moving walkways to get back to Gate 04!",
      ]);
    }
    startV2Dialog(q, lines, () => {
      if (both) {
        q.returnMode = true;
        q.left = sprintTime();
        q.raceStart = { x: h.x, y: h.y };
        notice(q, "One minute! Ride the walkways to Gate 04! ←", 150);
        sound("phase");
      } else {
        notice(
          q,
          cap(nearTarget.n) + " found! (" + q.found.length + "/2)",
          110,
        );
      }
      saveAirportV2(q);
    });
    return;
  }

  // Ambient hallway walkers
  for (const p of travellers) {
    if ((q.clock + p.phase) % 210 < 120) {
      const old = p.x;
      move(p, p.dir === 1 ? -0.55 : 0.55, 0);
      if (
        p.x === old ||
        travellers.some(
          (other) =>
            other !== p &&
            other.y === p.y &&
            Math.abs(other.x - p.x) < 37 &&
            (other.x - p.x) * (p.x - old) > 0,
        )
      )
        p.dir = p.dir === 1 ? 2 : 1;
    } else p.walk = false;
  }

  // Win condition: reach Gate 04 with BOTH Mary and Gianni!
  if (q.found.length === 2 && dist(h, point(7, 22)) < 96) {
    win(q);
  }
}

function drawTerminalV2(q) {
  // Animated moving walkways (travelators)
  for (const b of v2Belts) {
    const x = b.x0 * 32,
      y = b.y0 * 32,
      w = (b.x1 - b.x0 + 1) * 32,
      h = (b.y1 - b.y0 + 1) * 32;
    // Track base + side chrome rails
    rect(x, y, w, h, q.returnMode ? "#122e2b" : "#1c2230");
    rect(x, y, w, 4, q.returnMode ? mint : "#8f98ab");
    rect(x, y + h - 4, w, 4, q.returnMode ? mint : "#8f98ab");
    // Animated conveyor slats & west-pointing chevrons
    const speed = q.returnMode ? 3.2 : 1.6;
    const shift = (now * speed) % 32;
    for (let sx = x + 32 - shift; sx < x + w - 4; sx += 32) {
      rect(sx, y + 6, 3, h - 12, q.returnMode ? "#3cf2cc55" : "#4a556e66");
    }
    for (let cx = x + 48 - ((now * speed) % 64); cx < x + w - 16; cx += 64) {
      if (cx > x + 12) {
        sprC("ui_hud", "chevron_left", cx, y + h / 2, 20, 20);
      }
    }
  }

  for (const gate of v2Gates) {
    const s = gate.shop,
      x = s.doorX * 32 + 16;
    label(
      "GATE 0" + (gate.id + 5),
      x,
      (s.side === "N" ? 26.5 : 17.5) * 32,
      blue,
    );

    if (q.returnMode) {
      const b = v2Belts[gate.id];
      label("← 04", (b.x1 + 2) * 32, (b.y0 + 1) * 32, mint);
    }
  }
  // Gate 04 boarding zone glow
  if (q.found.length === 2) {
    glow(7 * 32 + 16, 22 * 32 + 16, 110 + 10 * Math.sin(now / 7), "#63efd388");
  }

  // Security stanchion barriers for locked checkpoints
  for (const gate of v2Gates) {
    if (q.gatesOpen.has(gate.id)) continue;
    const gx = gate.x * 32 + 16;
    for (let y = gate.y0; y <= gate.y1; y++) {
      rect(gx - 3, y * 32, 6, 32, pink);
      if (y % 2 === 0)
        sprC("objects_fx", "bag_marker_pink", gx, y * 32 + 16, 18, 18);
    }
  }

  // Shop signs & checkmarks
  for (const s of v2Shops) {
    const sx = (s.x + s.w / 2) * 32;
    const sy = s.side === "N" ? 17.5 * 32 : 26.5 * 32;
    const done = q.checkedShops.has(s.id);
    label((done ? "★ " : "") + s.name, sx, sy, done ? mint : gold);
  }
  for (const d of v2Destinations) {
    const sx = (d.x + d.w / 2) * 32;
    const sy = d.side === "N" ? 17.5 * 32 : 26.5 * 32;
    const done = q.found.includes(d.who);
    label((done ? "★ " : "") + d.name, sx, sy, done ? mint : blue);
  }
  label(
    "GATE 04 • PERTH",
    7 * 32 + 16,
    19 * 32,
    q.found.length === 2 ? mint : gold,
  );
}

function terminalPeopleV2(q, models) {
  for (const c of q.carts) {
    if (c.warn) {
      label("CART →", camera.x + 100, c.y, pink);
    } else
      models.push([
        c.y,
        () => {
          sprC("objects_fx", "luggage_cart", c.x, c.y - 12, 112, 48);
          for (let i = 0; i < 3; i++)
            tile(
              i === 1 ? T.suitcase2 : T.suitcase1,
              c.x - 44 + i * 28,
              c.y - 40,
            );
        },
      ]);
  }
  // Ambient travellers
  for (const p of travellers) {
    if (
      Math.abs(p.x - camera.x - 400) < 460 &&
      Math.abs(p.y - camera.y - 240) < 310
    ) {
      const crowded =
        q.foes.some((e) => dist(p, e) < 95) ||
        (q.returnMode && dist(q.hero, p) < 120);
      models.push([
        p.y,
        () => {
          g.save();
          if (crowded) g.globalAlpha = 0.35;
          actor(p.n, p.x, p.y, p.dir, p.walk, 1, p.phase, p.tint);
          g.restore();
        },
      ]);
    }
  }
  for (const x of [6, 11]) {
    const p = point(x + 1, 17);
    models.push([
      p.y,
      () => actor("attendant", p.x, p.y + 12, 0, false, 1, x * 17),
    ]);
  }
  // Shopkeepers behind counters
  for (const s of v2Shops) {
    const kp = point(s.keeper.x, s.keeper.y);
    models.push([
      kp.y,
      () =>
        actor(
          s.keeper.n,
          kp.x,
          kp.y,
          s.side === "N" ? 0 : 3,
          false,
          1,
          0,
          s.keeper.tint,
        ),
    ]);
  }
  // Mary & Gianni waiting in their far-east shops
  for (const t of q.targets) {
    if (q.found.includes(t.n)) continue;
    models.push([
      t.y,
      () => {
        actor(t.n, t.x, t.y, 0, false, 1);
        pin(t.x, t.y - 54, hues[t.n]);
      },
    ]);
  }
}

function terminalSignsV2(q) {
  const h = q.hero;
  // Interaction prompts above shopkeepers & targets
  if (!q.dialog && !q.foes.length && !q.returnMode) {
    for (const s of v2Shops) {
      const kp = counterSpot(s);
      if (dist(h, kp) < 62) {
        label(
          q.checkedShops.has(s.id) ? "Z • Ask again" : "Z • Ask about friends",
          kp.x - camera.x,
          h.y - camera.y + (s.side === "N" ? 52 : -88),
          gold,
        );
      }
    }
    for (const t of q.targets) {
      if (!q.found.includes(t.n) && dist(h, t) < 64) {
        label(
          "Z • Grab " + cap(t.n) + "!",
          t.x - camera.x,
          t.y - camera.y - 56,
          mint,
        );
      }
    }
  }
}

function airportHUDV2(q) {
  // Boarding countdown clock
  const urgent = q.left <= (q.returnMode ? 10 : 60) * 60;
  box(340, 12, 120, 48, ink, urgent ? pink : gold);
  sprC("ui_hud", "icon_plane", 365, 36, 22, 22);
  mid(clockText(q.left), 418, 36, urgent ? pink : paper, 17);

  // Return-sprint banner cue
  const directoryOpen = keys.c || pad.c || q.showMap;
  if (q.returnMode && !q.dialog && !directoryOpen) {
    label("← HOLD X TO RUN • DODGE CARTS", 400, 448, mint);
  } else if (!q.dialog && !directoryOpen && !q.foes.some((e) => e.boss)) {
    const gate = nextGate(q);
    label(
      gate && q.cleared.has(gate.id)
        ? (gate.shop.side === "N" ? "↑ " : "↓ ") +
            gate.shop.name +
            " • Z at counter"
        : "C • Terminal Map     Z • Talk / Fight",
      400,
      452,
      blue,
    );
  }

  // Shopkeeper / rescue dialogue overlay
  if (q.dialog) {
    const [who, line] = q.dialog.lines[q.dialog.i];
    const col = hues[who] || gold;
    box(42, 324, 716, 134, ink, "#9486ba");
    box(56, 305, 160, 36, ink, col);
    mid(cap(who), 136, 323, col, 18);
    let lines = [""];
    for (const word of line.split(" ")) {
      const a = lines.at(-1);
      if (textWidth(a ? a + " " + word : word, 20) > 635) lines.push(word);
      else lines[lines.length - 1] = a ? a + " " + word : word;
    }
    lines.forEach((l, i) => text(l, 70, 365 + i * 28, paper, 20));
    pin(725, 439, col);
    return;
  }

  // Interactive Terminal Minimap (hold C)
  if (directoryOpen) {
    const mx = 400 - V2_W * 1.5,
      my = 128;
    box(mx - 12, my - 34, V2_W * 3 + 24, V2_H * 3 + 54, ink, blue);
    mid("TERMINAL DIRECTORY • HALLWAY CONCOURSE", 400, my - 15, gold, 15);
    g.drawImage(q.plan, mx, my);
    for (const s of v2Shops) {
      const sx = mx + (s.x + s.w / 2) * 3,
        sy = my + (s.y + s.h / 2) * 3;
      mid(s.name, sx, sy, q.checkedShops.has(s.id) ? mint : gold, 13);
    }
    for (const t of q.targets) {
      if (q.found.includes(t.n)) continue;
      mid(
        cap(t.n),
        mx + (t.x / 32) * 3,
        my + (t.y / 32) * 3 - 9,
        hues[t.n],
        14,
      );
      rect(mx + (t.x / 32) * 3 - 4, my + (t.y / 32) * 3 - 4, 8, 8, hues[t.n]);
    }
    mid("04", mx + 22, my + 52, mint, 14);
    const gate = nextGate(q);
    if (gate) rect(mx + gate.x * 3, my + 57, 3, 21, pink);
    mid(task(q), 400, my + V2_H * 3 + 10, gold, 14);
    mid(controls("Release C to return"), 400, 453, paper, 16);
    // Player dot
    rect(
      mx + (q.hero.x / 32) * 3 - 4,
      my + (q.hero.y / 32) * 3 - 4,
      8,
      8,
      paper,
    );
  }
}

function nearAirportV2Talk(q) {
  if (q.foes.length || q.returnMode) return false;
  const h = q.hero;
  return (
    v2Shops.some((s) => dist(h, counterSpot(s)) < 62) ||
    q.targets.some((t) => !q.found.includes(t.n) && dist(h, t) < 64)
  );
}
function airportV2Goal(q) {
  if (q.found.length === 2) {
    if (q.hero.y < 17 * 32 || q.hero.y >= 28 * 32) {
      const room = [...v2Shops, ...v2Destinations].find(
        (s) => Math.abs(s.doorX * 32 - q.hero.x) < 9 * 32,
      );
      if (room) return point(room.doorX, 22);
    }
    return point(7, 22);
  }
  if (q.foes.length) return q.foes[0];
  const gate = nextGate(q);
  if (gate)
    return q.cleared.has(gate.id)
      ? counterSpot(gate.shop)
      : point(gate.triggerX + 1, 22);
  return q.targets.find((t) => !q.found.includes(t.n)) || point(7, 22);
}
