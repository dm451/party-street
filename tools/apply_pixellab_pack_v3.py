# /// script
# dependencies = ["pillow"]
# ///
"""Pack PixelLab Batch 7:
- 4 panoramic 400x96 transparent-sky highway horizon strips into assets/party-street/sheets/
- 6-frame animated directional melee slash arcs (white/mint + gold finisher) into objects_fx.png
- 5 crisp 32x32 gothic haunted-manor & cellar maze tiles into objects_fx.png
"""

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch")
B7 = SCRATCH / "pl_batch7"
PACK = ROOT / "assets" / "party-street"
SHEETS = PACK / "sheets"


def tint_slash_gold(slash: Image.Image) -> Image.Image:
    out = slash.copy().convert("RGBA")
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255.0
            if lum > 0.88:
                px[x, y] = (255, 248, 218, a)
            elif lum > 0.65:
                px[x, y] = (255, 206, 90, a)
            elif lum > 0.42:
                px[x, y] = (240, 152, 64, a)
            else:
                px[x, y] = (176, 82, 48, a)
    return out


def solid_backdrop_tile(im: Image.Image, bg: tuple[int, int, int, int]) -> Image.Image:
    base = Image.new("RGBA", (32, 32), bg)
    im = im.convert("RGBA")
    base.alpha_composite(im, (0, 0))
    return base


def main():
    manifest = json.loads((PACK / "manifest.json").read_text())

    # 1. Install 4 highway horizon backdrops
    print("1. Installing 4 highway horizon parallax strips...")
    horizons = [
        ("highway_horizon_perth.png", "Out of Perth Leg 1 panoramic Perth skyline horizon strip (transparent sky, 400x96)."),
        ("highway_horizon_hills.png", "Out of Perth Leg 2 panoramic Darling Range foothills horizon strip (transparent sky, 400x96)."),
        ("highway_horizon_outback.png", "Out of Perth Leg 3 panoramic Red Dirt Outback mesas horizon strip (transparent sky, 400x96)."),
        ("highway_horizon_night.png", "Out of Perth Leg 4 panoramic Nightfall outback ridge horizon strip (transparent sky, 400x96)."),
    ]
    for fname, desc in horizons:
        im = Image.open(B7 / fname).convert("RGBA")
        assert im.size == (400, 96), f"{fname}: {im.size}"
        im.save(SHEETS / fname)
        manifest["sheets"][fname] = {
            "category": "backdrop",
            "width": 400,
            "height": 96,
            "description": desc,
        }
        print(f"  installed {fname} (400x96)")

    # 2. Expand objects_fx.png to 640x800 for 6-frame slash_white_0..5 & slash_gold_0..5 + new maze tiles
    print("2. Upgrading objects_fx.png with 6-frame slash animation & gothic maze tiles...")
    ofx_old = Image.open(SHEETS / "objects_fx.png").convert("RGBA")
    ofx = Image.new("RGBA", (640, 800), (0, 0, 0, 0))
    ofx.paste(ofx_old, (0, 0))
    ofx_regs = manifest["sheets"]["objects_fx.png"]["regions"]
    manifest["sheets"]["objects_fx.png"]["width"] = 640
    manifest["sheets"]["objects_fx.png"]["height"] = 800

    for i in range(6):
        sw = Image.open(B7 / f"fx_slash_anim_f{i}.png").convert("RGBA")
        assert sw.size == (96, 96)
        sg = tint_slash_gold(sw)
        wx, wy = i * 96, 608
        gx, gy = i * 96, 704
        ofx.paste(sw, (wx, wy), sw)
        ofx.paste(sg, (gx, gy), sg)
        ofx_regs[f"slash_white_{i}"] = {
            "x": wx, "y": wy, "w": 96, "h": 96,
            "description": f"Directional melee slash frame {i + 1} (white/mint)",
        }
        ofx_regs[f"slash_gold_{i}"] = {
            "x": gx, "y": gy, "w": 96, "h": 96,
            "description": f"Directional heavy melee slash finisher frame {i + 1} (gold)",
        }

    # Replace 5 maze tiles in-place
    maze_map = [
        ("maze_wall_hall", B7 / "maze_tiles_32_f0.png", (42, 34, 68, 255)),
        ("maze_wall_cellar", B7 / "maze_tiles_32_f1.png", (36, 44, 68, 255)),
        ("maze_runner_red", B7 / "maze_tiles_32_f2.png", (0, 0, 0, 0)),
        ("maze_runner_teal", B7 / "maze_tiles_32_f3.png", (0, 0, 0, 0)),
        ("maze_runner_blue", B7 / "maze_tiles_32_f4.png", (0, 0, 0, 0)),
    ]
    for rname, src, bg in maze_map:
        r = ofx_regs[rname]
        im_t = Image.open(src).convert("RGBA")
        if bg[3] > 0:
            im_t = solid_backdrop_tile(im_t, bg)
        ofx.paste((0, 0, 0, 0), (r["x"], r["y"], r["x"] + 32, r["y"] + 32))
        ofx.paste(im_t, (r["x"], r["y"]), im_t)
        print(f"  replaced {rname} at ({r['x']}, {r['y']})")

    ofx.save(SHEETS / "objects_fx.png")
    (PACK / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("Done! objects_fx.png (640x800) and manifest.json updated.")


if __name__ == "__main__":
    main()
