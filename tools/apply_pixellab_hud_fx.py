# /// script
# dependencies = ["pillow"]
# ///
"""Pack Batch 18 PixelLab HUD icons & world FX into ui_hud.png and objects_fx.png."""

from pathlib import Path
from PIL import Image

ROOT = Path("/home/dylan/Documents/Agents/Party Street/attempt-3")
SCRATCH = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch/pl_batch18_hud_fx")
SCRATCH_FLOORS = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch/pl_batch13_floors")
HUD = ROOT / "assets/party-street/sheets/ui_hud.png"
FX = ROOT / "assets/party-street/sheets/objects_fx.png"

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
            opx[x, y] = ramp[idx] + (a,)
    return out

def fit_2x(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Fit native 1x sprite cleanly into target_w//2 x target_h//2 and upscale 2x nearest."""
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
    canvas.paste(resized, ((tw - nw) // 2, (th - nh) // 2), resized)
    return canvas.resize((target_w, target_h), Image.Resampling.NEAREST)

def replace_region(sheet: Image.Image, img: Image.Image, x: int, y: int):
    sheet.paste(Image.new("RGBA", img.size, (0, 0, 0, 0)), (x, y))
    sheet.paste(img, (x, y), img)

def main():
    # --- 1) ui_hud.png ---
    hud = Image.open(HUD).convert("RGBA")

    plane = Image.open(SCRATCH / "hud_plane.png").convert("RGBA")
    music = Image.open(SCRATCH / "hud_music.png").convert("RGBA")
    phone = Image.open(SCRATCH / "hud_phone.png").convert("RGBA")
    dollar = Image.open(SCRATCH / "hud_dollar.png").convert("RGBA")
    frost = Image.open(SCRATCH / "hud_frost.png").convert("RGBA")
    check = Image.open(SCRATCH / "fx_check_badge.png").convert("RGBA")

    # Music note variants: gold (192,208), pink (224,208), mint (256,208)
    music_pink = remap_ramp(music, ["#17142e", "#7a2442", "#c93856", "#ff657e", "#fff3d5"])
    music_mint = remap_ramp(music, ["#17142e", "#146e66", "#2bb39b", "#63efd3", "#ffffff"])

    replace_region(hud, plane.resize((32, 32), Image.Resampling.NEAREST), 32, 208)
    replace_region(hud, check.resize((32, 32), Image.Resampling.NEAREST), 64, 208)
    replace_region(hud, music.resize((32, 32), Image.Resampling.NEAREST), 192, 208)
    replace_region(hud, music_pink.resize((32, 32), Image.Resampling.NEAREST), 224, 208)
    replace_region(hud, music_mint.resize((32, 32), Image.Resampling.NEAREST), 256, 208)
    replace_region(hud, phone.resize((32, 32), Image.Resampling.NEAREST), 288, 208)
    replace_region(hud, dollar.resize((32, 32), Image.Resampling.NEAREST), 320, 208)
    replace_region(hud, frost.resize((32, 32), Image.Resampling.NEAREST), 352, 208)

    hud.save(HUD)
    print(f"Saved upgraded {HUD} ({hud.size})")

    # --- 2) objects_fx.png ---
    fx = Image.open(FX).convert("RGBA")

    # Laser emitters: off (cyan-mint) at (336,0), on (red-pink) at (368,0)
    emitter_off = Image.open(SCRATCH / "fx_laser_emitter.png").convert("RGBA")
    emitter_on = emitter_off.copy()
    epx = emitter_on.load()
    for y in range(emitter_on.height):
        for x in range(emitter_on.width):
            r, g, b, a = epx[x, y]
            # Recolor glowing cyan lens -> glowing hot pink/red
            if a > 0 and g > 140 and b > 140 and r < 140:
                epx[x, y] = (255, 101, 126, a)
    replace_region(fx, fit_2x(emitter_off, 32, 32), 336, 0)
    replace_region(fx, fit_2x(emitter_on, 32, 32), 368, 0)

    # Shockwave / shield / team_burst / tell_ring (each 96x96 at y=304)
    shock = Image.open(SCRATCH / "fx_shockwave.png").convert("RGBA")
    shock_pink = shock.resize((96, 96), Image.Resampling.NEAREST)
    shock_blue = remap_ramp(shock, ["#17142e", "#284d8c", "#4c8bd4", "#91bcff", "#ffffff"]).resize((96, 96), Image.Resampling.NEAREST)
    shock_mint = remap_ramp(shock, ["#17142e", "#146e66", "#2bb39b", "#63efd3", "#ffffff"]).resize((96, 96), Image.Resampling.NEAREST)
    shock_gold = remap_ramp(shock, ["#2e2850", "#cf5d3c", "#f09840", "#ffce5a", "#fff3d5"]).resize((96, 96), Image.Resampling.NEAREST)

    replace_region(fx, shock_pink, 256, 304)  # shockwave_ring
    replace_region(fx, shock_blue, 352, 304)  # shield_blue
    replace_region(fx, shock_mint, 448, 304)  # team_burst
    replace_region(fx, shock_pink, 544, 304)  # tell_ring_pink

    # Also upgrade trap_ring_warn (480,0 48x48), trap_ring_active (528,0 48x48),
    # bag_ring_blue (192,416 48x48), goal_ring_gold (240,416 48x48)
    replace_region(fx, shock_gold.resize((48, 48), Image.Resampling.NEAREST), 480, 0)
    replace_region(fx, shock_pink.resize((48, 48), Image.Resampling.NEAREST), 528, 0)
    replace_region(fx, shock_blue.resize((48, 48), Image.Resampling.NEAREST), 192, 416)
    replace_region(fx, shock_gold.resize((48, 48), Image.Resampling.NEAREST), 240, 416)

    # floor_badge_safe (288, 416, 32x32)
    replace_region(fx, check.resize((32, 32), Image.Resampling.NEAREST), 288, 416)

    # Moving walkway conveyor frames (walkway_0 at 128,240 64x32; walkway_1 at 192,240 64x32)
    wk_src = Image.open(SCRATCH_FLOORS / "walkway_metal.png").convert("RGBA")
    wk_16 = wk_src.crop((3, 2, 29, 30)).resize((16, 16), Image.Resampling.NEAREST)
    wk_32 = wk_16.resize((32, 32), Image.Resampling.NEAREST)
    wk_64_0 = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    wk_64_0.paste(wk_32, (0, 0))
    wk_64_0.paste(wk_32, (32, 0))
    # Frame 1 shifted vertically by 4px for smooth conveyor scroll
    wk_64_1 = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    wk_64_1.paste(wk_64_0.crop((0, 28, 64, 32)), (0, 0))
    wk_64_1.paste(wk_64_0.crop((0, 0, 64, 28)), (0, 4))
    replace_region(fx, wk_64_0, 128, 240)
    replace_region(fx, wk_64_1, 192, 240)

    fx.save(FX)
    print(f"Saved upgraded {FX} ({fx.size})")

if __name__ == "__main__":
    main()
