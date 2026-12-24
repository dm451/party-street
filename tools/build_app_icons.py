# /// script
# dependencies = ["pillow"]
# ///
"""Turn the McMartin sandwich icon into the Mac and Windows app icons.

Usage: uv run tools/build_app_icons.py   (writes desktop/icon.icns and desktop/icon.ico)
"""

from PIL import Image, ImageColor, ImageDraw

art = Image.open("assets/party-street/sheets/icon.png").convert("RGBA")
x0, y0, x1, y1 = art.getbbox()
x0, y0 = (x0 + x1) // 2 - 24, (y0 + y1) // 2 - 24
art = art.crop((x0, y0, x0 + 48, y0 + 48))  # the sandwich, centred in 48x48
nearest, box = Image.Resampling.NEAREST, Image.Resampling.BOX

# macOS puts icons that aren't rounded squares on a grey plate, so bring our own:
# an 824px tile inside a 1024px canvas, with every art pixel exactly 14px.
mac = Image.new("RGBA", (1024, 1024))
mask = Image.new("L", (4096, 4096))
ImageDraw.Draw(mask).rounded_rectangle((400, 400, 3695, 3695), 740, fill=255)
mask = mask.resize((1024, 1024), box)
tile = Image.new("RGBA", (1024, 1024))
sky = [ImageColor.getrgb(c) for c in ("#3b2a5c", "#7d2f55", "#c94a63", "#f0835a", "#f8b765", "#fbdc8c")]
for y in range(1024):  # a smooth sunset, in the title sky's colours
    at = min(1, max(0, (y - 100) / 823)) * (len(sky) - 1)
    i = min(int(at), len(sky) - 2)
    colour = tuple(round(a + (b - a) * (at - i)) for a, b in zip(sky[i], sky[i + 1]))
    tile.paste(colour, (0, y, 1024, y + 1))
mac.paste(tile, (0, 0), mask)
big = art.resize((48 * 14, 48 * 14), nearest)
mac.alpha_composite(big, ((1024 - big.width) // 2, (1024 - big.height) // 2))
mac.save("desktop/icon.icns")

# Windows shows the bare sandwich. Whole-number scales keep the pixels square.
def fit(size):
    scale = size // 48
    im = art.resize((48 * scale,) * 2, nearest) if scale else art.resize((size, size), box)
    out = Image.new("RGBA", (size, size))
    out.alpha_composite(im, ((size - im.width) // 2,) * 2)
    return out

sizes = [256, 128, 96, 64, 48, 32, 24, 16]
first, *rest = map(fit, sizes)
first.save("desktop/icon.ico", sizes=[(s, s) for s in sizes], append_images=rest)
