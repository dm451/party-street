// Original lettering for the 800 x 480 title canvas. Draw at 2x pixel scale.
function titleMark(id) {
  const surface = document.createElement("canvas");
  surface.width = 180;
  surface.height = 92;
  const c = surface.getContext("2d"),
    dark = "#211732",
    cream = "#fff5d5",
    yellow = "#ffd34b",
    red = "#fc4750";
  const alphabet = {
    P: [30, 17, 17, 30, 16, 16, 16],
    A: [14, 17, 17, 31, 17, 17, 17],
    R: [30, 17, 17, 30, 20, 18, 17],
    T: [31, 4, 4, 4, 4, 4, 4],
    Y: [17, 17, 10, 4, 4, 4, 4],
    S: [15, 16, 16, 14, 1, 1, 30],
    E: [31, 16, 16, 30, 16, 16, 31],
  };
  function box(x, y, w, h, color, r = 0) {
    c.fillStyle = color;
    c.beginPath();
    c.roundRect(x, y, w, h, r);
    c.fill();
  }
  function gradient(y, h, ...colors) {
    let f = c.createLinearGradient(0, y, 0, y + h);
    colors.forEach((v, i) => f.addColorStop(i / (colors.length - 1), v));
    return f;
  }
  function shape(path, color, width = 0) {
    const p = new Path2D(path);
    if (width) {
      c.strokeStyle = color;
      c.lineWidth = width;
      c.stroke(p);
    } else {
      c.fillStyle = color;
      c.fill(p);
    }
  }
  function sparkle(x, y, n, color) {
    for (let i = -n; i <= n; i++) {
      const d = Math.floor(n / (Math.abs(i) + 1)) - (i ? 1 : 0);
      box(x - d, y + i, 2 * d + 1, 1, color);
    }
  }
  function pose(x, y, degrees, draw) {
    c.save();
    c.translate(x, y);
    c.rotate((degrees * Math.PI) / 180);
    draw();
    c.restore();
  }
  function word(
    s,
    y,
    w,
    h,
    color,
    b = 0,
    weight = 1,
    spacing = 1,
    rounding = 0,
  ) {
    const dx = w / (s.length * (5 + spacing) - spacing + weight - 1),
      dy = h / 7;
    [...s].forEach((ch, k) =>
      alphabet[ch].forEach((bits, i) => {
        for (let j = 0; j < 5; j++)
          if (bits & (16 >> j))
            box(
              -w / 2 + (k * (5 + spacing) + j) * dx - b,
              y + i * dy - b,
              dx * weight + 2 * b + 0.2,
              dy + 2 * b + 0.2,
              color,
              rounding,
            );
      }),
    );
  }
  if (id === 1) {
    // Bouncing individually inked candy letters.
    pose(89, 31, -4, () => {
      for (const [dy, b, col] of [
        [4, 4, dark],
        [1, 4, dark],
        [3, 2, "#a52f53"],
        [0, 1.6, cream],
        [0, 0, null],
      ])
        Array.from("PARTY").forEach((ch, i) =>
          pose(
            (i - 2) * 28,
            [2, -2, -4, -2, 2][i] + dy,
            [-10, -4, 2, 5, 11][i],
            () => {
              word(
                ch,
                -15,
                26,
                31,
                col ||
                  ["#ff6265", "#ffbc35", "#44d8bb", "#63baff", "#ff73a0"][i],
                b,
                1.55,
                1,
                1,
              );
            },
          ),
        );
      for (const [y, b, color] of [
        [25, 4, dark],
        [21, 4, dark],
        [24, 2, "#66519c"],
        [21, 0, cream],
      ])
        word("STREET", y, 131, 21, color, b, 1.5, 1.6);
    });
    sparkle(16, 54, 5, yellow);
    sparkle(161, 13, 6, cream);
    sparkle(150, 78, 4, yellow);
  }
  if (id === 2) {
    function sign(x, y, angle, s, w, fill) {
      pose(x, y, angle, () => {
        box(-w / 2 - 3, -20, w + 6, 42, dark, 6);
        box(-w / 2, -18, w, 36, cream, 4);
        box(-w / 2 + 2, -16, w - 4, 32, fill, 3);
        for (let i of [-1, 1]) box(i * (w / 2 - 7) - 1.5, -1, 3, 3, cream, 1);
        word(s, -11, w - 30, 22, cream, 0, 1.28, 1.55);
      });
    }
    sign(84, 28, -5, "PARTY", 132, "#bd3649");
    sign(92, 62, 3, "STREET", 152, "#087366");
    sparkle(160, 24, 6, yellow);
    sparkle(10, 38, 4, cream);
  }
  if (id === 3) {
    // Hand-lettered connected brush script and underline.
    c.lineCap = c.lineJoin = "round";
    pose(89, 34, -7, () => {
      const strokes =
        "M-65 -6 C-70 -24 -18 -31 -28 -10 Q-32 0 -51 0 M-47 -17 L-61 15 M-15 -5 C-25 -14 -38 16 -27 13 Q-21 12 -13 -5 Q-24 25 -3 5 L4 -6 Q2 -1 14 -5 Q6 1 10 5 M30 -17 L17 9 Q15 17 32 5 M17 -7 L40 -7 M45 -4 Q32 19 46 11 L59 -4 C52 13 46 28 42 25 C35 25 51 13 67 9";
      for (let [dy, b, color] of [
        [3, 13, dark],
        [0, 12, dark],
        [2, 9, "#b73442"],
        [0, 7, gradient(-21, 36, cream, yellow, "#ff9435")],
      ]) {
        pose(0, dy, 0, () => shape(strokes, color, b));
      }
      for (let [b, color] of [
        [8, dark],
        [4, "#ff7251"],
      ])
        shape("M-66 24 Q-16 14 25 21", color, b);
    });
    pose(79, 71, -4, () => {
      for (let [y, b, color] of [
        [-5, 4, dark],
        [-8, 3, dark],
        [-8, 0, cream],
      ])
        word("STREET", y, 108, 16, color, b, 1.45, 2);
    });
    sparkle(165, 14, 6, cream);
    sparkle(14, 62, 4, yellow);
  }
  if (id === 4) {
    pose(90, 44, -5, () => {
      c.transform(1, 0, -0.32, 1, 0, 0);
      for (let i = 0; i < 3; i++)
        box(-85 + i * 6, -27 + i * 8, 42, 4, ["#fff4c9", "#ffad41", red][i]);
      for (let [s, y, w, f] of [
        ["PARTY", -31, 116, gradient(-31, 29, cream, "#ffdf56", "#ff772b")],
        ["STREET", 3, 142, null],
      ]) {
        for (let [dy, b, col] of [
          [5, 4, dark],
          [0, 4, dark],
          [3, 2, "#a32158"],
          [0, 1, dark],
          [
            0,
            0,
            s === "PARTY"
              ? f
              : gradient(3, 26, "#a3faff", "#ffffff", "#5595d5", "#bffcff"),
          ],
        ])
          word(s, y + dy, w, 26, col, b, 1.7, 1.65);
      }
      box(-73, 37, 146, 2, red);
    });
  }
  if (id === 5) {
    // Slab serifs and jewel-set brass trim.
    c.lineJoin = "round";
    c.lineCap = "round";
    pose(89, 43, 0, () => {
      const face =
        "M-63 -28 V0 M-68 -29 H-55 Q-38 -29 -45 -18 Q-48 -14 -61 -14 M-69 0 H-55 M-43 0 H-34 M-39 0 L-28 -30 L-17 0 M-23 0 H-12 M-34 -10 H-21 M-8 0 H2 M-3 0 V-29 M-9 -29 H4 C20 -29 18 -14 -2 -14 Q7 -15 11 -5 Q14 2 19 0 M20 -23 V-29 H42 V-23 M31 -29 V0 M25 0 H37 M45 -29 H54 M62 -29 H71 M49 -29 L58 -13 L68 -29 M58 -13 V0 M52 0 H64";
      for (let [dy, b, col] of [
        [3, 10, dark],
        [0, 10, dark],
        [2, 6, "#aa5524"],
        [0, 4, gradient(-30, 32, cream, yellow, cream)],
      ])
        pose(0, dy, 0, () => shape(face, col, b));
      for (let [b, col] of [
        [5, dark],
        [1, "#b47745"],
        [0, cream],
      ])
        word("STREET", 12, 114, 18, col, b, 1.15, 2.5);
      for (let x of [-71, 71])
        pose(x, 21, 0, () => {
          shape("M0 -10 L7 0 L0 10 L-7 0Z", dark, 5);
          shape("M0 -10 L7 0 L0 10 L-7 0Z", yellow);
          shape("M0 -7 L4 0 L0 7 L-4 0Z", "#18aaac");
          sparkle(-1, -2, 2, cream);
        });
      shape("M-54 38 H54", dark, 5);
      shape("M-54 38 H54", yellow, 1);
      sparkle(0, 38, 5, cream);
    });
  }
  if (id === 6) {
    pose(89, 46, 0, () => {
      for (let [dy, b, col] of [
        [3, 4, dark],
        [0, 3, dark],
        [0, 1, "#ffac39"],
        [0, 0, "#b42748"],
      ])
        box(-78 - b, -32 - b + dy, 156 + 2 * b, 64 + 2 * b, col, 10);
      box(-72, -26, 144, 52, dark, 6);
      for (let i = -8; i <= 8; i++)
        for (let side of [-1, 1])
          box(i * 8 - 1.5, side * 29 - 1.5, 3, 3, cream, 1);
      for (let i = -3; i <= 3; i++)
        for (let side of [-1, 1])
          box(side * 75 - 1.5, i * 7 - 1.5, 3, 3, cream, 1);
      for (let [s, y, w, col] of [
        ["PARTY", -22, 106, yellow],
        ["STREET", 3, 126, cream],
      ]) {
        word(s, y + 2, w, 19, "#c73547", 0, 1.45, 1.7);
        word(s, y, w, 19, col, 0, 1.45, 1.7);
      }
      for (let x of [-62, 62]) sparkle(x, -12, 5, "#ff657e");
    });
  }
  g.drawImage(surface, 0, 0, 360, 184);
}
