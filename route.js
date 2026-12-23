() => {
  // Follow all objectives using the same directional/action input as the player.
  let results = [],
    lines = 0,
    sequence = [];
  function tick(held = {}, tap = {}) {
    for (let k of "udlrabcp") keys[k] = !!held[k];
    Object.assign(pressed, tap);
    update();
  }
  tick({}, { a: true });
  while (mode === "intro") tick();
  while (mode !== "end") {
    let id = cue;
    sequence.push(cue);
    draw();
    if (mode === "talk") {
      lines++;
      for (let j = 0; j < 8; j++) tick();
      tick({}, { a: true });
      if (cue === id) tick({}, { a: true });
      while (knockBeat) tick();
      continue;
    }
    if (mode === "movie") {
      if (video.hidden || cue !== 64 || sequence.at(-2) !== 62)
        throw Error("film placement");
      tick();
      for (let i = 0; i <= FILM_HOLD; i++) tick({ a: true });
      continue;
    }
    if (mode !== "brief") throw Error("unexpected scene " + mode + " " + cue);
    tick({}, { a: true });
    if (mode !== "brief") throw Error("accidental start");
    for (let i = 0; i < 25; i++) tick();
    for (let i = 0; i < 38; i++) tick({ a: true });
    let ticks = 0,
      stuck = 0,
      path = [],
      lastGoal,
      prev;
    function route(h, p) {
      let tile = ({ x, y }) => (y >> 5) * map.w + (x >> 5);
      let first = tile(h),
        queue = [first],
        back = { [first]: -1 },
        last = first,
        min = Infinity;
      for (let i = 0; i < queue.length; i++) {
        let a = queue[i],
          r = dist(point(a % map.w, Math.floor(a / map.w)), p);
        if (r < min) {
          min = r;
          last = a;
        }
        if (a === tile(p)) break;
        for (let b of [a - 1, a + 1, a - map.w, a + map.w])
          if (
            map.block[b] === 0 &&
            back[b] === undefined &&
            Math.abs((a % map.w) - (b % map.w)) <= 1
          ) {
            back[b] = a;
            queue.push(b);
          }
      }
      let steps = [];
      while (last !== first) {
        steps.unshift(point(last % map.w, Math.floor(last / map.w)));
        last = back[last];
      }
      return steps;
    }
    while (mode === "game" && cue === id && ticks++ < 25000) {
      let q = state,
        h = q.hero,
        p = q.total ? q.items.find((p) => !p.taken) || q.exit : goal(q),
        tap = {},
        k = { a: true };
      if (id === 366 && q.hazardTime > 125 && Math.abs(h.y - 496) < 32)
        tap.b = true;
      if (id === 24) {
        p = q.items[0];
        if (q.phase)
          tap.a =
            Math.abs((q.cursor || 0) - [0.62, 0.28, 0.76, 0.45][q.phase - 1]) <
            0.08;
      }
      if (q.stripe) {
        const { vertical: v, band: b } = q.stripe;
        p = v
          ? { x: 160 + (512 * (b + 0.5)) / 3, y: h.y }
          : { x: h.x, y: 256 + 96 * (b + 0.5) };
      }
      if (id === 186) {
        tap.a = true;
        if (
          q.blades.some((b) => dist(h, { x: b.x, y: b.y * 32 + 16 }) < 39) ||
          q.traps.some(
            (t) => (q.hazardTime + t.delay) % 145 > 92 && dist(t, h) < 32,
          ) ||
          (q.lasers || []).some(
            (l) =>
              q.hazardTime % 240 > 145 &&
              Math.abs(h.x - l.x) < 24 &&
              h.y > l.y0 &&
              h.y < l.y1,
          )
        )
          tap.b = !q.freeze;
      }
      if (id === 146 && !q.foes.length) tap.a = true;
      if (id === 290) {
        tap.a = true;
        p = airportV2Goal(q);
        if (q.returnMode) {
          k.b = true;
          const belt = v2Belts.find((b) => h.x > b.x0 * 32);
          if (belt && h.y > 18 * 32 && h.y < 26 * 32)
            p = point(belt.x0 - 1, belt.y0);
          if (q.carts.some((c) => !c.warn && h.x - c.x < 70 && h.x > c.x))
            tap.b = true;
        }
      }
      if (id === 349) {
        const o = q.items.find(
          (o) => o.z > q.distance && !["fuel", "pizza"].includes(o.kind),
        );
        k.a = false;
        if (o) {
          let aim = [-1, 0, 1].find((a) =>
            q.items.filter((j) => j.z === o.z).every((j) => j.lane !== a),
          );
          k.l = q.car > aim + 0.1;
          k.r = q.car < aim - 0.1;
        }
      }
      if (
        id !== 349 &&
        id !== 24 &&
        (q.foes.some((e) => e.tell === 1 && dist(e, h) < 80) ||
          q.shots.some(
            (s) => s.kind === "wave" && Math.abs(dist(s, h) - s.r) < 17,
          ))
      )
        tap.b = true;
      if (p) {
        if (ticks % 14 === 0 || p !== lastGoal || !path.length) {
          path = route(h, p);
          lastGoal = p;
        }
        while (path[0] && dist(h, path[0]) < 4) path.shift();
        let t = path[0] || p;
        k.l = t.x < h.x - 2;
        k.r = t.x > h.x + 2;
        k.u = t.y < h.y - 2;
        k.d = t.y > h.y + 2;
      }

      if (prev && dist(h, prev) < 0.1 && !q.finished && id !== 349) stuck++;
      else stuck = 0;
      if (stuck > 2000) throw Error("stuck at " + cue);
      prev = { ...h };
      tick(k, tap);
      if (ticks % 240 === 0) draw();
    }
    if (mode !== "talk")
      throw Error(
        "challenge " +
          id +
          " " +
          mode +
          " stage " +
          state.stage +
          " at " +
          ticks +
          " ticks",
      );
    results.push([id, Math.round(ticks / 60), state.damage]);
  }
  draw();
  if (
    lines !== 385 ||
    sequence.join() !== events.slice(0, -1).join() ||
    !save.done ||
    save.cue !== 0
  )
    throw Error("ending");
  return results;
};
