# /// script
# dependencies = ["pillow"]
# ///
"""Pack Batch 16 PixelLab hero furniture pieces into tiles_furniture.png at exact 2x pixel density."""

from pathlib import Path
from PIL import Image

ROOT = Path("/home/dylan/Documents/Agents/Party Street/attempt-3")
SCRATCH = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch/pl_batch16_furn")
OUT = ROOT / "assets/party-street/sheets/tiles_furniture.png"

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

def replace_region(sheet: Image.Image, img: Image.Image, x: int, y: int):
    sheet.paste(Image.new("RGBA", img.size, (0, 0, 0, 0)), (x, y))
    sheet.paste(img, (x, y), img)

def main():
    sheet = Image.open(OUT).convert("RGBA")
    assert sheet.size == (640, 736), f"Unexpected size {sheet.size}"

    # 1) Double beds at (128, 0, 64x64) [dark navy] and (128, 64, 64x64) [sky blue]
    bed = Image.open(SCRATCH / "furn_bed_blue.png").convert("RGBA")
    bed_sky = fit_sprite(bed, 64, 64, align_bottom=True)
    # Dark navy variant: shift sky-blue pixels to deep navy while preserving pillows & wood
    bed_navy_src = bed.copy()
    px = bed_navy_src.load()
    for y in range(bed_navy_src.height):
        for x in range(bed_navy_src.width):
            r, g, b, a = px[x, y]
            if a > 0 and b > r + 25 and b > 140:
                px[x, y] = (max(20, r - 60), max(35, g - 80), max(80, b - 80), a)
    bed_navy = fit_sprite(bed_navy_src, 64, 64, align_bottom=True)
    replace_region(sheet, bed_navy, 128, 0)
    replace_region(sheet, bed_sky, 128, 64)

    # 2) Fireplaces: Manor at (320, 160, 96x96) & Warm Brick Home at (160, 160, 96x96)
    fp_manor = Image.open(SCRATCH / "furn_fireplace_manor.png").convert("RGBA")
    fp_manor_2x = fit_sprite(fp_manor, 96, 96, align_bottom=True)
    replace_region(sheet, fp_manor_2x, 320, 160)

    # Warm terracotta brick variant of front-facing fireplace (preserving glowing fire!)
    fp_home_src = fp_manor.copy()
    fpx = fp_home_src.load()
    for y in range(fp_home_src.height):
        for x in range(fp_home_src.width):
            r, g, b, a = fpx[x, y]
            if a == 0:
                continue
            # Keep bright orange/yellow flames intact
            if r > 180 and g > 100 and b < 110:
                continue
            # Warm dark brown/slate masonry into terracotta brick
            if r > 35 or g > 35 or b > 55:
                lum = luma((r, g, b))
                if lum < 55:
                    fpx[x, y] = (74, 37, 29, a)
                elif lum < 95:
                    fpx[x, y] = (140, 66, 44, a)
                elif lum < 140:
                    fpx[x, y] = (186, 88, 56, a)
                else:
                    fpx[x, y] = (224, 152, 114, a)
    fp_home_2x = fit_sprite(fp_home_src, 96, 96, align_bottom=True)
    replace_region(sheet, fp_home_2x, 160, 160)

    # 3) Bookcase at (448, 160, 64x96)
    bookcase = Image.open(SCRATCH / "furn_bookcase.png").convert("RGBA")
    replace_region(sheet, fit_sprite(bookcase, 64, 96, align_bottom=True), 448, 160)

    # 4) Grandfather clock at (544, 160, 32x96)
    clock = Image.open(SCRATCH / "furn_grandfather_clock.png").convert("RGBA")
    replace_region(sheet, fit_sprite(clock, 32, 96, align_bottom=True), 544, 160)

    # 5) Sofas: Cream at (352, 288, 96x64) & Tan at (480, 288, 96x64)
    sofa_tan = Image.open(SCRATCH / "furn_sofa_tan.png").convert("RGBA")
    sofa_cream = remap_ramp(sofa_tan, ["#2e2850", "#6e6896", "#9990c2", "#d8dce8", "#fff3d5"])
    replace_region(sheet, fit_sprite(sofa_cream, 96, 64, align_bottom=True), 352, 288)
    replace_region(sheet, fit_sprite(sofa_tan, 96, 64, align_bottom=True), 480, 288)

    # 6) Airport Vending Machines at (256, 384, 96x64)
    vending = Image.open(SCRATCH / "furn_vending.png").convert("RGBA")
    replace_region(sheet, fit_sprite(vending, 96, 64, align_bottom=True), 256, 384)

    sheet.save(OUT)
    print(f"Saved upgraded {OUT} ({sheet.size})")

if __name__ == "__main__":
    main()
