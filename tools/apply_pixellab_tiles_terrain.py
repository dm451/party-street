# /// script
# dependencies = ["pillow"]
# ///
"""Pack Batch 14 PixelLab trees, boulder, and seamless terrain textures into tiles_terrain.png at exact 2x pixel density."""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/home/dylan/Documents/Agents/Party Street/attempt-3")
SCRATCH = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch/pl_batch14_terrain")
OUT = ROOT / "assets/party-street/sheets/tiles_terrain.png"

def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def luma(rgb: tuple[int, int, int]) -> float:
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]

def remap_ramp(img: Image.Image, ramp_hex: list[str]) -> Image.Image:
    ramp = [hex_rgb(c) for c in ramp_hex]
    im = img.convert("RGBA")
    px = im.load()
    w, h = im.size
    lums = [luma(px[x, y][:3]) for y in range(h) for x in range(w) if px[x, y][3] > 0]
    lo, hi = min(lums), max(lums)
    span = max(1.0, hi - lo)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()
    n = len(ramp) - 1
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            t = (luma((r, g, b)) - lo) / span
            idx = min(n, max(0, int(round(t * n))))
            opx[x, y] = ramp[idx] + (255,)
    return out

def fit_sprite(img: Image.Image, target_w: int, target_h: int, align_bottom: bool = True) -> Image.Image:
    """Crop tight bbox of native 1x sprite, fit within target_w//2 x target_h//2, then upscale 2x nearest."""
    im = img.convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    tw, th = target_w // 2, target_h // 2
    scale = min(tw / im.width, th / im.height)
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    resized = im.resize((nw, nh), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ox = (tw - nw) // 2
    oy = (th - nh) if align_bottom else (th - nh) // 2
    canvas.paste(resized, (ox, oy), resized)
    return canvas.resize((target_w, target_h), Image.Resampling.NEAREST)

def fit_tree(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Fit tree cleanly so canopy fills top 3x3 tiles (96x96) and trunk fits inside center column (32..64) on bottom rows."""
    im = img.convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    tw, th = target_w // 2, target_h // 2
    # Scale to fit height, then ensure lower trunk rows (y >= 48 in native 1x) fit inside center 16px (x=16..32)
    scale = min(tw / im.width, th / im.height)
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    resized = im.resize((nw, nh), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ox = (tw - nw) // 2
    oy = th - nh
    canvas.paste(resized, (ox, oy), resized)
    # Gently compress any bottom-row (y >= 48) trunk pixels horizontally into center 16px (x=16..32) so 0 pixels clip
    if th > 48:
        lower = canvas.crop((0, 48, tw, th))
        lb = lower.getbbox()
        if lb and (lb[0] < 16 or lb[2] > 32):
            cropped_lower = lower.crop((lb[0], 0, lb[2], th - 48))
            squished = cropped_lower.resize((16, th - 48), Image.Resampling.NEAREST)
            # Clear lower region and paste centered trunk
            canvas.paste(Image.new("RGBA", (tw, th - 48), (0, 0, 0, 0)), (0, 48))
            canvas.paste(squished, (16, 48), squished)
    return canvas.resize((target_w, target_h), Image.Resampling.NEAREST)


def main():
    sheet = Image.open(OUT).convert("RGBA")
    assert sheet.size == (640, 704), f"Unexpected size {sheet.size}"

    # 1) Trees (native 1x -> 2x nearest)
    euc = Image.open(SCRATCH / "tree_eucalyptus.png").convert("RGBA")
    oak = Image.open(SCRATCH / "tree_oak.png").convert("RGBA")
    pine = Image.open(SCRATCH / "tree_pine.png").convert("RGBA")
    # Clean tiny stray pixel at bottom of pine (y >= 74)
    pine = pine.crop((0, 0, pine.width, 74))

    # Tall 3x5 trees (96x160)
    euc_tall = fit_tree(euc, 96, 160)
    oak_tall = fit_tree(oak, 96, 160)
    pine_tall = fit_tree(pine, 96, 160)

    # Short 3x4 trees (96x128) — keep full canopy & compact trunk
    euc_short = fit_tree(euc, 96, 128)
    euc_short_flip = euc_short.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    oak_short = fit_tree(oak, 96, 128)
    oak_short_flip = oak_short.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    def clear_and_paste(img: Image.Image, x: int, y: int, mask_tiles=None):
        w, h = img.size
        # Only paste into occupied tiles if mask_tiles is given, otherwise clear rect and paste
        clear = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sheet.paste(clear, (x, y))
        sheet.paste(img, (x, y), img)

    # Eucalyptus slots: (0,0 96x128), (96,0 96x128), (192,0 96x160), (96,128 96x128)
    clear_and_paste(euc_short, 0, 0)
    clear_and_paste(euc_short_flip, 96, 0)
    clear_and_paste(euc_tall, 192, 0)
    clear_and_paste(euc_short, 96, 128)

    # Oak slots: (320,0 96x128), (416,0 96x160), (320,128 96x128)
    clear_and_paste(oak_short, 320, 0)
    clear_and_paste(oak_tall, 416, 0)
    clear_and_paste(oak_short_flip, 320, 128)

    # Pine slot: (544,0 96x160)
    clear_and_paste(pine_tall, 544, 0)

    # 2) Outback boulder at (128, 672, 64x32)
    boulder = Image.open(SCRATCH / "outback_boulder.png").convert("RGBA")
    boulder_2x = fit_sprite(boulder, 64, 32, align_bottom=True)
    clear_and_paste(boulder_2x, 128, 672)

    # 3) Seamless 2x terrain fills using PixelLab grass organic texture mapped to cohesive palettes
    grass_src = Image.open(SCRATCH / "terrain_grass.png").convert("RGBA")
    g_inner = grass_src.crop((2, 2, 30, 30)).resize((16, 16), Image.Resampling.NEAREST)

    # Lush meadow grass (2x2 at 352, 288) — subtle, readable RPG ground contrast
    grass_tile = remap_ramp(g_inner, ["#3c6e3b", "#488042", "#559148", "#5d9948", "#74ad52"]).resize((32, 32), Image.Resampling.NEAREST)
    for dy in (0, 32):
        for dx in (0, 32):
            sheet.paste(grass_tile, (352 + dx, 288 + dy))

    # Outback ochre sand (2x2 at 224, 288)
    sand_tile = remap_ramp(g_inner, ["#ba8a4a", "#c99a56", "#d6a862", "#e0b56e", "#ecc580"]).resize((32, 32), Image.Resampling.NEAREST)
    for dy in (0, 32):
        for dx in (0, 32):
            sheet.paste(sand_tile, (224 + dx, 288 + dy))

    # Outback red terracotta dirt (3x2 at 192, 352)
    dirt_tile = remap_ramp(g_inner, ["#7d4329", "#8f4e30", "#a15936", "#b0643d", "#c2744a"]).resize((32, 32), Image.Resampling.NEAREST)
    for dy in (0, 32):
        for dx in (0, 32, 64):
            sheet.paste(dirt_tile, (192 + dx, 352 + dy))

    # Sandy tan footpath (3x2 at 320, 352)
    path_tile = remap_ramp(g_inner, ["#8f7350", "#9e815b", "#ad8f68", "#ba9d74", "#c9ad84"]).resize((32, 32), Image.Resampling.NEAREST)
    for dy in (0, 32):
        for dx in (0, 32, 64):
            sheet.paste(path_tile, (320 + dx, 352 + dy))

    # Water fill tile at (288, 672) with sparkling 2x ripples
    water_16 = Image.new("RGBA", (16, 16), hex_rgb("#286e8c") + (255,))
    wd = ImageDraw.Draw(water_16)
    rip1 = hex_rgb("#4c9ec4") + (255,)
    rip2 = hex_rgb("#91d8ff") + (255,)
    for (rx, ry, ln) in [(2, 3, 4), (10, 6, 4), (4, 11, 5), (11, 13, 3)]:
        wd.line((rx, ry, rx + ln - 1, ry), fill=rip1)
        wd.point((rx + 1, ry), fill=rip2)
    water_tile = water_16.resize((32, 32), Image.Resampling.NEAREST)
    sheet.paste(water_tile, (288, 672))

    # Asphalt road tile at (224, 672) with subtle 2x pixel grain
    road_tile = remap_ramp(g_inner, ["#2d3042", "#33374a", "#383c50", "#3d4257", "#444a61"]).resize((32, 32), Image.Resampling.NEAREST)
    sheet.paste(road_tile, (224, 672))

    sheet.save(OUT)
    print(f"Saved upgraded {OUT} ({sheet.size})")

if __name__ == "__main__":
    main()
