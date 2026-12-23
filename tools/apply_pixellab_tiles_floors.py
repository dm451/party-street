# /// script
# dependencies = ["pillow"]
# ///
"""Pack Batch 13 PixelLab floor tiles & 7-colorway ornate rugs into tiles_floors.png at exact 2x pixel density."""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/home/dylan/Documents/Agents/Party Street/attempt-3")
SCRATCH = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch/pl_batch13_floors")
OUT = ROOT / "assets/party-street/sheets/tiles_floors.png"

def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def luma(rgb: tuple[int, int, int]) -> float:
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]

def remap_ramp(img: Image.Image, ramp_hex: list[str]) -> Image.Image:
    """Remap luminance of an RGB/RGBA image cleanly onto a 5-stop pixel-art color ramp."""
    ramp = [hex_rgb(c) for c in ramp_hex]
    im = img.convert("RGBA")
    px = im.load()
    w, h = im.size
    # Compute luminance percentiles/min-max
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
            rr, gg, bb = ramp[idx]
            opx[x, y] = (rr, gg, bb, 255)
    return out

def to_16x16_2x(img: Image.Image, crop_border: int = 2) -> Image.Image:
    """Strip outer frame if present, downsample to 16x16 native, then upscale 2x nearest to 32x32."""
    w, h = img.size
    if crop_border > 0 and w > crop_border * 2 and h > crop_border * 2:
        inner = img.crop((crop_border, crop_border, w - crop_border, h - crop_border))
    else:
        inner = img
    # Box/nearest to 16x16 then 2x nearest to 32x32
    small = inner.resize((16, 16), Image.Resampling.NEAREST)
    return small.resize((32, 32), Image.Resampling.NEAREST)

