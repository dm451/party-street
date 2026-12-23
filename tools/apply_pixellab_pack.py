# /// script
# dependencies = ["pillow"]
# ///
"""Assemble all PixelLab-generated art (Batches 1-3) into assets/party-street/sheets/
with exact manifest dimensions, pixel-clean variants, and unified palette.
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

from tools.pixellab import download

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch")
B1 = SCRATCH / "pl_batch1"
B2 = SCRATCH / "pl_batch2"
B3 = SCRATCH / "pl_batch3"
PACK = ROOT / "assets" / "party-street"
SHEETS = PACK / "sheets"


def download_object_frames():
    """Fetch the individual transparent PNGs for our 3 PixelLab review object batches."""
    base = "https://backblaze.pixellab.ai/file/pixellab-characters/objects/9cfc853d-3c7a-4113-9b1d-90ba074dea7e"
    objs = {
        "ui_hearts_stars": "a4d0807a-2dc7-4459-8229-8713a75d19fd",
        "objects_48": "9ff9ad92-0af0-4969-9b12-e67bc6eab1c9",
        "objects_64": "22172d04-aaaa-4c5a-bbe7-90a7b7ccfa70",
    }
    for prefix, oid in objs.items():
        for i in range(4):
            dst = B3 / f"{prefix}_frame_{i}.png"
            if not dst.exists():
                download(f"{base}/{oid}/rotations/frame_{i}.png", dst)
                print(f"  downloaded {dst.name}")


def recolor_panel_border(panel: Image.Image, target_hi: tuple, target_mid: tuple, target_lo: tuple) -> Image.Image:
    """Recolor the lavender border of PixelLab's 48x48 RPG panel while keeping
    the dark indigo outline, flat dark interior, and bright white corner rivets intact.
    """
    out = panel.copy().convert("RGBA")
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            lum = (r + g + b) / 3
            # Keep dark outlines & dark interior (#17142e / #1f1b3a) and near-white rivets
            if lum < 55 or lum > 220:
                continue
            # Map brightness of original lavender border (~60..195) onto target 3-stop ramp
            t = max(0.0, min(1.0, (lum - 60) / 125.0))
            if t < 0.5:
                u = t * 2.0
                c = tuple(int(target_lo[k] * (1 - u) + target_mid[k] * u) for k in range(3))
            else:
                u = (t - 0.5) * 2.0
                c = tuple(int(target_mid[k] * (1 - u) + target_hi[k] * u) for k in range(3))
            px[x, y] = (*c, a)
    return out


def make_brake_car(car: Image.Image) -> Image.Image:
    """Illuminate the taillight lenses of PixelLab's red hatchback car in bright coral-pink."""
    out = car.copy().convert("RGBA")
    px = out.load()
    # Taillights are in y=54..69, left x=16..49, right x=94..127
    for y in range(54, 70):
        for x in list(range(16, 50)) + list(range(94, 128)):
            r, g, b, a = px[x, y]
            if a < 200:
                continue
            # Light up bright cream and deep crimson taillight pixels into vivid glowing pink-red
            if r > 210 and g > 190 and b > 140:
                px[x, y] = (255, 115, 138, 255)
            elif r > 120 and g < 85 and b < 95:
                px[x, y] = (255, 78, 108, 255)
    return out


def make_dusk_tree(tree: Image.Image) -> Image.Image:
    """Create a dusk-lit silhouette-tinted version of PixelLab's eucalyptus gum tree."""
    out = tree.copy().convert("RGBA")
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            # Shift toward cool indigo twilight
            nr = int(r * 0.48 + 20)
            ng = int(g * 0.45 + 18)
            nb = int(b * 0.62 + 34)
            px[x, y] = (min(255, nr), min(255, ng), min(255, nb), a)
    return out


def tint_hue(im: Image.Image, pred, target: tuple) -> Image.Image:
    out = im.copy().convert("RGBA")
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            if pred(r, g, b):
                lum = (r + g + b) / (3 * 255.0)
                s = max(0.35, min(1.2, lum * 1.35))
                px[x, y] = (
                    min(255, int(target[0] * s)),
                    min(255, int(target[1] * s)),
                    min(255, int(target[2] * s)),
                    a,
                )
    return out


