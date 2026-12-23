// Cycle the three painted title backdrops from assets/party-street/sheets/.
let titleStart = 0;
const titleBackdrops = [
  ["backdrop_cuenca", 10],
  ["backdrop_airport", 42],
  ["backdrop_outback", 42],
];
function drawTitleBackdrop([id, sy]) {
  // Frame 400x190 at exact 2x (800x380) so the foreground sits cleanly along the cobblestone curb.
  g.drawImage(art[id], 0, sy, 400, 190, 0, 0, W, 380);
}
function titleScene() {
  const elapsed = now - titleStart,
    period = 480,
    index = Math.floor(elapsed / period) % titleBackdrops.length;
  drawTitleBackdrop(titleBackdrops[index]);
  const t = clamp(((elapsed % period) - 390) / 90, 0, 1);
  if (t > 0) {
    g.save();
    g.globalAlpha = t * t * (3 - 2 * t);
    drawTitleBackdrop(titleBackdrops[(index + 1) % titleBackdrops.length]);
    g.restore();
  }
  // Cobblestone curb & walkway (y=380..428) + dark controls footer (y=428..480)
  g.drawImage(art.title_terrace, 0, 0, 400, 24, 0, 380, W, 48);
  rect(0, 424, W, 56, "#17142e");
  for (const [i, n] of ["gianni", "dylan", "mary", "missy"].entries()) {
    const x = 428 + i * 88,
      y = 404 + (i % 2) * 6;
    actor(n, x, y, 0, true, 2, i * 11);
  }
  logo(178, 26);
}
