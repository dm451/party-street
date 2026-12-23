# /// script
# dependencies = ["pillow"]
# ///
"""Pack PixelLab Batches 4, 5, and 6 (8-frame animated creatures, 6-frame animated torches/turbo/TV,
vehicles, combat FX, gates, and custom props) cleanly into assets/party-street/sheets/,
updating manifest.json and game/sprites/*.json.
"""

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path("/home/dylan/.gemini/antigravity-cli/brain/8ab604a4-198f-4c44-bb63-03eb01790529/scratch")
B4 = SCRATCH / "pl_batch4"
B5 = SCRATCH / "pl_batch5"
B6 = SCRATCH / "pl_batch6"
PACK = ROOT / "assets" / "party-street"
SHEETS = PACK / "sheets"
GAME_SPRITES = ROOT / "game" / "sprites"


def recolor_red_body(im: Image.Image, target_ramp: tuple[tuple, tuple, tuple]) -> Image.Image:
    """Recolor red paint pixels on the parked hatchback car into white/silver or blue
    while keeping dark outlines, rubber tires, glass windows, headlights, and trim intact.
    """
    hi, mid, lo = target_ramp
    out = im.copy().convert("RGBA")
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            # Detect warm red/crimson/salmon body paint (excluding yellow headlights & grey glass)
            if r > 90 and r > g * 1.32 and r > b * 1.25 and not (r > 210 and g > 165):
                t = max(0.0, min(1.0, (r - 95) / 145.0))
                if t < 0.5:
                    u = t * 2.0
                    c = tuple(int(lo[k] * (1 - u) + mid[k] * u) for k in range(3))
                else:
                    u = (t - 0.5) * 2.0
                    c = tuple(int(mid[k] * (1 - u) + hi[k] * u) for k in range(3))
                px[x, y] = (*c, a)
    return out


def tint_torch_mint(im: Image.Image) -> Image.Image:
    """Recolor warm orange/yellow/cream flame pixels into glowing cyan-mint for lit Dark Hall torches."""
    out = im.copy().convert("RGBA")
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            # Only flame pixels (upper-right area or warm bright orange/yellow/white)
            if (r > 180 and g > 100 and b < 170) or (y < 26 and x > 18 and r > 210 and g > 195):
                lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255.0
                if lum > 0.85:
                    px[x, y] = (232, 255, 248, a)
                elif lum > 0.62:
                    px[x, y] = (99, 239, 211, a)
                elif lum > 0.42:
                    px[x, y] = (43, 179, 155, a)
                else:
                    px[x, y] = (20, 110, 102, a)
    return out


def make_open_maze_gate(locked: Image.Image) -> Image.Image:
    """Turn the locked gothic stone archway into an open glowing mint-sealed exit archway."""
    out = locked.copy().convert("RGBA")
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            # Recolor glowing coral/red rune seal into bright mint
            if r > 135 and r > g * 1.35 and r > b * 1.15:
                lum = r / 255.0
                if lum > 0.82:
                    px[x, y] = (210, 255, 245, a)
                elif lum > 0.65:
                    px[x, y] = (99, 239, 211, a)
                else:
                    px[x, y] = (43, 179, 155, a)
            # Inside inner doorway (x=18..62, y=22..70), subtly brighten/open the bars into a mint portal glow
            elif 19 <= x <= 60 and 24 <= y <= 69:
                # Keep the central rune circle (radius 13 around 40,47), open surrounding iron bars into dark portal
                dx, dy = x - 40, y - 47
                if dx * dx + dy * dy > 165:
                    px[x, y] = (22, 34, 54, 215)
    return out


def tint_slash_gold(slash: Image.Image) -> Image.Image:
    """Create a blazing golden finisher slash from the white-and-mint melee slash."""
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


