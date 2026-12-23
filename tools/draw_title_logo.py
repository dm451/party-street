# /// script
# dependencies = ["pillow"]
# ///
"""Draw the PARTY STREET logo at the game's native pixel size (shown at 2x).

Run from the repo root: uv run tools/draw_title_logo.py
Each sign is drawn flat, then tilted by moving whole columns one pixel at a
time. The steps fall in the gaps between letters, so no letter is distorted.
"""

from pathlib import Path
from PIL import Image, ImageDraw

INK, CREAM = "#17142e", "#fff3d5"
RED = ("#bb3340", "#d6535a", "#8c2239")  # face, lit top edge, shaded bottom edge
TEAL = ("#146e66", "#1f8f80", "#0f534f")
W, H, T, GAP = 14, 18, 4, 4  # letter width, height, stroke; space between letters
PITCH = W + GAP

# Filled boxes: x0, y0, x1, y1.
LETTERS = {
    "P": [(0, 0, 3, 17), (0, 0, 12, 3), (10, 1, 13, 9), (0, 7, 12, 10)],
    "A": [(0, 1, 3, 17), (1, 0, 12, 3), (10, 1, 13, 17), (0, 9, 13, 12)],
    "R": [(0, 0, 3, 17), (0, 0, 12, 3), (10, 1, 13, 8), (0, 7, 12, 10),
          (5, 10, 8, 11), (6, 11, 10, 12), (7, 12, 11, 13), (8, 13, 12, 14), (9, 14, 13, 17)],
    "T": [(0, 0, 13, 3), (5, 0, 8, 17)],
    "Y": [(0, 0, 3, 5), (10, 0, 13, 5), (1, 5, 5, 8), (8, 5, 12, 8), (3, 7, 10, 10), (5, 8, 8, 17)],
    "S": [(1, 0, 13, 3), (0, 1, 3, 9), (1, 7, 12, 10), (10, 8, 13, 16), (0, 14, 12, 17)],
    "E": [(0, 0, 3, 17), (0, 0, 13, 3), (0, 7, 11, 10), (0, 14, 13, 17)],
}


def sign(word, colors, pad=17, rise=1):
    face, lit, dark = colors
    text_w = len(word) * PITCH - GAP
    w, h = text_w + 2 * pad, H + 20
    flat = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(flat)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 4, INK)
    d.rounded_rectangle((2, 2, w - 3, h - 3), 3, CREAM)
    d.rounded_rectangle((4, 4, w - 5, h - 5), 2, face)
    d.line((6, 4, w - 7, 4), lit)
    d.line((6, h - 5, w - 7, h - 5), dark)
    for x in (8, w - 10):  # screws
        d.rectangle((x, h // 2 - 1, x + 1, h // 2), CREAM)
        d.line((x, h // 2 + 1, x + 1, h // 2 + 1), dark)
    mask = Image.new("1", (w, h))
    m = ImageDraw.Draw(mask)
    for i, ch in enumerate(word):
        for x0, y0, x1, y1 in LETTERS[ch]:
            ox = pad + i * PITCH
            m.rectangle((ox + x0, 10 + y0, ox + x1, 10 + y1), 1)
    flat.paste(dark, (1, 1), mask)  # a one-pixel drop shadow lifts the letters
    flat.paste(CREAM, (0, 0), mask)
    # Tilt: one pixel per letter, stepping mid-gap.
    steps = lambda x: (x - pad + GAP // 2) // PITCH
    lo, hi = steps(0), steps(w - 1)
    out = Image.new("RGBA", (w, h + hi - lo))
    for x in range(w):
        k = hi - steps(x) if rise > 0 else steps(x) - lo
        out.paste(flat.crop((x, 0, x + 1, h)), (x, k))
    return out


def draw():
    party, street = sign("PARTY", RED), sign("STREET", TEAL, rise=-1)
    top = 33  # Dylan's spacing: the green sign overlaps the red one, just clear of its letters
    logo = Image.new("RGBA", (street.width, top + street.height))
    logo.alpha_composite(party, (10, 0))
    logo.alpha_composite(street, (0, top))
    return logo.crop(logo.getbbox())


if __name__ == "__main__":
    logo = draw()
    for path in ("assets/party-street/sheets/title_logo.png", "site/img/logo.png"):
        logo.save(Path(path))
    print("title_logo.png", logo.size)
