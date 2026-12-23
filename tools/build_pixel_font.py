# /// script
# dependencies = ["pillow"]
# ///
"""Build assets/party-street/sheets/font_pixel.png (96x144, 12x12 cells) from
PixelLab's crisp12.png bitmap font plus matching 1px-stroke extra glyphs
(&, É, é, ×, —, •, ←, ↑, →, ↓, ★, ♥, <, >, #, ~), and record exact proportional
glyph bounds in assets/party-street/manifest.json.
"""

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch/pl_fonts/crisp12.png")
PACK = ROOT / "assets" / "party-street"
SHEETS = PACK / "sheets"

BASE_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,!?:;'\"-+()0123456789/%*=_$"
EXTRA_CHARS = "&Éé×—•←↑→↓★♥<>#~"
ALL_CHARS = BASE_CHARS + EXTRA_CHARS

# Crisp 1px-stroke 12x12 pixel patterns matching crisp12.png baseline (y=2..9)
EXTRA_PATTERNS = {
    "&": [
        "............",
        "............",
        "...XXX......",
        "..X...X.....",
        "...XXX......",
        "..X..X..X...",
        ".X....XX....",
        ".X....XX....",
        "..XXXX..X...",
        "............",
        "............",
        "............",
    ],
    "É": [
        ".....XX.....",
        "....X.......",
        "..XXXXX.....",
        "..X.........",
        "..X.........",
        "..XXXX......",
        "..X.........",
        "..X.........",
        "..XXXXX.....",
        "............",
        "............",
        "............",
    ],
    "é": [
        ".....XX.....",
        "....X.......",
        "............",
        "...XXX......",
        "..X...X.....",
        "..XXXXX.....",
        "..X.........",
        "..X...X.....",
        "...XXX......",
        "............",
        "............",
        "............",
    ],
    "×": [
        "............",
        "............",
        "............",
        "..X...X.....",
        "...X.X......",
        "....X.......",
        "...X.X......",
        "..X...X.....",
        "............",
        "............",
        "............",
        "............",
    ],
    "—": [
        "............",
        "............",
        "............",
        "............",
        "............",
        ".XXXXXXXX...",
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
    ],
    "•": [
        "............",
        "............",
        "............",
        "............",
        "....XX......",
        "....XX......",
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
    ],
    "←": [
        "............",
        "............",
        "....X.......",
        "...X........",
        "..X.........",
        ".XXXXXXXX...",
        "..X.........",
        "...X........",
        "....X.......",
        "............",
        "............",
        "............",
    ],
    "↑": [
        "............",
        "............",
        "....X.......",
        "...XXX......",
        "..X.X.X.....",
        "....X.......",
        "....X.......",
        "....X.......",
        "....X.......",
        "............",
        "............",
        "............",
    ],
    "→": [
        "............",
        "............",
        ".....X......",
        "......X.....",
        ".......X....",
        ".XXXXXXXX...",
        ".......X....",
        "......X.....",
        ".....X......",
        "............",
        "............",
        "............",
    ],
    "↓": [
        "............",
        "............",
        "....X.......",
        "....X.......",
        "....X.......",
        "....X.......",
        "..X.X.X.....",
        "...XXX......",
        "....X.......",
        "............",
        "............",
        "............",
    ],
    "★": [
        "............",
        "............",
        "....X.......",
        "....X.......",
        ".XXXXXXX....",
        "..XXXXX.....",
        "...XXX......",
        "..XX.XX.....",
        ".X.....X....",
        "............",
        "............",
        "............",
    ],
    "♥": [
        "............",
        "............",
        "..XX.XX.....",
        ".XXXXXXX....",
        ".XXXXXXX....",
        "..XXXXX.....",
        "...XXX......",
        "....X.......",
        "............",
        "............",
        "............",
        "............",
    ],
    "<": [
        "............",
        "............",
        ".....X......",
        "....X.......",
        "...X........",
        "..X.........",
        "...X........",
        "....X.......",
        ".....X......",
        "............",
        "............",
        "............",
    ],
    ">": [
        "............",
        "............",
        "..X.........",
        "...X........",
        "....X.......",
        ".....X......",
        "....X.......",
        "...X........",
        "..X.........",
        "............",
        "............",
        "............",
    ],
    "#": [
        "............",
        "............",
        "...X..X.....",
        ".XXXXXXXX...",
        "...X..X.....",
        "...X..X.....",
        ".XXXXXXXX...",
        "...X..X.....",
        "............",
        "............",
        "............",
        "............",
    ],
    "~": [
        "............",
        "............",
        "............",
        "............",
        "..XX...X....",
        ".X..X.X.....",
        ".....X......",
        "............",
        "............",
        "............",
        "............",
        "............",
    ],
}


def main():
    src = Image.open(SRC).convert("RGBA")
    assert src.size == (96, 120)
    out = Image.new("RGBA", (96, 144), (0, 0, 0, 0))

    # Convert crisp12.png dark glyph pixels -> pure white opaque pixels
    spx = src.load()
    opx = out.load()
    for y in range(120):
        for x in range(96):
            r, g, b, a = spx[x, y]
            # PixelLab font atlas has dark glyph pixels on transparent or white background
            if a > 128 and (r + g + b) < 380:
                opx[x, y] = (255, 255, 255, 255)

    # Paint extra 16 glyphs on rows 10..11 (indices 80..95)
    for idx, ch in enumerate(EXTRA_CHARS):
        col = (80 + idx) % 8
        row = (80 + idx) // 8
        ox, oy = col * 12, row * 12
        for dy, line in enumerate(EXTRA_PATTERNS[ch]):
            for dx, c in enumerate(line):
                if c == "X":
                    opx[ox + dx, oy + dy] = (255, 255, 255, 255)

    out.save(SHEETS / "font_pixel.png")

    # Compute exact tight proportional horizontal bounds [ox, w] per glyph
    metrics = {}
    for idx, ch in enumerate(ALL_CHARS):
        col = idx % 8
        row = idx // 8
        cx, cy = col * 12, row * 12
        xs = [
            dx
            for dy in range(12)
            for dx in range(12)
            if opx[cx + dx, cy + dy][3] > 0
        ]
        if xs:
            min_x, max_x = min(xs), max(xs)
            metrics[ch] = [idx, min_x, max_x - min_x + 1]
        else:
            metrics[ch] = [idx, 0, 4]

    manifest = json.loads((PACK / "manifest.json").read_text())
    manifest["sheets"]["font_pixel.png"] = {
        "category": "font",
        "width": 96,
        "height": 144,
        "cell": 12,
        "cols": 8,
        "description": "Crisp 12x12 pixel bitmap font atlas (white on transparent; drawn at exact integer 1x/2x/3x scale with proportional kerning).",
    }
    manifest["font"] = {
        "cell": 12,
        "cols": 8,
        "space": 4,
        "gap": 1,
        "glyphs": metrics,
    }
    (PACK / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Wrote font_pixel.png (96x144, {len(metrics)} proportional pixel glyphs)")


if __name__ == "__main__":
    main()