def scale_2x_crop(im: Image.Image, tw: int, th: int) -> Image.Image:
    """Integer 2x nearest-neighbor upscale, then center-place/crop into (tw, th)."""
    im2 = im.convert("RGBA").resize((im.width * 2, im.height * 2), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    # Crop or paste centered
    ox = (tw - im2.width) // 2
    oy = (th - im2.height) // 2
    canvas.paste(im2, (ox, oy), im2)
    return canvas


def main():
    manifest = json.loads((PACK / "manifest.json").read_text())

    # 1. Pack 8-frame seamless animated creature strips
    print("1. Packing 8-frame animated creature strips...")
    creatures = [
        ("goat", "creature_goat.png", 32, 32),
        ("giant_goat", "creature_giant_goat.png", 64, 64),
        ("kangaroo", "creature_kangaroo.png", 48, 48),
        ("dog", "creature_dog.png", 32, 32),
        ("spider", "creature_spider.png", 32, 32),
    ]
    for actor_id, fname, fw, fh in creatures:
        n_frames = 8
        strip = Image.new("RGBA", (fw * n_frames, fh), (0, 0, 0, 0))
        for i in range(n_frames):
            f_img = Image.open(B6 / f"creature_{actor_id}_f{i}.png").convert("RGBA")
            assert f_img.size == (fw, fh), f"{actor_id} f{i} size {f_img.size} != {(fw, fh)}"
            strip.paste(f_img, (i * fw, 0), f_img)
        strip.save(SHEETS / fname)
        manifest["sheets"][fname]["width"] = fw * n_frames
        manifest["sheets"][fname]["height"] = fh
        manifest["sheets"][fname]["cols"] = n_frames
        manifest["sheets"][fname]["rows"] = 1
        # Update Hunny sprite definition
        sp_path = GAME_SPRITES / f"{actor_id}.json"
        if sp_path.exists():
            sp = json.loads(sp_path.read_text())
            sp["frames"] = n_frames
            sp["frame_ticks"] = 6
            sp["cycle"] = list(range(n_frames))
            sp_path.write_text(json.dumps(sp, indent=2) + "\n")
        print(f"  packed {fname} ({fw*n_frames}x{fh}, {n_frames} frames)")

    # 2. Upgrade highway.png (slalom_gate, prop_reflector, 6-frame turbo_flame_0..5)
    print("2. Upgrading highway.png...")
    hwy = Image.open(SHEETS / "highway.png").convert("RGBA")
    hwy_regs = manifest["sheets"]["highway.png"]["regions"]

    gate = Image.open(B4 / "slalom_gate_c0.png").convert("RGBA")
    assert gate.size == (224, 128)
    hwy.paste((0, 0, 0, 0), (208, 128, 208 + 224, 128 + 128))
    hwy.paste(gate, (208, 128), gate)

    refl = scale_2x_crop(Image.open(B5 / "fx_32_frame_2.png"), 32, 64)
    hwy.paste((0, 0, 0, 0), (0, 464, 32, 464 + 64))
    hwy.paste(refl, (0, 464), refl)

    # Clear old 24x48 turbo flames at (448, 0) and place 6 crisp 32x32 flames at y=56, x=288..480
    hwy.paste((0, 0, 0, 0), (448, 0, 496, 48))
    for i in range(6):
        fl = Image.open(B6 / f"turbo_flame_anim_f{i}.png").convert("RGBA")
        assert fl.size == (32, 32)
        fx, fy = 288 + i * 32, 56
        hwy.paste((0, 0, 0, 0), (fx, fy, fx + 32, fy + 32))
        hwy.paste(fl, (fx, fy), fl)
        hwy_regs[f"turbo_flame_{i}"] = {
            "x": fx,
            "y": fy,
            "w": 32,
            "h": 32,
            "description": f"Car turbo boost exhaust flame frame {i + 1}",
        }
    hwy.save(SHEETS / "highway.png")
    print("  upgraded highway.png (512x544, 6-frame turbo flames + checkpoint gate + reflector)")

    # 3. Upgrade objects_fx.png (expand height to 608 for 6-frame torches & 6-frame gaming TV, plus gates/slash/bolts)
    print("3. Upgrading objects_fx.png...")
    ofx_old = Image.open(SHEETS / "objects_fx.png").convert("RGBA")
    ofx = Image.new("RGBA", (640, 608), (0, 0, 0, 0))
    ofx.paste(ofx_old, (0, 0))
    ofx_regs = manifest["sheets"]["objects_fx.png"]["regions"]
    manifest["sheets"]["objects_fx.png"]["width"] = 640
    manifest["sheets"]["objects_fx.png"]["height"] = 608

    # Maze gates
    gate_locked = Image.open(B4 / "maze_gate_locked_c3.png").convert("RGBA")
    gate_open = make_open_maze_gate(gate_locked)
    for rname, im_g in [("maze_gate_locked", gate_locked), ("maze_gate_open", gate_open)]:
        r = ofx_regs[rname]
        assert im_g.size == (r["w"], r["h"]), f"{rname} size {im_g.size} vs {r}"
        ofx.paste((0, 0, 0, 0), (r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]))
        ofx.paste(im_g, (r["x"], r["y"]), im_g)

    # Melee slash arcs (white/mint + gold finisher)
    slash_w = Image.open(B5 / "fx_slash_c0.png").convert("RGBA")
    slash_g = tint_slash_gold(slash_w)
    for rname, im_s in [("slash_white", slash_w), ("slash_gold", slash_g)]:
        r = ofx_regs[rname]
        ofx.paste((0, 0, 0, 0), (r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]))
        ofx.paste(im_s, (r["x"], r["y"]), im_s)

    # Energy bolts
    bolt_p = Image.open(B5 / "fx_32_frame_0.png").convert("RGBA")
    bolt_m = Image.open(B5 / "fx_32_frame_1.png").convert("RGBA")
    for rname, im_b in [("bolt_pink", bolt_p), ("bolt_mint", bolt_m)]:
        r = ofx_regs[rname]
        ofx.paste((0, 0, 0, 0), (r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]))
        ofx.paste(im_b, (r["x"], r["y"]), im_b)

    # 6-frame animated torches (gold unlit + mint lit) in y=480..528
    for i in range(6):
        t_gold = Image.open(B6 / f"torch_anim_f{i}.png").convert("RGBA")
        t_mint = tint_torch_mint(t_gold)
        assert t_gold.size == (48, 48)
        gx, gy = i * 48, 480
        mx, my = 288 + i * 48, 480
        ofx.paste(t_gold, (gx, gy), t_gold)
        ofx.paste(t_mint, (mx, my), t_mint)
        ofx_regs[f"torch_unlit_{i}"] = {
            "x": gx, "y": gy, "w": 48, "h": 48,
            "description": f"Flickering gold torch frame {i + 1}",
        }
        ofx_regs[f"torch_lit_{i}"] = {
            "x": mx, "y": my, "w": 48, "h": 48,
            "description": f"Flickering lit mint torch frame {i + 1}",
        }

    # 6-frame animated gaming TV in y=536..592 (also update tv_screen_0/1 in-place at old slots)
    for i in range(6):
        tv = Image.open(B6 / f"tv_gaming_anim_f{i}.png").convert("RGBA")
        assert tv.size == (96, 56)
        tx, ty = i * 96, 536
        ofx.paste(tv, (tx, ty), tv)
        ofx_regs[f"tv_screen_{i}"] = {
            "x": tx, "y": ty, "w": 96, "h": 56,
            "description": f"Frisket's gaming den live space-shooter TV frame {i + 1}",
        }
        if i == 0:
            ofx.paste((0, 0, 0, 0), (352, 240, 448, 296))
            ofx.paste(tv, (352, 240), tv)
        elif i == 1:
            ofx.paste((0, 0, 0, 0), (448, 240, 544, 296))
            ofx.paste(tv, (448, 240), tv)

    ofx.save(SHEETS / "objects_fx.png")
    print("  upgraded objects_fx.png (640x608, 6-frame torches & TV + gothic gates + slash + bolts)")

    # 4. Upgrade tiles_props.png (Cuenca bus, 3 parked cars, spikes, floor switch, suitcases, pizza, roo sign)
    print("4. Upgrading tiles_props.png...")
    props = Image.open(SHEETS / "tiles_props.png").convert("RGBA")

    bus = Image.open(B5 / "city_bus_side_c0.png").convert("RGBA")
    assert bus.size == (192, 96)
    props.paste((0, 0, 0, 0), (0, 160, 192, 256))
    props.paste(bus, (0, 160), bus)

    car_red = Image.open(B5 / "parked_car_side_c0.png").convert("RGBA")
    assert car_red.size == (96, 64)
    car_white = recolor_red_body(car_red, ((248, 244, 234), (206, 206, 222), (132, 138, 162)))
    car_blue = recolor_red_body(car_red, ((145, 194, 255), (76, 139, 212), (40, 77, 140)))

    for im_c, cx, cy in [
        (car_white, 0, 0),
        (car_blue, 0, 64),
        (car_red, 544, 160),
    ]:
        props.paste((0, 0, 0, 0), (cx, cy, cx + 96, cy + 64))
        props.paste(im_c, (cx, cy), im_c)

    tile_swaps = [
        ("spikes_up", B5 / "custom_tiles_a_frame_3.png", 128, 0),
        ("spikes_down", B5 / "custom_tiles_b_frame_0.png", 160, 0),
        ("floor_switch", B5 / "custom_tiles_b_frame_3.png", 224, 0),
        ("suitcase1", B5 / "custom_tiles_a_frame_1.png", 224, 32),
        ("suitcase2", B5 / "custom_tiles_a_frame_2.png", 256, 32),
        ("pizza", B5 / "custom_tiles_a_frame_0.png", 384, 32),
        ("roo_sign", B5 / "custom_tiles_b_frame_1.png", 416, 32),
    ]
    for label, src, tx, ty in tile_swaps:
        im_t = Image.open(src).convert("RGBA")
        assert im_t.size == (32, 32), f"{label} size {im_t.size}"
        props.paste((0, 0, 0, 0), (tx, ty, tx + 32, ty + 32))
        props.paste(im_t, (tx, ty), im_t)
        print(f"  replaced tile {label} at ({tx}, {ty})")

    props.save(SHEETS / "tiles_props.png")
    print("  upgraded tiles_props.png (640x608)")

    (PACK / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("\nAll Batches 4-6 packed cleanly! manifest.json and game/sprites/*.json updated.")


if __name__ == "__main__":
    main()
