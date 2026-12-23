# /// script
# dependencies = ["pillow", "fonttools"]
# ///
"""Draw the Hunny editor's message font and window skin from our own font.

The game player draws its own UI; these two images only serve the editor's preview.
"""

import json
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

out = Path("game/images")
ttf = "site/fonts/PartyStreet.ttf"
chars = json.loads(Path("game/project.json").read_text())["font"]["chars"]

# 16 white glyphs per row, in cells the size the old sheet used.
W, H = Image.open(out / "font.png").size
rows = -(-len(chars) // 16)
cw, ch = W // 16, H // rows
known = TTFont(ttf).getBestCmap()
plain = str.maketrans("‘’“”—–éèàáíóúñüöäçÉ¿¡°", "''\"\"--eeaaiounuoacE?!o")
size = next(s for s in range(40, 6, -1) if (f := ImageFont.truetype(ttf, s)) and sum(f.getmetrics()) <= ch
            and max(f.getbbox(c)[2] for c in chars if ord(c) in known) <= cw)
font = ImageFont.truetype(ttf, size)
sheet = Image.new("RGBA", (W, H))
draw = ImageDraw.Draw(sheet)
draw.fontmode = "1"
for i, c in enumerate(chars):
    if c == "…":
        for n in range(3):
            draw.rectangle((i % 16 * cw + 2 + n * 9, i // 16 * ch + ch - 10, i % 16 * cw + 5 + n * 9, i // 16 * ch + ch - 7), "white")
        continue
    g = c if ord(c) in known else c.translate(plain)
    if ord(g) not in known:
        print("no glyph for", c)
        continue
    draw.text((i % 16 * cw, i // 16 * ch), g, "white", font)
sheet.save(out / "font.png")
print("font", size, "cells", cw, ch)

# Background, tint, frame with scroll arrows, cursor, "more" arrow, text colours.
ink, cream, gold = "#17142a", "#f5ead0", "#ffc95c"
skin = Image.new("RGBA", (192, 192))
d = ImageDraw.Draw(skin)
d.rectangle((0, 0, 95, 95), ink)
d.rectangle((98, 2, 189, 93), outline=cream, width=4)
for x, y, dx, dy in ((144, 30, 0, -1), (144, 66, 0, 1), (126, 48, -1, 0), (162, 48, 1, 0)):
    d.polygon([(x + 7 * dx, y + 7 * dy), (x + 7 * dy, y + 7 * dx), (x - 7 * dy, y - 7 * dx)], gold)
d.rectangle((98, 98, 141, 141), "#ffffff40", gold, 2)
for i in range(4):
    x, y = 156 + i % 2 * 24, 106 + i // 2 * 24 + i % 2 * 2
    d.polygon([(x - 7, y), (x + 7, y), (x, y + 8)], gold)
palette = [cream, "#62b6e8", "#ef6b5b", "#7ccf6d", "#8ad9d2", "#b79cf0", gold, "#a8a4b8"]
for i in range(32):
    x, y = 96 + i % 8 * 12, 144 + i // 8 * 12
    d.rectangle((x, y, x + 11, y + 11), palette[i % 8] if i != 15 else ink)
skin.save(out / "window.png")