def main():
    sheet = Image.open(OUT).convert("RGBA")
    # Preserve exact dimensions (512x320)
    assert sheet.size == (512, 320), f"Unexpected size {sheet.size}"

    # 1) 7 Ornate 3x3 Rugs (each 48x48 native -> 96x96 at 2x)
    rug_src = Image.open(SCRATCH / "rug_master.png").convert("RGBA")
    # Make rug_master symmetric and clean at 48x48, then upscale 2x nearest to 96x96
    RUG_RAMPS = [
        # (x, y, 5-stop ramp from darkest border to brightest highlight)
        (0,   0,  ["#17142e", "#1e3a66", "#284d8c", "#4c8bd4", "#91bcff"]),  # Navy blue rug
        (96,  0,  ["#17142e", "#223d30", "#32613b", "#5d9948", "#a3cf62"]),  # Forest green rug
        (192, 0,  ["#2e2850", "#61392b", "#a36340", "#f09840", "#ffe8a3"]),  # Warm gold rug
        (0,   96, ["#17142e", "#2e2850", "#4a436e", "#6e6896", "#bf9aff"]),  # Plum/purple rug
        (96,  96, ["#17142e", "#1f1b3a", "#2e2850", "#4a436e", "#6e6896"]),  # Dark charcoal rug
        (192, 96, ["#17142e", "#2e2850", "#525c75", "#6e6896", "#8e9ab0"]),  # Slate rug
        (288, 96, ["#4a436e", "#8e9ab0", "#d99b72", "#f7cfb0", "#fff3d5"]),  # Cream rug
    ]
    for rx, ry, ramp in RUG_RAMPS:
        colored = remap_ramp(rug_src, ramp)
        up = colored.resize((96, 96), Image.Resampling.NEAREST)
        sheet.paste(up, (rx, ry))

    # Solid dark void tile at (384, 96) and (192, 288)
    dark_void = Image.new("RGBA", (32, 32), hex_rgb("#17142e") + (255,))
    sheet.paste(dark_void, (384, 96))
    sheet.paste(dark_void, (192, 288))

    # 2) Airport terrazzo 2-tile vertical strip at (448, 0, 32x64)
    med_src = Image.open(SCRATCH / "airport_medallion.png").convert("RGBA")
    med_16 = med_src.crop((2, 2, 30, 30)).resize((16, 16), Image.Resampling.NEAREST)
    terrazzo_light = remap_ramp(med_16, ["#8e9ab0", "#9990c2", "#d8dce8", "#eef0f7", "#ffffff"]).resize((32, 32), Image.Resampling.NEAREST)
    terrazzo_mid = remap_ramp(med_16, ["#525c75", "#6e6896", "#8e9ab0", "#b8c0d4", "#d8dce8"]).resize((32, 32), Image.Resampling.NEAREST)
    sheet.paste(terrazzo_light, (448, 0))
    sheet.paste(terrazzo_mid, (448, 32))

    # 3) Wood planks (3 tones at y=224, x=160, 192, 224)
    wood_src = Image.open(SCRATCH / "wood_planks.png").convert("RGBA")
    # Crop inner 28x28 avoiding right border dark line
    wood_16 = wood_src.crop((1, 1, 29, 29)).resize((16, 16), Image.Resampling.NEAREST)
    wood_cherry = remap_ramp(wood_16, ["#4a251d", "#7a3b28", "#a35034", "#cf6e46", "#e89868"]).resize((32, 32), Image.Resampling.NEAREST)
    wood_oak = remap_ramp(wood_16, ["#4a2c20", "#61392b", "#825238", "#a36d4a", "#c99468"]).resize((32, 32), Image.Resampling.NEAREST)
    wood_pine = remap_ramp(wood_16, ["#523424", "#7a5238", "#a3744c", "#c99868", "#e8c090"]).resize((32, 32), Image.Resampling.NEAREST)
    sheet.paste(wood_cherry, (160, 224))
    sheet.paste(wood_oak, (192, 224))
    sheet.paste(wood_pine, (224, 224))

    # 4) White diamond tile at (288, 224)
    wd_src = Image.open(SCRATCH / "white_diamond_tile.png").convert("RGBA")
    wd_16 = wd_src.crop((2, 2, 30, 30)).resize((16, 16), Image.Resampling.NEAREST)
    wd_clean = remap_ramp(wd_16, ["#8e9ab0", "#b8c2d6", "#dce2ee", "#f5f3ec", "#ffffff"]).resize((32, 32), Image.Resampling.NEAREST)
    sheet.paste(wd_clean, (288, 224))

    # 5) Airport medallion (352, 224) & dark airplane cabin carpet (416, 224)
    air_med = remap_ramp(med_16, ["#6e6896", "#8e9ab0", "#b8c2d6", "#dce2ee", "#f2f5fa"]).resize((32, 32), Image.Resampling.NEAREST)
    plane_med = remap_ramp(med_16, ["#17142e", "#1f1b3a", "#2e2850", "#3d3666", "#4a436e"]).resize((32, 32), Image.Resampling.NEAREST)
    sheet.paste(air_med, (352, 224))
    sheet.paste(plane_med, (416, 224))

    # 6) Cellar cobble / gritty dark floor at (480, 224)
    cellar_src = Image.open(SCRATCH / "cellar_cobble.png").convert("RGBA")
    cellar_tile = to_16x16_2x(cellar_src, crop_border=1)
    sheet.paste(cellar_tile, (480, 224))

    # 7) Herringbone light stone at (0, 288)
    hb_src = Image.open(SCRATCH / "herringbone_stone.png").convert("RGBA")
    hb_16 = hb_src.crop((2, 2, 30, 30)).resize((16, 16), Image.Resampling.NEAREST)
    hb_clean = remap_ramp(hb_16, ["#8e9ab0", "#b0bacb", "#cfd6e3", "#e6eaf2", "#f5f7fa"]).resize((32, 32), Image.Resampling.NEAREST)
    sheet.paste(hb_clean, (0, 288))

    # 8) Warm brown tile (64, 288) & warm sandy parquet (128, 288)
    parq_src = Image.open(SCRATCH / "warm_parquet.png").convert("RGBA")
    parq_16 = parq_src.crop((2, 2, 30, 30)).resize((16, 16), Image.Resampling.NEAREST)
    warm_brown = remap_ramp(parq_16, ["#522e1d", "#6e3f28", "#875034", "#9e6242", "#b87854"]).resize((32, 32), Image.Resampling.NEAREST)
    sandy_parq = remap_ramp(parq_16, ["#7a5436", "#9c704a", "#ba8c5e", "#d4a878", "#e8c494"]).resize((32, 32), Image.Resampling.NEAREST)
    sheet.paste(warm_brown, (64, 288))
    sheet.paste(sandy_parq, (128, 288))

    # 9) Airport moving walkway tiles: (0,224) '<', (32,224) '>', (64,224) '-', (96,224) '|', (256,288) '^'
    wk_src = Image.open(SCRATCH / "walkway_metal.png").convert("RGBA")
    wk_16 = wk_src.crop((3, 2, 29, 30)).resize((16, 16), Image.Resampling.NEAREST)
    wk_base = remap_ramp(wk_16, ["#4a526e", "#5a6482", "#6c7898", "#7e8cac", "#94a2c2"])

    def make_walkway(kind: str) -> Image.Image:
        t = wk_base.copy()
        d = ImageDraw.Draw(t)
        gold = hex_rgb("#ffce5a") + (255,)
        hi = hex_rgb("#ffe8a3") + (255,)
        if kind == "<":
            for i in range(5):
                d.point((10 - i, 3 + i), fill=gold)
                d.point((11 - i, 3 + i), fill=hi)
                d.point((10 - i, 12 - i), fill=gold)
                d.point((11 - i, 12 - i), fill=hi)
        elif kind == ">":
            for i in range(5):
                d.point((5 + i, 3 + i), fill=gold)
                d.point((4 + i, 3 + i), fill=hi)
                d.point((5 + i, 12 - i), fill=gold)
                d.point((4 + i, 12 - i), fill=hi)
        elif kind == "^":
            for i in range(5):
                d.point((3 + i, 10 - i), fill=gold)
                d.point((3 + i, 11 - i), fill=hi)
                d.point((12 - i, 10 - i), fill=gold)
                d.point((12 - i, 11 - i), fill=hi)
        elif kind == "-":
            d.rectangle((2, 7, 13, 8), fill=gold)
            d.line((2, 7, 13, 7), fill=hi)
        elif kind == "|":
            d.rectangle((7, 1, 8, 14), fill=gold)
            d.line((7, 1, 7, 14), fill=hi)
        return t.resize((32, 32), Image.Resampling.NEAREST)

    sheet.paste(make_walkway("<"), (0, 224))
    sheet.paste(make_walkway(">"), (32, 224))
    sheet.paste(make_walkway("-"), (64, 224))
    sheet.paste(make_walkway("|"), (96, 224))
    sheet.paste(make_walkway("^"), (256, 288))

    sheet.save(OUT)
    print(f"Saved upgraded {OUT} ({sheet.size})")

if __name__ == "__main__":
    main()
