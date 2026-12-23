// The crowd in the airport cutscenes.
let travellers = [];
function tooClose(p, other) {
  return Math.abs(p.x - other.x) < 24 && Math.abs(p.y - other.y) < 21;
}
function crowd() {
  const rand = rng(731);
  travellers = [];
  for (let i = 0; i < 256; i++) {
    let p = point(3 + Math.floor(rand() * 94), 5 + Math.floor(rand() * 50));
    if (
      map.block[(p.y >> 5) * 100 + (p.x >> 5)] ||
      dist(p, point(49, 10)) < 300 ||
      travellers.some((other) => tooClose(p, other))
    )
      continue;
    travellers.push({
      ...p,
      n: ["guy", "girl", "guy2", "granny", "attendant", "girl", "guy"][i % 7],
      dir: i % 4,
      tint: Math.floor(rand() * 7),
      phase: i * 13,
    });
  }
}
function drawTravellers() {
  if (!travellers.length) crowd();
  for (let p of travellers)
    if (
      Math.abs(p.x - camera.x - 400) < 451 &&
      Math.abs(p.y - camera.y - 240) < 306
    )
      actor(p.n, p.x, p.y, p.dir, p.walk, 1, p.phase, p.tint);
}
function clockText(frames) {
  const s = Math.ceil(frames / 60);
  return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
}