def fit_in_box(im: Image.Image, w: int, h: int, pad: int = 0) -> Image.Image:
    """Trim transparent margin, scale nearest-neighbor to fit w x h, and center."""
    im = im.convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    tw, th = max(1, w - 2 * pad), max(1, h - 2 * pad)
    scale = min(tw / im.width, th / im.height)
    nw = max(1, round(im.width * scale))
    nh = max(1, round(im.height * scale))
    resized = im.resize((nw, nh), Image.NEAREST)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.paste(resized, ((w - nw) // 2, (h - nh) // 2), resized)
    return canvas


def main():
    print("1. Downloading individual PixelLab object frames...")
    download_object_frames()

    manifest = json.loads((PACK / "manifest.json").read_text())

    # 2. Install backdrops & title logo
    print("2. Installing backdrops, logo, and terrace...")
    (B1 / "backdrop_cuenca_0.png").replace(B1 / "backdrop_cuenca_0.png")  # verify exists
    for src, dst_name in [
        (B1 / "backdrop_cuenca_0.png", "backdrop_cuenca.png"),
        (B1 / "title_logo_0.png", "title_logo.png"),
        (B2 / "backdrop_airport_0.png", "backdrop_airport.png"),
        (B2 / "backdrop_outback_0.png", "backdrop_outback.png"),
        (B2 / "backdrop_ending_0.png", "backdrop_ending.png"),
        (B2 / "backdrop_highway_day_0.png", "backdrop_highway_day.png"),
        (B2 / "backdrop_highway_dusk_0.png", "backdrop_highway_dusk.png"),
    ]:
        im = Image.open(src).convert("RGBA")
        im.save(SHEETS / dst_name)
        manifest["sheets"][dst_name]["width"] = im.width
        manifest["sheets"][dst_name]["height"] = im.height
        print(f"  installed {dst_name} ({im.width}x{im.height})")

    # Clean title_terrace.png (400x60): crop off the top 4px sky sliver, keep cobblestones in y=0..34, solid #17142e footer in y=34..60
    ter_src = Image.open(B2 / "title_terrace_0.png").convert("RGBA")
    ter = Image.new("RGBA", (400, 60), (23, 20, 46, 255))
    # Crop stone curb + 32px of cobblestone from y=5..38 of PixelLab terrace
    cobble = ter_src.crop((0, 5, 400, 39))
    ter.paste(cobble, (0, 0))
    # Crisp 1px dark separator line at y=34
    ImageDraw.Draw(ter).rectangle([0, 34, 399, 59], fill=(23, 20, 46, 255))
    ter.save(SHEETS / "title_terrace.png")
    print("  installed title_terrace.png (400x60)")

    # 3. Rebuild ui_hud.png from clean original backup + PixelLab 48x48 panels + PixelLab hearts & stars
    print("3. Upgrading ui_hud.png with PixelLab 9-slice RPG panels, hearts, and stars...")
    ui_base = Image.open(SCRATCH / "ui_hud_orig.png").convert("RGBA")
    panel_master = Image.open(B3 / "ui_panel_48_inline_0.png").convert("RGBA")

    panel_ramps = [
        ("panel_default", 0, (124, 118, 168), (92, 86, 134), (58, 53, 92)),
        ("panel_dialog", 48, (166, 152, 214), (130, 116, 178), (82, 72, 122)),
        ("panel_gold", 96, (255, 224, 128), (240, 186, 72), (170, 112, 42)),
        ("panel_mint", 144, (148, 250, 228), (82, 218, 192), (34, 134, 122)),
        ("panel_blue", 192, (170, 208, 255), (112, 162, 232), (56, 94, 158)),
        ("panel_pink", 240, (255, 146, 166), (235, 92, 120), (148, 44, 72)),
        ("panel_purple", 288, (214, 182, 255), (174, 132, 238), (104, 72, 158)),
        ("panel_slate", 336, (152, 178, 208), (112, 138, 172), (66, 82, 112)),
    ]
    for name, x, hi, mid, lo in panel_ramps:
        p_img = recolor_panel_border(panel_master, hi, mid, lo)
        ui_base.paste((0, 0, 0, 0), (x, 0, x + 48, 48))
        ui_base.paste(p_img, (x, 0), p_img)

    # Hearts & stars (Row 2, y=112, 32x32 each)
    for idx in range(4):
        icon = fit_in_box(Image.open(B3 / f"ui_hearts_stars_frame_{idx}.png"), 32, 32, pad=2)
        ui_base.paste((0, 0, 0, 0), (idx * 32, 112, idx * 32 + 32, 144))
        ui_base.paste(icon, (idx * 32, 112), icon)

    ui_base.save(SHEETS / "ui_hud.png")
    print("  upgraded ui_hud.png (512x320)")

    # 4. Upgrade highway.png with PixelLab car (normal + brake), tree (day + dusk), rock, streetlight
    print("4. Upgrading highway.png with PixelLab car and roadside props...")
    hwy = Image.open(SHEETS / "highway.png").convert("RGBA")
    car_norm = Image.open(B2 / "highway_car_0.png").convert("RGBA")
    car_brk = make_brake_car(car_norm)
    tree_day = Image.open(B3 / "prop_tree_day_0.png").convert("RGBA")
    tree_dusk = make_dusk_tree(tree_day)
    rock = Image.open(B3 / "prop_rock_0.png").convert("RGBA")
    lamp = Image.open(B3 / "prop_streetlight_0.png").convert("RGBA")

    placements_hwy = [
        ("car_normal", car_norm, 0, 0, 144, 112),
        ("car_brake", car_brk, 144, 0, 144, 112),
        ("prop_streetlight", lamp, 48, 352, 64, 176),
        ("prop_rock", rock, 128, 464, 112, 64),
        ("prop_tree_day", tree_day, 256, 336, 128, 192),
        ("prop_tree_dusk", tree_dusk, 384, 336, 128, 192),
    ]
    for name, im_src, x, y, w, h in placements_hwy:
        fitted = fit_in_box(im_src, w, h, pad=0) if im_src.size != (w, h) else im_src
        hwy.paste((0, 0, 0, 0), (x, y, x + w, y + h))
        hwy.paste(fitted, (x, y), fitted)
    hwy.save(SHEETS / "highway.png")
    print("  upgraded highway.png (512x544)")

    # 5. Upgrade objects_fx.png with PixelLab pizza base & minigame objects
    print("5. Upgrading objects_fx.png with PixelLab pizza base & minigame objects...")
    ofx = Image.open(SHEETS / "objects_fx.png").convert("RGBA")

    pizza = fit_in_box(Image.open(B3 / "pizza_base_0.png"), 176, 88, pad=2)
    saw0 = fit_in_box(Image.open(B3 / "objects_48_frame_0.png"), 48, 48, pad=2)
    saw1 = saw0.rotate(22.5, resample=Image.NEAREST)
    saw_frz = tint_hue(saw0, lambda r, g, b: r > 150 and r > g + 35, (145, 188, 255))
    frost = fit_in_box(Image.open(B3 / "objects_48_frame_1.png"), 48, 48, pad=2)
    key = fit_in_box(Image.open(B3 / "objects_48_frame_2.png"), 32, 32, pad=1)
    torch_gold = fit_in_box(Image.open(B3 / "objects_48_frame_3.png"), 32, 48, pad=2)
    torch_mint = tint_hue(torch_gold, lambda r, g, b: r > 180 and g > 110 and b < 140, (99, 239, 211))

    # Spiderweb: gently flatten vertically (64x64 -> 76x50) so it sits nicely on ground perspective
    web_raw = Image.open(B3 / "objects_64_frame_0.png").convert("RGBA")
    web_flat = web_raw.resize((76, 50), Image.NEAREST)
    web_norm = Image.new("RGBA", (80, 56), (0, 0, 0, 0))
    web_norm.paste(web_flat, (2, 3), web_flat)
    web_near = tint_hue(web_norm, lambda r, g, b: (r + g + b) > 120, (255, 101, 126))

    flag_gold = fit_in_box(Image.open(B3 / "objects_64_frame_1.png"), 48, 64, pad=2)
    flag_mint = tint_hue(flag_gold, lambda r, g, b: r > 170 and g > 120 and b < 130, (99, 239, 211))

    cart = fit_in_box(Image.open(B3 / "objects_64_frame_2.png"), 112, 48, pad=0)

    pad_active = fit_in_box(Image.open(B3 / "objects_64_frame_3.png"), 48, 48, pad=2)
    pad_idle = tint_hue(pad_active, lambda r, g, b: r > 165 and g > 110 and b < 130, (148, 144, 172))
    pad_done = tint_hue(pad_active, lambda r, g, b: r > 165 and g > 110 and b < 130, (99, 239, 211))

    placements_ofx = [
        (saw0, 0, 0, 48, 48),
        (saw1, 48, 0, 48, 48),
        (saw_frz, 96, 0, 48, 48),
        (pad_idle, 144, 0, 48, 48),
        (pad_active, 192, 0, 48, 48),
        (pad_done, 240, 0, 48, 48),
        (frost, 288, 0, 48, 48),
        (web_norm, 0, 64, 80, 56),
        (web_near, 80, 64, 80, 56),
        (key, 176, 64, 32, 32),
        (torch_gold, 208, 64, 32, 48),
        (torch_mint, 240, 64, 32, 48),
        (pizza, 0, 144, 176, 88),
        (flag_gold, 192, 144, 48, 64),
        (flag_mint, 240, 144, 48, 64),
        (cart, 0, 240, 112, 48),
    ]
    for im_src, x, y, w, h in placements_ofx:
        ofx.paste((0, 0, 0, 0), (x, y, x + w, y + h))
        ofx.paste(im_src, (x, y), im_src)
    ofx.save(SHEETS / "objects_fx.png")
    print("  upgraded objects_fx.png (640x512)")

    (PACK / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("Done! Updated manifest.json and sheets.")


if __name__ == "__main__":
    main()
