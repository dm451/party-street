// Each leg changes the scenery and the spacing of wildlife encounters.
const legs = ["Perth", "Hills", "Red Dirt", "Nightfall"];
const legLength = 2100,
  finish = legs.length * legLength;
const legAt = (z) => Math.min(legs.length - 1, Math.floor(z / legLength));
function initRoad(q) {
  q.distance = 0;
  q.speed = 0;
  q.car = 0;
  q.fuel = 60;
  q.lean = 0;
  q.rings = 0;
  q.slipstream = 0;
  q.gates = [];
  const rand = rng(445);
  for (let z = 90; z < finish; z += 57 - legAt(z) * 4 + rand() * 22) {
    const lane = Math.floor(rand() * 3) - 1,
      t = rand();
    q.items.push({
      z,
      lane,
      kind: t < 0.24 ? "fuel" : t < 0.31 ? "pizza" : t < 0.67 ? "roo" : "goat",
      phase: rand() * 6,
    });
    if (legAt(z) && t > 0.92 - legAt(z) * 0.065)
      q.items.push({
        z,
        lane: lane === 1 ? 0 : lane + 1,
        kind: "roo",
        phase: 0,
      });
  }
  // Slalom gates are placed midway between obstacle groups.
  let prev = 0,
    nextLane = -1;
  for (let item of q.items) {
    if (
      item.z - prev > 55 &&
      item.z > 400 &&
      (!q.gates.length || q.gates.at(-1).z + 245 < item.z)
    ) {
      q.gates.push({ z: (prev + item.z) / 2, lane: nextLane });
      nextLane = [0, 1, 0, -1][(q.gates.length - 1) % 4];
    }
    prev = item.z;
  }
}
const bend = (z) => Math.sin(z * 0.006) * 0.6 + Math.sin(z * 0.012) * 0.29;
function lane(o, q) {
  return (
    o.lane +
    (o.kind === "roo"
      ? (0.2 + legAt(o.z) * 0.05) * Math.sin(q.clock * 0.045 + o.phase)
      : 0)
  );
}
function drive(q, k) {
  if (q.slipstream > 0) q.slipstream--;
  const boost = !k.b && (q.slipstream || (k.a && q.fuel > 0));
  q.speed += ((k.b ? 0.49 : boost ? 1.74 : 1.02) - q.speed) * 0.043;
  q.fuel = clamp(q.fuel + (boost && !q.slipstream ? -0.37 : 0.038), 0, 100);
  q.lean += (+!!k.r - !!k.l - q.lean) * 0.28;
  q.car = clamp(
    q.car +
      q.lean * 0.054 -
      (0.006 + legAt(q.distance) * 0.0015) * bend(q.distance) * q.speed,
    -1.44,
    1.44,
  );
  const section = legAt(q.distance);
  q.distance += q.speed;
  if (section !== legAt(q.distance)) {
    const healed = q.hp < q.max;
    if (healed) q.hp++;
    q.fuel = Math.min(q.fuel + 20, 100);
    notice(q, legs[section + 1] + (healed ? "   •   +1 ♥   + Turbo" : "   •   + Turbo"), 110);
    sound("bell");
  }
  q.braking = k.b;
  if (q.inv) q.inv--;
  for (let gate of q.gates) {
    if (gate.passed || gate.z > q.distance) continue;
    gate.passed = true;
    if (Math.abs(q.car - gate.lane) < 0.48) {
      q.rings++;
      tone(72 + q.rings * 3);
      if (q.rings === 3) {
        q.slipstream = 180;
        q.rings = 0;
        q.inv = Math.max(q.inv, 180);
        sound("win");
        notice(q, "Slipstream!   •   3 s shield + turbo", 85);
      } else notice(q, "Gate   " + q.rings + " / 3", 40);
    }
  }
  for (let o of q.items) {
    let dz = o.z - q.distance;
    if (dz > 2 || dz < -3 || o.passed) continue;
    o.passed = true;
    const d = Math.abs(lane(o, q) - q.car);
    if (d < (assist ? 0.34 : 0.44)) {
      if (o.kind === "fuel" || o.kind === "pizza") {
        q.fuel = Math.min(q.fuel + 34, 100);
        const gain = o.kind === "pizza" ? Math.min(2, q.max - q.hp) : 0;
        q.hp += gain;
        sound("bell");
        notice(q, gain ? "+" + gain + " ♥   + Turbo" : "+ Turbo", 50);
      } else if (!q.inv) {
        hurt(q);
        q.speed = 0.15;
      }
    } else if (d < 0.67 && !["fuel", "pizza"].includes(o.kind)) {
      q.fuel = Math.min(100, q.fuel + 12);
      notice(q, "Near miss!   + Turbo", 46);
      tone(80);
    }
  }
  if (q.distance >= finish) win(q);
}
function drawRoad(q) {
  g.drawImage(art.backdrop_highway_day, 0, 0, W, 192);
  let s = q.distance;
  const dusk = clamp((s / finish - 0.36) * 3, 0, 1);
  if (dusk > 0) {
    g.save();
    g.globalAlpha = dusk;
    g.drawImage(art.backdrop_highway_dusk, 0, 0, W, 192);
    g.restore();
  }
  const leg = legAt(s);
  const horizons = [
    "highway_horizon_perth",
    "highway_horizon_hills",
    "highway_horizon_outback",
    "highway_horizon_night",
  ];
  const drawHorizon = (img, alpha = 1) => {
    if (!img || alpha <= 0) return;
    const span = W * 2;
    const ox = (((-bend(s) * 210 - s * 0.12) % span) + span) % span;
    g.save();
    g.globalAlpha = alpha;
    for (let x = ox - span; x < W; x += span) {
      g.drawImage(img, round(x), 0, W, 192);
      g.save();
      g.translate(round(x + span), 0);
      g.scale(-1, 1);
      g.drawImage(img, 0, 0, W, 192);
      g.restore();
    }
    g.restore();
  };
  const legPos = (s % legLength) / legLength;
  const blend = leg < 3 ? clamp((legPos - 0.78) / 0.22, 0, 1) : 0;
  drawHorizon(art[horizons[leg]], 1 - blend);
  if (blend > 0) drawHorizon(art[horizons[leg + 1]], blend);
  rect(0, 189, 800, 300, "#e9a75d");
  const project = (z) => {
    let d = 26 / (26 + z),
      // Compress distant bends so the highway meets the horizon smoothly.
      ahead = z < 64 ? z : 64 + 105 * (1 - Math.exp((64 - z) / 105)),
      x = 400 + 310 * (bend(s + ahead) - bend(s)) * (1 - d);
    return { x, y: 177 + 231 * d, d };
  };
  for (let y = 190; y <= 480; y += 2) {
    let d = (y - 177) / 231,
      z = 26 / d - 26,
      { x } = project(z),
      stripe = Math.floor((s + z) / 12) % 2,
      w = 347 * d;
    rect(
      0,
      y,
      800,
      2,
      (stripe
        ? ["#89915e", "#9e994a", "#c56843", "#754853"]
        : ["#9ca46a", "#aba751", "#d67849", "#81565e"])[leg],
    );
    rect(x - w - 22 * d, y, 2 * w + 44 * d, 2, stripe ? paper : pink);
    rect(x - w, y, 2 * w, 2, stripe ? "#4b4657" : "#514c5e");
    for (let sign of [-1, 1]) {
      rect(x + sign * (w - 10 * d), y, d * 4, 2, paper);
      if (stripe) rect(x + (sign * w) / 3, y, d * 5, 2, gold);
    }
  }
  // Headlamps at dusk, with the road furniture still visible in silhouette.
  if (dusk) {
    g.save();
    g.globalAlpha = dusk;
    const shade = g.createLinearGradient(0, 132, 0, 191);
    shade.addColorStop(0, "#20184c00");
    shade.addColorStop(1, "#20184c76");
    rect(0, 132, 800, 348, shade);
    for (let side of [-1, 1]) {
      const x = 400 + 231 * q.car + side * 39,
        top = project(62);
      path(
        [
          [x - 10, 389],
          [top.x + q.car * 65 - 90, top.y],
          [top.x + q.car * 65 + 90, top.y],
          [x + 10, 389],
        ],
        "#ffe9a32c",
      );
    }
    g.restore();
  }
  // Paint by distance so distant animals never stand on top of near trees.
  const scenery = [];
  for (let i = 18; i >= 0; i--) {
    let z = i * 20 - (s % 20);
    if (z < -8) continue;
    scenery.push([
      z,
      () => {
        const { x, y, d } = project(z);
        for (let side of [-1, 1]) {
          let u = x + side * 400 * d;
          sprC("highway", "prop_reflector", u, y - 32 * d, 32 * d, 64 * d);
          if ((i + Math.floor(s / 20)) % 3 === 0) {
            if (!leg) {
              sprC(
                "highway",
                "prop_streetlight",
                u - side * 24 * d,
                y - 88 * d,
                64 * d,
                176 * d,
                0,
                side > 0,
              );
              continue;
            }
            if (leg === 2) {
              sprC("highway", "prop_rock", u, y - 32 * d, 112 * d, 64 * d);
              continue;
            }
            sprC(
              "highway",
              dusk > 0.65 ? "prop_tree_dusk" : "prop_tree_day",
              u,
              y - 96 * d,
              128 * d,
              192 * d,
            );
          }
        }
      },
    ]);
  }
  for (const gate of q.gates) {
    const dz = gate.z - s;
    if (dz < 0 || dz > 330) continue;
    scenery.push([
      dz,
      () => {
        const { x, y, d } = project(dz),
          u = x + gate.lane * 231 * d;
        sprC("highway", "slalom_gate", u, y - 56 * d, 224 * d, 128 * d);
      },
    ]);
  }
  for (const o of q.items) {
    const dz = o.z - s;
    if (dz < -5 || dz > 330 || o.passed) continue;
    scenery.push([
      dz,
      () => {
        let { x, y, d } = project(dz);
        x += lane(o, q) * 231 * d;
        if (o.kind === "fuel" || o.kind === "pizza") {
          sprC("highway", "pickup_aura", x, y - 21 * d, 80 * d, 80 * d);
          tile(
            o.kind === "pizza" ? T.pizza : T.suitcase2,
            x - 30 * d,
            y - 51 * d,
            g,
            d * 1.9,
          );
        } else
          actor(
            o.kind === "roo" ? "kangaroo" : "goat",
            x,
            y -
              (o.kind === "roo"
                ? Math.abs(Math.sin(q.clock / 10 + o.phase)) * 5 * d
                : 0),
            o.lane > 0 ? 1 : 2,
            true,
            d * 2.4,
            Math.floor(o.phase * 10),
          );
      },
    ]);
  }
  for (const [, paint] of scenery.sort((a, b) => b[0] - a[0])) paint();
  g.save();
  g.translate(round(400 + q.car * 231), 408);
  g.rotate(q.lean * 0.055);
  if (q.slipstream) {
    sprC("highway", "slipstream_shield", 0, -36, 192, 192, now / 20);
  }
  if (!q.slipstream && q.inv && now % 6 < 3) g.globalAlpha = 0.5;
  sprC("highway", "car_shadow", 0, 0);
  if (q.speed > 1.3) {
    const flame = "turbo_flame_" + (Math.floor(now / 3) % 6);
    for (let x of [-34, 34]) spr("highway", flame, x - 16, -12);
  }
  spr("highway", q.braking ? "car_brake" : "car_normal", -72, -96);
  mid(q.lead.slice(0, 3).toUpperCase(), 0, -34, ink, 11);
  g.restore();
  box(16, 14, 768, 55);
  mid(legs[leg], 68, 41, gold, 16);
  barSlice("bar_track_dark", 120, 35, 415, 12);
  barSlice("bar_fill_mint", 120, 35, (415 * q.distance) / finish, 12);
  for (let i = 1; i < legs.length; i++)
    sprC("ui_hud", "bar_divider", 120 + (415 * i) / legs.length, 41);
  // Give the driver an early read on double hazards, even around bends.
  const danger = q.items.find(
    (o) =>
      !o.passed && o.z > s && o.z - s < 96 && ["roo", "goat"].includes(o.kind),
  );
  if (danger) {
    for (let lane = -1; lane <= 1; lane++) {
      const blocked = q.items.some((o) => o.z === danger.z && o.lane === lane);
      sprC("ui_hud", blocked ? "lane_pip_danger" : "lane_pip_safe", 369 + lane * 31 + 31, 79, 28, 14);
    }
  }
  text(round((q.distance / finish) * 300) + " km", 554, 41, paper, 18);
  mid(String(q.hp), 711, 41, pink, 21);
  sprC("ui_hud", "heart_full", 740, 41, 20, 20);
  box(20, 420, 224, 42);
  text("TURBO", 33, 441, gold, 14);
  barSlice("bar_track_dark", 96, 435, 130, 12);
  barSlice("bar_fill_mint", 96, 435, (130 * q.fuel) / 100, 12);
  box(560, 420, 220, 42);
  if (q.slipstream)
    mid(
      "Shield   " + (q.slipstream / 60).toFixed(1) + " s",
      670,
      441,
      mint,
      17,
    );
  else {
    text("GATES", 578, 441, paper, 15);
    for (let i = 0; i < 3; i++)
      sprC("ui_hud", i < q.rings ? "gate_ring_on" : "gate_ring_off", 675 + i * 34, 441, 28, 28);
  }
  if (q.toast) label(q.msg, 400, 112, mint);
}
