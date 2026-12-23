# /// script
# dependencies = ["pillow"]
# ///
"""Pack Batch 17 PixelLab hero props into tiles_props.png & unify remaining small props onto the exact 2x pixel grid."""

from pathlib import Path
from PIL import Image

ROOT = Path("/home/dylan/Documents/Agents/Party Street/attempt-3")
SCRATCH = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch/pl_batch17_props")
OUT = ROOT / "assets/party-street/sheets/tiles_props.png"

def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def luma(rgb: tuple[int, int, int]) -> float:
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]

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

def replace_region(sheet: Image.Image, img: Image.Image, x: int, y: int):
    sheet.paste(Image.new("RGBA", img.size, (0, 0, 0, 0)), (x, y))
    sheet.paste(img, (x, y), img)

def recolor_hue(img: Image.Image, mode: str) -> Image.Image:
    """Shift vibrant body colors on guitar/curtains while preserving dark outline & warm wood."""
    out = img.copy().convert("RGBA")
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if mode == "guitar_blue":
                # Pink/red guitar body -> royal blue
                if r > 150 and r > g + 35:
                    px[x, y] = (max(30, int(g * 0.65)), max(75, int(r * 0.55)), min(255, int(r * 0.95)), a)
            elif mode == "guitar_gold":
                # Pink/red guitar body -> warm sunburst gold
                if r > 150 and r > g + 35:
                    px[x, y] = (min(255, r), min(230, int(r * 0.80)), max(40, int(b * 0.45)), a)
            elif mode == "curtain_teal":
                # Warm yellow/gold curtains -> cool coastal teal
                if r > 130 and g > 85 and r > b + 40:
                    px[x, y] = (max(25, int(b * 0.8)), min(235, int(g * 0.95)), min(235, int(r * 0.88)), a)
    return out

def main():
    sheet = Image.open(OUT).convert("RGBA")
    assert sheet.size == (640, 608), f"Unexpected size {sheet.size}"

    # 1) Unify small LPC props in lower half (y >= 384) onto exact 2x pixel grid
    lower = sheet.crop((0, 384, 640, 608))
    lower_half = lower.resize((320, 112), Image.Resampling.BOX)
    # Threshold alpha for crisp 1-bit pixel edges
    lpx = lower_half.load()
    for y in range(lower_half.height):
        for x in range(lower_half.width):
            r, g, b, a = lpx[x, y]
            lpx[x, y] = (r, g, b, 255) if a >= 120 else (0, 0, 0, 0)
    lower_2x = lower_half.resize((640, 224), Image.Resampling.NEAREST)
    sheet.paste(lower_2x, (0, 384))

    # Also unify middle strip (y=288..352, x=320..640) fixtures onto exact 2x grid
    for (rx, ry, rw, rh) in [(320, 288, 320, 64)]:
        sub = sheet.crop((rx, ry, rx + rw, ry + rh))
        sub_h = sub.resize((rw // 2, rh // 2), Image.Resampling.NEAREST)
        sheet.paste(sub_h.resize((rw, rh), Image.Resampling.NEAREST), (rx, ry))

    # Restore crisp readable text signs (100, FLIGHTS, PERTH WA, BUS, RENTCAR) from backup
    backup_props = Image.open(ROOT / "assets/party-street/sheets-backup-lpc/tiles_props.png").convert("RGBA")
    for (rx, ry, rw, rh) in [(448, 32, 160, 32), (320, 160, 128, 64)]:
        sheet.paste(backup_props.crop((rx, ry, rx + rw, ry + rh)), (rx, ry))

    # 2) Paste brand-new PixelLab Batch 17 Hero Props!
    # 3 Guitars at (128, 32), (160, 32), (192, 32) — each 32x64
    g_red = Image.open(SCRATCH / "prop_guitar_red.png").convert("RGBA")
    g_blue = recolor_hue(g_red, "guitar_blue")
    g_gold = recolor_hue(g_red, "guitar_gold")
    replace_region(sheet, fit_sprite(g_red,  32, 64), 128, 32)
    replace_region(sheet, fit_sprite(g_blue, 32, 64), 160, 32)
    replace_region(sheet, fit_sprite(g_gold, 32, 64), 192, 32)

    # Caution sign at (320, 0, 32x32)
    caution = Image.open(SCRATCH / "prop_caution_sign.png").convert("RGBA")
    replace_region(sheet, fit_sprite(caution, 32, 32), 320, 0)

    # Guitar amp speaker at (288, 32, 32x32)
    amp = Image.open(SCRATCH / "prop_amp_speaker.png").convert("RGBA")
    replace_region(sheet, fit_sprite(amp, 32, 32), 288, 32)

    # Hay bale at (224, 160, 64x96)
    hay = Image.open(SCRATCH / "prop_hay_bale.png").convert("RGBA")
    replace_region(sheet, fit_sprite(hay, 64, 96), 224, 160)

    # Curtains (gold at 0,288 64x64; teal at 96,288 64x64) — clear dark center gap so window shows through!
    curt_gold = Image.open(SCRATCH / "prop_curtains_gold.png").convert("RGBA")
    cpx = curt_gold.load()
    for y in range(6, curt_gold.height - 2):
        for x in range(8, curt_gold.width - 8):
            r, g, b, a = cpx[x, y]
            # Remove dark navy interior fill inside the parted curtain opening
            if a > 0 and r < 45 and g < 40 and b < 75:
                cpx[x, y] = (0, 0, 0, 0)
    curt_teal = recolor_hue(curt_gold, "curtain_teal")
    replace_region(sheet, fit_sprite(curt_gold, 64, 64), 0, 288)
    replace_region(sheet, fit_sprite(curt_teal, 64, 64), 96, 288)

    # Fabric baskets at (192, 288, 32x64) & (256, 288, 32x64)
    basket = Image.open(SCRATCH / "prop_fabric_basket.png").convert("RGBA")
    replace_region(sheet, fit_sprite(basket, 32, 64), 192, 288)
    replace_region(sheet, fit_sprite(basket.transpose(Image.Transpose.FLIP_LEFT_RIGHT), 32, 64), 256, 288)

    # Campfire at (192, 448, 32x32)
    campfire = Image.open(SCRATCH / "prop_campfire.png").convert("RGBA")
    replace_region(sheet, fit_sprite(campfire, 32, 32), 192, 448)

    # Traffic cone at (256, 576, 32x32)
    cone = Image.open(SCRATCH / "prop_traffic_cone.png").convert("RGBA")
    replace_region(sheet, fit_sprite(cone, 32, 32), 256, 576)

    sheet.save(OUT)
    print(f"Saved upgraded {OUT} ({sheet.size})")

if __name__ == "__main__":
    main()
