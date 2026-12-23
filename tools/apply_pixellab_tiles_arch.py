# /// script
# dependencies = ["pillow"]
# ///
"""Pack Batch 15 PixelLab walls, fountain, pillars, and doors into tiles_architecture.png at exact 2x pixel density."""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/home/dylan/Documents/Agents/Party Street/attempt-3")
SCRATCH = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch/pl_batch15_arch")
OUT = ROOT / "assets/party-street/sheets/tiles_architecture.png"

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

def add_wall_trim(wall_48: Image.Image, top_hex: str, bot_hex: str) -> Image.Image:
    w = wall_48.copy()
    d = ImageDraw.Draw(w)
    d.rectangle((0, 0, 47, 1), fill=hex_rgb(top_hex) + (255,))
    d.rectangle((0, 46, 47, 47), fill=hex_rgb(bot_hex) + (255,))
    return w

def main():
    sheet = Image.open(OUT).convert("RGBA")
    assert sheet.size == (640, 896), f"Unexpected size {sheet.size}"

    stucco_48 = Image.open(SCRATCH / "wall_stucco.png").convert("RGBA")
    gothic_48 = Image.open(SCRATCH / "wall_gothic_stone.png").convert("RGBA")
    brick_48 = Image.open(SCRATCH / "wall_brick.png").convert("RGBA")
    wood_48 = Image.open(SCRATCH / "wall_wood_siding.png").convert("RGBA")

    # 1) Stucco & painted wall 3x3 blocks (96x96 at 2x)
    # (0,0) cream-white stucco, (96,0) cool grey stucco, (0,96) warm ivory stucco
    st_white = remap_ramp(stucco_48, ["#cfd4de", "#dfe3ec", "#eceef4", "#f5f5f0", "#ffffff"]).resize((96, 96), Image.Resampling.NEAREST)
    st_grey  = remap_ramp(stucco_48, ["#9aa4b5", "#aeb7c6", "#c0c8d4", "#cdd4de", "#dce1ea"]).resize((96, 96), Image.Resampling.NEAREST)
    st_ivory = remap_ramp(stucco_48, ["#c9c6b4", "#d8d6c4", "#e4e2d2", "#ecead9", "#f5f3e6"]).resize((96, 96), Image.Resampling.NEAREST)
    sheet.paste(st_white, (0, 0))
    sheet.paste(st_grey,  (96, 0))
    sheet.paste(st_ivory, (0, 96))

    # (0,224) warm tan stucco, (96,224) warm peach stucco
    st_tan   = remap_ramp(stucco_48, ["#8c623d", "#a3744b", "#b58458", "#c49468", "#d4a67a"]).resize((96, 96), Image.Resampling.NEAREST)
    st_peach = remap_ramp(stucco_48, ["#c99672", "#d9a984", "#e6ba96", "#f0c9a8", "#f7d8bc"]).resize((96, 96), Image.Resampling.NEAREST)
    sheet.paste(st_tan,   (0, 224))
    sheet.paste(st_peach, (96, 224))

    # (480,224) Dylan's soft blue painted bedroom wall & (0,352) warm cream living room wall
    room_blue = add_wall_trim(
        remap_ramp(stucco_48, ["#a6aec9", "#b6bed6", "#c5cce0", "#d2d8ea", "#dfe4f2"]),
        "#61392b", "#61392b"
    ).resize((96, 96), Image.Resampling.NEAREST)
    home_cream = add_wall_trim(
        remap_ramp(stucco_48, ["#d9c2b8", "#e6d2c8", "#f0e0d8", "#f7ebe4", "#fff5f0"]),
        "#61392b", "#61392b"
    ).resize((96, 96), Image.Resampling.NEAREST)
    sheet.paste(room_blue,  (480, 224))
    sheet.paste(home_cream, (0, 352))

    # 2) Gothic stone walls at (224, 0, 96x96) and (224, 96, 96x96)
    goth_light = remap_ramp(gothic_48, ["#221e38", "#353054", "#4a436e", "#5e5885", "#76709e"]).resize((96, 96), Image.Resampling.NEAREST)
    goth_dark  = gothic_48.resize((96, 96), Image.Resampling.NEAREST)
    # Preserve transparent cutout at (288, 64) in upper block
    sheet.paste(goth_light, (224, 0))
    sheet.paste(Image.new("RGBA", (32, 32), (0, 0, 0, 0)), (288, 64))
    sheet.paste(goth_dark,  (224, 96))

    # 3) Brick / shingle walls at (352, 224) and (256, 352)
    brick_red   = brick_48.resize((96, 96), Image.Resampling.NEAREST)
    brick_warm  = remap_ramp(brick_48, ["#4a251d", "#7a3b28", "#b35534", "#d97a48", "#f0a468"]).resize((96, 96), Image.Resampling.NEAREST)
    sheet.paste(brick_red,  (352, 224))
    sheet.paste(brick_warm, (256, 352))

    # 4) Wood siding strips for farm: (512, 352, 32x96), (576, 352, 32x96), (0, 480, 32x96)
    wood_96 = wood_48.resize((96, 96), Image.Resampling.NEAREST)
    wood_strip = wood_96.crop((0, 0, 32, 96))
    sheet.paste(wood_strip, (512, 352))
    sheet.paste(wood_strip, (576, 352))
    sheet.paste(wood_strip, (0, 480))

    # 5) Plaza Fountain at (384, 352, 64x96)
    fountain = Image.open(SCRATCH / "arch_fountain.png").convert("RGBA")
    fountain_2x = fit_sprite(fountain, 64, 96, align_bottom=True)
    sheet.paste(Image.new("RGBA", (64, 96), (0, 0, 0, 0)), (384, 352))
    sheet.paste(fountain_2x, (384, 352), fountain_2x)

    # 6) 3 Classical Pillars (32x96 each at x=64, 128, 192, y=480)
    pillar = Image.open(SCRATCH / "arch_pillar.png").convert("RGBA")
    pillar_light = fit_sprite(pillar, 32, 96, align_bottom=True)
    pillar_dark  = fit_sprite(remap_ramp(pillar, ["#17142e", "#242042", "#3a355c", "#524c78", "#76709e"]), 32, 96, align_bottom=True)
    pillar_wood  = fit_sprite(remap_ramp(pillar, ["#2b1612", "#4a251d", "#6e3826", "#945034", "#bf744e"]), 32, 96, align_bottom=True)
    for px, pimg in [(64, pillar_light), (128, pillar_dark), (192, pillar_wood)]:
        sheet.paste(Image.new("RGBA", (32, 96), (0, 0, 0, 0)), (px, 480))
        sheet.paste(pimg, (px, 480), pimg)

    # 7) Modern Airport Glass Sliding Doors at (352, 480, 96x64)
    glass = Image.open(SCRATCH / "arch_glass_doors.png").convert("RGBA")
    gb = glass.getbbox()
    if gb:
        glass = glass.crop(gb)
    # Build crisp 3-panel (48x32 native -> 96x64 at 2x) modern airport glass door assembly
    panel_16x32 = glass.resize((16, 32), Image.Resampling.NEAREST)
    glass_48 = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    glass_48.paste(panel_16x32, (0, 0))
    glass_48.paste(panel_16x32, (16, 0))
    glass_48.paste(panel_16x32, (32, 0))
    glass_96 = glass_48.resize((96, 64), Image.Resampling.NEAREST)
    sheet.paste(glass_96, (352, 480))

    # 8) Arched Double Doors at (384, 608, 64x64) & dark gothic double doors at (480, 608, 64x64)
    door = Image.open(SCRATCH / "arch_double_door.png").convert("RGBA")
    door_warm = fit_sprite(door, 64, 64, align_bottom=True)
    door_dark = fit_sprite(remap_ramp(door, ["#17142e", "#2b1c1c", "#422724", "#5c362e", "#7a4a3a"]), 64, 64, align_bottom=True)
    for dx, dimg in [(384, door_warm), (480, door_dark)]:
        sheet.paste(Image.new("RGBA", (64, 64), (0, 0, 0, 0)), (dx, 608))
        sheet.paste(dimg, (dx, 608), dimg)

    sheet.save(OUT)
    print(f"Saved upgraded {OUT} ({sheet.size})")

if __name__ == "__main__":
    main()
