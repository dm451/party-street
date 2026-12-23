# /// script
# dependencies = ["pillow", "fonttools"]
# ///
"""Make the website's font and art from the game's own sheets.

Run from the repo root: uv run tools/build_site_art.py
Writes site/fonts/PartyStreet.ttf, site/img/cast.png, street.png and bg-*.png.
"""

import json
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image

SHEETS = Path("assets/party-street/sheets")
MANIFEST = json.loads(Path("assets/party-street/manifest.json").read_text())
IMG = Path("site/img")
UNIT = 100  # font units per pixel: 12 pixels to the em, so use sizes in multiples of 12px
BASELINE = 10  # letters stand on rows 2-9 of their 12px cell
# Typographic characters the game normalises before drawing.
ALIASES = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "›": ">"}


def outline(pixels):
    """Trace a set of filled pixels into closed loops, so neighbours never show seams."""
    edges = {}
    for x, y in pixels:
        for gap, a, b in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if gap not in pixels:
                edges.setdefault(a, []).append(b)
    while edges:
        start = at = next(iter(edges))
        heading, loop = None, []
        while True:
            exits = edges[at]
            # Where two pixels touch only at a corner, turn right to stay on the same one.
            right = heading and (at[0] - heading[1], at[1] + heading[0])
            to = right if right in exits else exits[0]
            exits.remove(to)
            if not exits:
                del edges[at]
            step = (to[0] - at[0], to[1] - at[1])
            if step != heading:
                loop.append(at)
            heading, at = step, to
            if at == start:
                break
        yield loop


def build_font():
    font, atlas = MANIFEST["font"], Image.open(SHEETS / "font_pixel.png").convert("RGBA")
    cell, cols = font["cell"], font["cols"]
    glyphs, metrics, cmap = {}, {}, {}

    def add(name, pixels, advance):
        pen = TTGlyphPen(None)
        for loop in outline(pixels):
            points = [(x * UNIT, (BASELINE - y) * UNIT) for x, y in loop]
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()
        glyphs[name], metrics[name] = pen.glyph(), (advance * UNIT, 0)

    add(".notdef", {(x, y) for x in range(5) for y in range(2, 10) if x in (0, 4) or y in (2, 9)}, 6)
    add("space", set(), font["space"])
    cmap[32] = cmap[160] = "space"
    for char, (index, left, width) in font["glyphs"].items():
        ox, oy = index % cols * cell + left, index // cols * cell
        name = f"uni{ord(char):04X}"
        pixels = {(x, y) for x in range(width) for y in range(cell) if atlas.getpixel((ox + x, oy + y))[3]}
        add(name, pixels, width + font["gap"])
        if char == "o":  # not in the game's set, but one credited artist needs it
            dots = min(y for _, y in pixels) - 2
            add("odieresis", pixels | {(1, dots), (width - 2, dots)}, width + font["gap"])
            cmap[ord("ö")] = "odieresis"
        cmap[ord(char)] = name
    for char, same in ALIASES.items():
        cmap[ord(char)] = cmap[ord(same)]

    up, down = BASELINE * UNIT, (cell - BASELINE) * UNIT
    fb = FontBuilder(cell * UNIT, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (w, fb.font["glyf"][n].xMin if glyphs[n].numberOfContours else 0) for n, (w, _) in metrics.items()})
    fb.setupHorizontalHeader(ascent=up, descent=-down)
    fb.setupNameTable({"familyName": "Party Street", "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=up, sTypoDescender=-down, usWinAscent=up, usWinDescent=down)
    fb.setupPost()
    fb.save("site/fonts/PartyStreet.ttf")


def build_cast():
    """The title screen's walk toward the camera: one row per friend, eight steps each."""
    size = 44
    fx = MANIFEST["sheets"]["objects_fx.png"]["regions"]["shadow_actor"]
    shadow = Image.open(SHEETS / "objects_fx.png").convert("RGBA").crop(
        (fx["x"], fx["y"], fx["x"] + fx["w"], fx["y"] + fx["h"])).resize((22, 6), Image.NEAREST)
    out = Image.new("RGBA", (size * 8, size * 4))
    for row, name in enumerate(("gianni", "dylan", "mary", "missy")):
        sheet = Image.open(SHEETS / f"char_{name}.png").convert("RGBA")
        step = lambda i: sheet.crop((size * (i + 1), 0, size * (i + 2), size))
        for i in range(8):
            frame = step(i)
            if name == "missy":  # the game's own fix: swing the right sleeve half a cycle later
                frame.paste(step((i + 4) % 8).crop((27, 21, size, 29)), (27, 21))
            at = (size * i, size * row)
            out.alpha_composite(shadow, (at[0] + 11, at[1] + 33))
            out.alpha_composite(frame, at)
    out.save(IMG / "cast.png")


def build_scenes():
    # The street's last three columns are blank, and it turns solid below row 34.
    Image.open(SHEETS / "title_terrace.png").convert("RGB").crop((0, 0, 397, 34)).save(IMG / "street.png")
    for name in ("cuenca", "airport", "outback"):
        Image.open(SHEETS / f"backdrop_{name}.png").convert("RGB").save(IMG / f"bg-{name}.png", optimize=True)


if __name__ == "__main__":
    build_font()
    build_cast()
    build_scenes()
