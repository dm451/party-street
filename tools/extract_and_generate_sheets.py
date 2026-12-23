# /// script
# dependencies = ["pillow", "playwright"]
# ///
"""Isolate all used Party Street visuals into clean sprite sheets and generate
sprite sheets for every code-drawn visual (UI, HUD, FX, minigame objects,
highway sprites, spider, backdrops, and title logo).
"""

import base64
import glob
import json
import math
import os
import shutil
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_DIR = ROOT / "assets" / "lpc-archive"
PACK_DIR = ROOT / "assets" / "party-street"
SHEETS_DIR = PACK_DIR / "sheets"
ANNOTATED_DIR = PACK_DIR / "sheets_annotated"

# Palette constants matching player/graphics.js
INK = (23, 20, 46, 255)
PAPER = (255, 243, 213, 255)
GOLD = (255, 206, 90, 255)
PINK = (255, 101, 126, 255)
MINT = (99, 239, 211, 255)
BLUE = (145, 188, 255, 255)
PURPLE = (191, 154, 255, 255)


def rgba(hex_color: str) -> tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) == 6:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
    if len(h) == 8:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16))
    raise ValueError(hex_color)


def find_source_images() -> Path:
    if (ARCHIVE_DIR / "images" / "lpc_terrain.png").exists():
        return ARCHIVE_DIR / "images"
    return ROOT / "game" / "images"


def find_source_tileset() -> dict:
    p = ARCHIVE_DIR / "tilesets" / "lpc.json"
    if not p.exists():
        p = ROOT / "game" / "tilesets" / "lpc.json"
    return json.loads(p.read_text())


def find_source_catalogue() -> dict:
    p = ARCHIVE_DIR / "lpc-catalogue.json"
    if not p.exists():
        p = ROOT / "art" / "lpc-catalogue.json"
    return json.loads(p.read_text())


def classify_block(sheet_name: str, min_x: int, min_y: int) -> str:
    if sheet_name == "lpc_terrain.png":
        return "tiles_terrain"
    if sheet_name in ("lpc_walls.png", "lpc_walls2.png", "lpc_building.png"):
        return "tiles_architecture"
    if sheet_name == "lpc_floors.png":
        return "tiles_floors"
    if sheet_name == "lpc_furniture.png":
        return "tiles_furniture"
    if sheet_name in ("lpc_items.png", "lpc_street.png"):
        return "tiles_props"
    if sheet_name == "lpc_custom.png":
        if min_y < 20:
            if min_x >= 49 and 4 <= min_y <= 6:
                return "tiles_architecture"  # terracotta roof
            return "tiles_terrain"
        # cy >= 20
        if min_x >= 32 and min_y <= 21:
            return "tiles_architecture"  # airplane cabin
        if min_x >= 32 and min_x <= 39 and min_y >= 23:
            return "tiles_architecture"  # stone wall, glass doors, shutter
        if min_x == 40 and min_y == 23:
            return "tiles_floors"  # dark void floor tile
        return "tiles_props"  # bus, cars, traps, guitars, bags, pizza, signs
    if sheet_name == "party_fixtures.png":
        if min_x in (7, 8, 9, 10) and min_y == 0:
            return "tiles_furniture"  # airport benches/chairs
        if min_x in (11, 12, 13, 14, 15, 16) and min_y == 0:
            return "tiles_floors"  # airport directional floor tiles & lanes
        if min_x >= 25:
            return "tiles_props"  # stanchion, rug corner, awning, fence
        return "tiles_architecture"  # terminal storefronts, pillars, dividers
    raise ValueError(f"Unknown sheet: {sheet_name}")


def extract_tile_sheets(src_images: Path, ts: dict, cat: dict) -> tuple[dict, dict, list]:
    """Extract all 825 used non-empty tiles into 5 category tile sheets with
    multi-tile blocks preserved intact and 1-tile spacing between blocks.
    """
    sheet_info = {}
    for s in ts["sheets"]:
        im = Image.open(src_images / s["image"]).convert("RGBA")
        sheet_info[s["image"]] = (s["first"], im.width // 32, im.height // 32, im)

    tile_to_asset = {}
    for a in cat["assets"]:
        img_name = a["atlas"]
        first_sheet, cols, rows, _ = sheet_info[img_name]
        rel = a["first_tile"] - first_sheet
        ax, ay = rel % 64, rel // 64
        for dy in range(a["rows"]):
            for dx in range(a["cols"]):
                tid = first_sheet + (ay + dy) * 64 + (ax + dx)
                tile_to_asset[tid] = a["name"]

    # Collect every tile ID used in the 15 game maps + player/build code
    used = {
        38105, 38034, 38033, 38100, 38101, 35094, 35083, 32866, 34283, 2434,
        38036, 38102, 38098, 38162, 37788, 37789, 37790, 37852, 37853, 37854,
        17400, 16756, 12204, 9065,
    }
    tile_maps = defaultdict(set)
    for t in used:
        tile_maps[t].add("code")
    for p in sorted((ROOT / "game" / "maps").glob("*.json")):
        if p.stem.startswith("lib_"):
            continue
        m = json.loads(p.read_text())
        for layer in m["layers"]:
            for row in layer.get("rows", []):
                for t in map(int, row.split()):
                    if t > 0:
                        used.add(t)
                        tile_maps[t].add(p.stem)

    # Group non-empty tiles by source sheet
    by_sheet = defaultdict(dict)
    empty_tiles = []
    for t in sorted(used):
        for s in ts["sheets"]:
            first, cols, rows, im = sheet_info[s["image"]]
            k = t - first
            if 0 <= k < cols * rows:
                cx, cy = k % cols, k // cols
                crop = im.crop((cx * 32, cy * 32, cx * 32 + 32, cy * 32 + 32))
                if crop.getbbox() is None:
                    empty_tiles.append(t)
                else:
                    by_sheet[s["image"]][(cx, cy)] = (t, crop)
                break

    # Find 4-connected blocks per source sheet, splitting party_fixtures at category boundaries
    cat_blocks = defaultdict(list)
    for sname in sorted(by_sheet):
        pts = by_sheet[sname]
        # For lpc_custom.png / party_fixtures.png, prevent unrelated adjacent categories from merging
        visited = set()
        for pt in sorted(pts):
            if pt in visited:
                continue
            target_cat = classify_block(sname, pt[0], pt[1])
            stack = [pt]
            comp = []
            visited.add(pt)
            while stack:
                x, y = stack.pop()
                comp.append((x, y, pts[(x, y)][0], pts[(x, y)][1]))
                for nx, ny in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
                    if (nx, ny) in pts and (nx, ny) not in visited:
                        if classify_block(sname, nx, ny) == target_cat:
                            visited.add((nx, ny))
                            stack.append((nx, ny))
            xs = [c[0] for c in comp]
            ys = [c[1] for c in comp]
            min_x, min_y = min(xs), min(ys)
            w, h = max(xs) - min_x + 1, max(ys) - min_y + 1
            asset_names = sorted({tile_to_asset.get(c[2], sname.removesuffix(".png")) for c in comp})
            maps = sorted({m for c in comp for m in tile_maps[c[2]]})
            cat_blocks[target_cat].append({
                "source_sheet": sname,
                "src_x": min_x,
                "src_y": min_y,
                "w": w,
                "h": h,
                "assets": asset_names,
                "maps": maps,
                "cells": [(x - min_x, y - min_y, tid, crop) for x, y, tid, crop in comp],
            })

    # Pack each category sheet cleanly with shelf packing (1-tile gap between blocks)
    sheet_order = [
        ("tiles_terrain", 20),       # 640px wide
        ("tiles_architecture", 20),  # 640px wide
        ("tiles_floors", 16),        # 512px wide
        ("tiles_furniture", 20),     # 640px wide
        ("tiles_props", 20),         # 640px wide
    ]

    old_to_new = {t: 0 for t in empty_tiles}
    tileset_sheets = []
    manifest_tile_sheets = {}
    next_first = 1

    for sheet_key, cols in sheet_order:
        blocks = cat_blocks[sheet_key]
        # Sort tallest first, then widest, then name for tidy visual shelves
        blocks.sort(key=lambda b: (-b["h"], -b["w"], b["assets"][0]))

        # Shelf packing with 1-tile breathing space between blocks
        x_cur, y_cur, row_h = 0, 0, 0
        placed = []
        for b in blocks:
            bw, bh = b["w"], b["h"]
            assert bw <= cols, f"Block {b['assets']} width {bw} exceeds sheet cols {cols}"
            if x_cur > 0 and x_cur + bw > cols:
                y_cur += row_h + 1
                x_cur = 0
                row_h = 0
            placed.append((x_cur, y_cur, b))
            x_cur += bw + 1
            row_h = max(row_h, bh)

        total_rows = (y_cur + row_h) if placed else 1
        out_im = Image.new("RGBA", (cols * 32, total_rows * 32), (0, 0, 0, 0))
        sheet_blocks_meta = []
        for px, py, b in placed:
            block_tiles = []
            for dx, dy, old_tid, crop in b["cells"]:
                nx, ny = px + dx, py + dy
                out_im.paste(crop, (nx * 32, ny * 32))
                new_tid = next_first + ny * cols + nx
                old_to_new[old_tid] = new_tid
                block_tiles.append({"old_id": old_tid, "new_id": new_tid, "col": nx, "row": ny})
            sheet_blocks_meta.append({
                "x": px * 32,
                "y": py * 32,
                "w": b["w"] * 32,
                "h": b["h"] * 32,
                "cols": b["w"],
                "rows": b["h"],
                "label": ", ".join(b["assets"]),
                "source_sheet": b["source_sheet"],
                "maps": b["maps"],
                "tile_count": len(block_tiles),
            })

        filename = f"{sheet_key}.png"
        out_im.save(SHEETS_DIR / filename)
        tileset_sheets.append({
            "image": filename,
            "kind": "tiles",
            "first": next_first,
        })
        manifest_tile_sheets[filename] = {
            "category": "tiles",
            "tile_size": 32,
            "width": out_im.width,
            "height": out_im.height,
            "cols": cols,
            "rows": total_rows,
            "first_id": next_first,
            "used_tiles": sum(b["tile_count"] for b in sheet_blocks_meta),
            "blocks": sheet_blocks_meta,
        }
        next_first += cols * total_rows
        print(f"  {filename:24s} {out_im.width:4d}x{out_im.height:4d} ({cols}x{total_rows} cells, {len(placed)} blocks, {manifest_tile_sheets[filename]['used_tiles']} tiles)")

    return old_to_new, manifest_tile_sheets, tileset_sheets


def copy_character_sheets(src_images: Path) -> dict:
    """Copy the 14 existing character/NPC/animal sheets to clean semantic names."""
    mapping = [
        ("lpc_dylan.png", "char_dylan.png", "dylan", "Main cast (protagonist): Dylan — spiky brown hair, green sweater, blue jeans, dark shoes. 9 cols x 4 rows of 64x64 (rows: down, left, right, up; col 0 idle, cols 1-8 walk)."),
        ("lpc_gianni.png", "char_gianni.png", "gianni", "Main cast: Gianni — spiky black hair, bright blue collared shirt, dark grey pants, white sneakers. 9x4 of 64x64."),
        ("lpc_mary.png", "char_mary.png", "mary", "Main cast: Mary — shoulder-length brown hair, purple top, dark leggings/pants, dark shoes. 9x4 of 64x64."),
        ("lpc_missy.png", "char_missy.png", "missy", "Main cast & boss: Missy — short reddish-brown hair, red t-shirt, blue shorts, brown boots. 9x4 of 64x64."),
        ("lpc_frisket.png", "char_frisket.png", "frisket", "Main cast & boss: Frisket — blonde hair, teal/cyan shirt, brown pants, dark boots. 9x4 of 64x64."),
        ("lpc_guy.png", "npc_guy.png", "guy", "NPC traveller/commuter (male 1) — tintable clothing for airport crowds & bus queue enemies. 9x4 of 64x64."),
        ("lpc_guy2.png", "npc_guy2.png", "guy2", "NPC traveller/commuter (male 2) — tintable clothing for airport crowds & bus queue enemies. 9x4 of 64x64."),
        ("lpc_girl.png", "npc_girl.png", "girl", "NPC traveller/commuter (female) — tintable clothing for airport crowds & bus queue enemies. 9x4 of 64x64."),
        ("lpc_granny.png", "npc_granny.png", "granny", "NPC traveller/commuter (older woman with silver hair) — airport crowds, lost luggage NPC, bus queue. 9x4 of 64x64."),
        ("lpc_attendant.png", "npc_attendant.png", "attendant", "NPC airport attendant / ticket lady — airport crowds & uniform character. 9x4 of 64x64."),
        ("lpc_dog.png", "creature_dog.png", "dog", "Mitzi the dog — cute terrier/dog in Missy's backyard cutscene. 2 frames of 32x32 (facing right; flipped left in code)."),
        ("lpc_goat.png", "creature_goat.png", "goat", "Australian farm/highway goat — white farm goat enemy & road hazard. 2 frames of 32x32."),
        ("lpc_giant_goat.png", "creature_giant_goat.png", "giant_goat", "Giant Goat boss — oversized horned white goat boss at Frisket's farm. 2 frames of 64x64."),
        ("lpc_kangaroo.png", "creature_kangaroo.png", "kangaroo", "Australian kangaroo — brown kangaroo enemy in the bush & highway hazard. 2 frames of 48x48."),
    ]
    meta = {}
    for old_name, new_name, actor_id, desc in mapping:
        src = src_images / old_name
        dst = SHEETS_DIR / new_name
        shutil.copy2(src, dst)
        im = Image.open(dst)
        is_human = im.height == 256
        meta[new_name] = {
            "category": "character" if new_name.startswith("char_") else "npc" if new_name.startswith("npc_") else "creature",
            "actor_id": actor_id,
            "width": im.width,
            "height": im.height,
            "frame_w": 64 if is_human else im.height,
            "frame_h": 64 if is_human else im.height,
            "cols": 9 if is_human else 2,
            "rows": 4 if is_human else 1,
            "description": desc,
        }
        print(f"  {new_name:24s} {im.width:4d}x{im.height:4d}")
    return meta


def draw_bevel_box(im: Image.Image, ox: int, oy: int, w: int, h: int, fill: tuple, edge: tuple):
    """Draw a 9-slice source panel matching player/graphics.js box()."""
    d = ImageDraw.Draw(im)
    # Drop shadow right/bottom inside the 48x48 cell (leave 2px right, 4px bottom for shadow)
    bw, bh = w - 2, h - 4
    d.rectangle([ox + 2, oy + 4, ox + 2 + bw - 1, oy + 4 + bh - 1], fill=(23, 20, 46, 153))
    for inset, col in [(0, INK), (2, edge), (4, fill)]:
        d.rectangle([ox + inset + 4, oy + inset, ox + bw - inset - 5, oy + bh - inset - 1], fill=col)
        d.rectangle([ox + inset, oy + inset + 4, ox + bw - inset - 1, oy + bh - inset - 5], fill=col)


def draw_pixel_star(d: ImageDraw.ImageDraw, cx: int, cy: int, col: tuple, r: int):
    d.rectangle([cx - r, cy - 1, cx + r - 1, cy], fill=col)
    d.rectangle([cx - 1, cy - r, cx, cy + r - 1], fill=col)
    d.rectangle([cx - 2, cy - 2, cx + 1, cy + 1], fill=col)


def draw_heart(im: Image.Image, cx: int, cy: int, fill: tuple, outline=INK):
    """Crisp pixel heart centered in a 32x32 cell."""
    pattern = [
        "....OOOO....OOOO....",
        "..OOFFFFOOOOFFFFOO..",
        ".OFFFFFFFOOFFFFFFFO.",
        "OFFFFFFFFFFFFFFFFFHO",
        "OFFFFFFFFFFFFFFFFFFO",
        "OFFFFFFFFFFFFFFFFFFO",
        "OFFFFFFFFFFFFFFFFFFO",
        ".OFFFFFFFFFFFFFFFFO.",
        "..OFFFFFFFFFFFFFFO..",
        "...OFFFFFFFFFFFFO...",
        "....OFFFFFFFFFFO....",
        ".....OFFFFFFFFO.....",
        "......OFFFFFFO......",
        ".......OFFFFO.......",
        "........OFFO........",
        ".........OO.........",
    ]
    ox = cx - len(pattern[0]) // 2
    oy = cy - len(pattern) // 2
    hi = (min(255, fill[0] + 55), min(255, fill[1] + 55), min(255, fill[2] + 55), fill[3])
    for j, row in enumerate(pattern):
        for i, ch in enumerate(row):
            if ch == "O":
                im.putpixel((ox + i, oy + j), outline)
            elif ch == "F":
                im.putpixel((ox + i, oy + j), fill)
            elif ch == "H":
                im.putpixel((ox + i, oy + j), hi)


def draw_5star(im: Image.Image, cx: int, cy: int, fill: tuple, outline=INK, filled=True):
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rad = 12 if k % 2 == 0 else 5.5
        pts.append((cx + round(rad * math.cos(a)), cy + round(rad * math.sin(a))))
    if filled:
        d.polygon(pts, fill=fill, outline=outline)
    else:
        d.polygon(pts, fill=(33, 30, 58, 255), outline=fill)


def generate_spider_sheet() -> dict:
    """Generate creature_spider.png (64x32, 2 walk frames of 32x32)."""
    im = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for frame in range(2):
        cx = frame * 32 + 16
        cy = 18
        leg_drop = 2 if frame == 0 else -1
        # Legs
        for j in (-1, 1):
            for i in range(3):
                ly = cy - 7 + i * 5
                x0 = cx + (0 if j > 0 else -13)
                d.rectangle([x0, ly, x0 + 12, ly + 2], fill=INK)
                kx = cx + (10 + (i % 2) * 3) * j - 1
                d.rectangle([kx, ly, kx + 2, ly + 6 + (leg_drop if i % 2 == 0 else -leg_drop)], fill=INK)
        # Body
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 9], fill=INK)
        d.ellipse([cx - 7, cy - 11, cx + 7, cy - 1], fill=rgba("#593965"))
        d.ellipse([cx - 5, cy - 9, cx + 3, cy - 4], fill=rgba("#7a528a"))
        # Glowing pink eyes
        for j in (-1, 1):
            d.rectangle([cx + 4 * j - 2, cy - 3, cx + 4 * j + 1, cy], fill=PINK)
    im.save(SHEETS_DIR / "creature_spider.png")
    print(f"  {'creature_spider.png':24s} {im.width:4d}x{im.height:4d}")
    return {
        "creature_spider.png": {
            "category": "creature",
            "actor_id": "spider",
            "width": 64,
            "height": 32,
            "frame_w": 32,
            "frame_h": 32,
            "cols": 2,
            "rows": 1,
            "description": "Creepy purple-black spider enemy with glowing pink eyes in the bush, dark hall, and cellar. 2 walk frames of 32x32.",
        }
    }


def generate_ui_hud_sheet() -> dict:
    """Generate ui_hud.png (512x320) containing ALL UI panels, meters, icons, pins, hearts, stars."""
    im = Image.new("RGBA", (512, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    regions = {}

    def reg(name, x, y, w, h, desc, extra=None):
        entry = {"x": x, "y": y, "w": w, "h": h, "description": desc}
        if extra:
            entry.update(extra)
        regions[name] = entry

    # --- Row 0 (y=0): 9-Slice Panels (48x48 each, 16px border slices) ---
    panels = [
        ("panel_default", 0, rgba("#211e3a"), rgba("#67618d"), "Default HUD/menu box (9-slice, 16px corners)"),
        ("panel_dialog", 48, rgba("#1d1b36"), rgba("#9486ba"), "Dialogue box & title menu frame (9-slice, lavender edge)"),
        ("panel_gold", 96, INK, GOLD, "Gold-trimmed panel (Dylan nameplate, result box, prompts)"),
        ("panel_mint", 144, INK, MINT, "Mint-trimmed panel (Gianni nameplate, toasts, shop signs)"),
        ("panel_blue", 192, INK, BLUE, "Blue-trimmed panel (Frisket nameplate, map, keycaps, frost)"),
        ("panel_pink", 240, INK, PINK, "Pink-trimmed panel (Mary nameplate, warnings, danger)"),
        ("panel_purple", 288, INK, PURPLE, "Purple-trimmed panel (Missy nameplate)"),
        ("panel_slate", 336, INK, rgba("#758fb0"), "Airport departure board panel (steel-blue trim)"),
    ]
    for name, x, fill, edge, desc in panels:
        draw_bevel_box(im, x, 0, 48, 48, fill, edge)
        reg(name, x, 0, 48, 48, desc, {"slice": 16})

    # Active menu highlight bar (48x48 3-slice/9-slice gold bar)
    d.rectangle([384, 4, 431, 41], fill=GOLD)
    d.rectangle([384, 38, 431, 43], fill=rgba("#ee8e43"))
    d.rectangle([384, 4, 431, 5], fill=rgba("#ffe699"))
    reg("panel_menu_hi", 384, 0, 48, 48, "Selected menu row gold highlight bar", {"slice": 8})

    # --- Row 1 (y=64): 3-Slice Meters & Bars ---
    bars = [
        ("bar_track_dark", 0, INK, rgba("#43405e"), "Dark recessed meter track (3-slice horizontal)"),
        ("bar_fill_mint", 32, MINT, rgba("#a6fff0"), "Mint progress fill (dash, turbo, highway distance, search)"),
        ("bar_fill_pink", 64, PINK, rgba("#ff9ead"), "Pink HP bar fill (boss & enemy health)"),
        ("bar_fill_gold", 96, GOLD, rgba("#ffe8a3"), "Gold fill (pizza toss perfect zone)"),
        ("bar_fill_blue", 128, BLUE, rgba("#cce0ff"), "Blue fill (frost freeze countdown bar)"),
    ]
    for name, x, fill, hi, desc in bars:
        d.rectangle([x, 66, x + 31, 77], fill=INK)
        d.rectangle([x + 1, 67, x + 30, 76], fill=fill)
        d.rectangle([x + 2, 67, x + 29, 69], fill=hi)
        reg(name, x, 64, 32, 16, desc, {"slice_x": 6})

    # Pizza toss cursor needle (16x32)
    d.rectangle([164, 65, 171, 94], fill=INK)
    d.rectangle([165, 66, 170, 93], fill=PAPER)
    reg("bar_cursor", 160, 64, 16, 32, "Pizza toss timing meter moving needle")

    # Highway distance divider tick (8x24)
    d.rectangle([179, 66, 182, 85], fill=INK)
    d.rectangle([180, 67, 181, 84], fill=PAPER)
    reg("bar_divider", 176, 64, 8, 24, "Highway progress bar leg divider tick")

    # Highway lane warning pips (32x16)
    d.rectangle([194, 68, 221, 75], fill=INK)
    d.rectangle([195, 69, 220, 74], fill=MINT)
    reg("lane_pip_safe", 192, 64, 32, 16, "Highway safe lane indicator pip (mint)")
    d.rectangle([226, 68, 253, 75], fill=INK)
    d.rectangle([227, 69, 252, 74], fill=PINK)
    reg("lane_pip_danger", 224, 64, 32, 16, "Highway blocked lane indicator pip (pink)")

    # --- Row 2 (y=112): Hearts & Stars (32x32) ---
    draw_heart(im, 16, 128, PINK)
    reg("heart_full", 0, 112, 32, 32, "Full health heart (pink)")
    draw_heart(im, 48, 128, rgba("#574866"))
    reg("heart_empty", 32, 112, 32, 32, "Empty health heart (muted purple)")
    draw_5star(im, 80, 128, GOLD, filled=True)
    reg("star_full", 64, 112, 32, 32, "Filled gold star (clear rating, arcade, pizza toss)")
    draw_5star(im, 112, 128, rgba("#625274"), filled=False)
    reg("star_empty", 96, 112, 32, 32, "Unfilled empty star")

    # --- Row 3 (y=160): Pins & Directional Arrows (32x32) ---
    for idx, (name, col, desc) in enumerate([
        ("pin_gold", GOLD, "Bouncing downward pin (Dylan / default objective)"),
        ("pin_mint", MINT, "Bouncing downward pin (Gianni / airport player)"),
        ("pin_pink", PINK, "Bouncing downward pin (Mary)"),
        ("pin_purple", PURPLE, "Bouncing downward pin (Missy)"),
        ("pin_blue", BLUE, "Bouncing downward pin (Frisket / luggage objective)"),
    ]):
        cx, cy = idx * 32 + 16, 178
        d.polygon([(cx - 10, cy - 9), (cx + 10, cy - 9), (cx, cy + 4)], fill=INK)
        d.polygon([(cx - 7, cy - 7), (cx + 7, cy - 7), (cx, cy + 1)], fill=col)
        reg(name, idx * 32, 160, 32, 32, desc)

    # Off-screen objective arrows (pointing right, rotated in code)
    for idx, (name, col, desc) in enumerate([
        ("arrow_gold", GOLD, "Off-screen objective arrow pointing right (rotated in code)"),
        ("arrow_blue", BLUE, "Off-screen luggage/sidequest arrow pointing right"),
    ]):
        cx, cy = 160 + idx * 32 + 16, 176
        d.polygon([(cx - 10, cy - 12), (cx + 12, cy), (cx - 10, cy + 12), (cx - 5, cy)], fill=INK)
        d.polygon([(cx - 7, cy - 8), (cx + 9, cy), (cx - 7, cy + 8), (cx - 3, cy)], fill=col)
        reg(name, 160 + idx * 32, 160, 32, 32, desc)

    # Menu cursor & leader select chevrons
    cx, cy = 240, 176
    d.polygon([(cx - 6, cy - 7), (cx + 7, cy), (cx - 6, cy + 7)], fill=INK)
    reg("menu_cursor", 224, 160, 32, 32, "Menu selection cursor arrow (dark ink)")

    cx, cy = 272, 176
    d.polygon([(cx + 7, cy - 10), (cx - 8, cy), (cx + 7, cy + 10)], fill=INK)
    d.polygon([(cx + 5, cy - 7), (cx - 5, cy), (cx + 5, cy + 7)], fill=GOLD)
    reg("chevron_left", 256, 160, 32, 32, "Leader select left arrow")

    cx, cy = 304, 176
    d.polygon([(cx - 7, cy - 10), (cx + 8, cy), (cx - 7, cy + 10)], fill=INK)
    d.polygon([(cx - 5, cy - 7), (cx + 5, cy), (cx - 5, cy + 7)], fill=GOLD)
    reg("chevron_right", 288, 160, 32, 32, "Leader select right arrow")

    # --- Row 4 (y=208): UI Icons (32x32) ---
    # 0: Pause icon ||
    d.rectangle([9, 215, 14, 232], fill=INK)
    d.rectangle([17, 215, 22, 232], fill=INK)
    d.rectangle([10, 216, 13, 231], fill=PAPER)
    d.rectangle([18, 216, 21, 231], fill=PAPER)
    reg("icon_pause", 0, 208, 32, 32, "Pause icon (top-right corner during dialogue)")

    # 1: Airplane icon
    cx, cy = 48, 224
    d.polygon([(cx - 10, cy), (cx + 10, cy - 2), (cx + 11, cy), (cx + 10, cy + 2)], fill=PAPER)
    d.polygon([(cx - 2, cy - 1), (cx + 3, cy - 1), (cx - 3, cy - 10), (cx - 6, cy - 10)], fill=PAPER)
    d.polygon([(cx - 2, cy + 1), (cx + 3, cy + 1), (cx - 3, cy + 10), (cx - 6, cy + 10)], fill=PAPER)
    d.polygon([(cx - 8, cy), (cx - 11, cy - 5), (cx - 9, cy - 5), (cx - 6, cy)], fill=PAPER)
    d.polygon([(cx - 8, cy), (cx - 11, cy + 5), (cx - 9, cy + 5), (cx - 6, cy)], fill=PAPER)
    reg("icon_plane", 32, 208, 32, 32, "Airplane icon (airport HUD timer & map)")

    # 2: Checkmark
    d.line([(71, 225), (77, 231), (89, 216)], fill=INK, width=5)
    d.line([(72, 225), (77, 230), (88, 217)], fill=MINT, width=3)
    reg("icon_check", 64, 208, 32, 32, "Mint checkmark icon (found friends, completed pads, visited shops)")

    # 3 & 4: Exclamation marks (pink & gold)
    for idx, (name, col, desc) in enumerate([
        ("icon_excl_pink", PINK, "Pink exclamation alert (enemy attack telegraph)"),
        ("icon_excl_gold", GOLD, "Gold exclamation alert (cutscene surprise)"),
    ]):
        cx = 96 + idx * 32 + 16
        d.rectangle([cx - 3, 213, cx + 3, 226], fill=INK)
        d.rectangle([cx - 2, 214, cx + 2, 225], fill=col)
        d.rectangle([cx - 3, 228, cx + 3, 234], fill=INK)
        d.rectangle([cx - 2, 229, cx + 2, 233], fill=col)
        reg(name, 96 + idx * 32, 208, 32, 32, desc)

    # 5: Question mark (blue)
    cx = 176
    d.arc([cx - 6, 214, cx + 6, 225], 190, 35, fill=BLUE, width=3)
    d.rectangle([cx - 1, 223, cx + 1, 227], fill=BLUE)
    d.rectangle([cx - 2, 230, cx + 2, 233], fill=BLUE)
    reg("icon_quest", 160, 208, 32, 32, "Blue question mark icon (airport side-quest NPC)")

    # 6, 7, 8: Music notes (gold, pink, mint)
    for idx, (name, col, desc) in enumerate([
        ("icon_music_gold", GOLD, "Gold music note (phone ring, street music)"),
        ("icon_music_pink", PINK, "Pink music note (airplane k-pop)"),
        ("icon_music_mint", MINT, "Mint music note (Perth arrival)"),
    ]):
        ox = 192 + idx * 32
        d.rectangle([ox + 12, 214, ox + 24, 218], fill=col)
        d.rectangle([ox + 12, 214, ox + 14, 229], fill=col)
        d.rectangle([ox + 22, 214, ox + 24, 227], fill=col)
        d.ellipse([ox + 7, 226, ox + 15, 233], fill=col)
        d.ellipse([ox + 17, 224, ox + 25, 231], fill=col)
        reg(name, ox, 208, 32, 32, desc)

    # 9: Phone icon
    ox = 288
    d.rounded_rectangle([ox + 8, 216, ox + 24, 230], radius=4, fill=INK, outline=MINT, width=2)
    d.rectangle([ox + 6, 214, ox + 13, 221], fill=MINT)
    d.rectangle([ox + 19, 214, ox + 26, 221], fill=MINT)
    d.ellipse([ox + 13, 220, ox + 19, 226], fill=PAPER)
    reg("icon_phone", ox, 208, 32, 32, "Phone icon (Mary calling)")

    # 10: Dollar sign
    ox = 320
    d.rectangle([ox + 15, 213, ox + 17, 235], fill=MINT)
    d.arc([ox + 10, 216, ox + 22, 224], 90, 350, fill=MINT, width=3)
    d.arc([ox + 10, 223, ox + 22, 232], 270, 170, fill=MINT, width=3)
    reg("icon_dollar", ox, 208, 32, 32, "Dollar sign icon (finding money on Party Street)")

    # 11: Snowflake icon
    cx, cy = 368, 224
    for angle in range(0, 180, 60):
        rad = math.radians(angle)
        dx, dy = round(9 * math.cos(rad)), round(9 * math.sin(rad))
        d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=BLUE, width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=PAPER)
    reg("icon_frost", 352, 208, 32, 32, "Snowflake icon (frost freeze timer & pickup)")

    # 12: Walkway up/down arrow
    cx, cy = 400, 224
    d.rectangle([cx - 1, cy - 8, cx + 1, cy + 8], fill=PAPER)
    d.polygon([(cx, cy - 11), (cx - 5, cy - 5), (cx + 5, cy - 5)], fill=PAPER)
    d.polygon([(cx, cy + 11), (cx - 5, cy + 5), (cx + 5, cy + 5)], fill=PAPER)
    reg("icon_walkway_arrows", 384, 208, 32, 32, "Bi-directional moving walkway arrows")

    # --- Row 5 (y=256): Map Dots & Highway Gate Rings ---
    for idx, (name, col, desc) in enumerate([
        ("map_dot_mint", MINT, "Map dot (player position)"),
        ("map_dot_blue", BLUE, "Map dot (lost luggage / side quest)"),
        ("map_dot_gold", GOLD, "Map dot (friends / exit / maze objectives)"),
    ]):
        cx, cy = idx * 16 + 8, 264
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=INK)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=col)
        reg(name, idx * 16, 256, 16, 16, desc)

    # Highway gate rings (32x32)
    d.ellipse([68, 260, 92, 284], outline=rgba("#797699"), width=3)
    reg("gate_ring_off", 64, 256, 32, 32, "Highway HUD uncollected gate ring")
    d.ellipse([100, 260, 124, 284], outline=MINT, width=3)
    draw_pixel_star(d, 112, 272, GOLD, 5)
    reg("gate_ring_on", 96, 256, 32, 32, "Highway HUD collected gate ring with star")

    im.save(SHEETS_DIR / "ui_hud.png")
    print(f"  {'ui_hud.png':24s} {im.width:4d}x{im.height:4d} ({len(regions)} sprites)")
    return {
        "ui_hud.png": {
            "category": "ui",
            "width": im.width,
            "height": im.height,
            "regions": regions,
        }
    }


def generate_objects_fx_sheet() -> dict:
    """Generate objects_fx.png (640x512) for ALL code-drawn gameplay objects, hazards, and FX."""
    im = Image.new("RGBA", (640, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    regions = {}

    def reg(name, x, y, w, h, desc):
        regions[name] = {"x": x, "y": y, "w": w, "h": h, "description": desc}

    # --- Row 0 (y=0): Garden & Trap Hazards ---
    def draw_blade(ox, oy, hub_col, angle_off=0.0):
        cx, cy = ox + 24, oy + 24
        for j in range(8):
            a = angle_off + j * math.pi / 4
            p1 = (cx + round(19 * math.sin(a)), cy - round(19 * math.cos(a)))
            p2 = (cx + round(7 * math.cos(a) + 9 * math.sin(a)), cy + round(7 * math.sin(a) - 9 * math.cos(a)))
            d.polygon([p1, p2, (cx, cy)], fill=PAPER, outline=INK)
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=INK)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=hub_col)

    draw_blade(0, 0, PINK, 0.0)
    reg("sawblade_0", 0, 0, 48, 48, "Spinning garden sawblade frame 1 (pink hub)")
    draw_blade(48, 0, PINK, math.pi / 8)
    reg("sawblade_1", 48, 0, 48, 48, "Spinning garden sawblade frame 2 (rotated teeth)")
    draw_blade(96, 0, BLUE, 0.0)
    reg("sawblade_frozen", 96, 0, 48, 48, "Frozen garden sawblade (blue hub when frost active)")

    # Garden numbered floor pads (48x48)
    for idx, (name, col, desc) in enumerate([
        ("pad_idle", rgba("#9a99ae"), "Garden floor pad — inactive (grey)"),
        ("pad_active", GOLD, "Garden floor pad — next target (gold)"),
        ("pad_done", MINT, "Garden floor pad — activated/safe zone (mint)"),
    ]):
        cx, cy = 144 + idx * 48 + 24, 24
        if name == "pad_done":
            d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=MINT, width=2)
        d.ellipse([cx - 19, cy - 15, cx + 19, cy + 15], fill=INK)
        d.ellipse([cx - 16, cy - 15, cx + 16, cy + 11], fill=col)
        reg(name, 144 + idx * 48, 0, 48, 48, desc)

    # Frost pickup orb (48x48)
    cx, cy = 312, 24
    d.ellipse([cx - 21, cy - 21, cx + 21, cy + 21], fill=(110, 229, 255, 70))
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=INK)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=MINT, width=2)
    for angle in range(0, 180, 60):
        rad = math.radians(angle)
        dx, dy = round(8 * math.cos(rad)), round(8 * math.sin(rad))
        d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=BLUE, width=2)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=PAPER)
    reg("frost_pickup", 288, 0, 48, 48, "Garden frost/snowflake bonus pickup orb")

    # Laser gate emitters (32x32)
    for idx, (name, col, desc) in enumerate([
        ("laser_emitter_off", MINT, "Garden laser gate post (safe/standby)"),
        ("laser_emitter_on", PINK, "Garden laser gate post (active/firing)"),
    ]):
        ox = 336 + idx * 32
        d.rectangle([ox + 9, 11, ox + 23, 21], fill=INK)
        d.rectangle([ox + 12, 14, ox + 20, 18], fill=col)
        reg(name, ox, 0, 32, 32, desc)

    # Laser beams (16x64)
    d.rectangle([404, 0, 411, 63], fill=(255, 206, 90, 145))
    d.rectangle([407, 0, 408, 63], fill=PAPER)
    reg("laser_beam_warn", 400, 0, 16, 64, "Laser gate warning beam (gold)")
    d.rectangle([420, 0, 427, 63], fill=PINK)
    d.rectangle([423, 0, 424, 63], fill=PAPER)
    reg("laser_beam_on", 416, 0, 16, 64, "Laser gate active lethal beam (pink/white)")

    # Blade rail segment (32x16)
    d.rectangle([448, 7, 479, 8], fill=(23, 20, 46, 110))
    reg("blade_rail", 448, 0, 32, 16, "Sawblade ground track rail tile")

    # Spike trap warning/active rings (48x48)
    d.ellipse([487, 7, 521, 41], outline=GOLD, width=2)
    reg("trap_ring_warn", 480, 0, 48, 48, "Spike trap warning ring (gold)")
    d.ellipse([535, 7, 569, 41], outline=PINK, width=2)
    reg("trap_ring_active", 528, 0, 48, 48, "Spike trap active danger ring (pink)")

    # --- Row 1 (y=64): Maze Objects ---
    def draw_web(ox, oy, col, lw):
        cx, cy = ox + 40, oy + 28
        for i in range(8):
            a = i * math.pi / 4
            x2 = cx + round(36 * math.cos(a))
            y2 = cy + round(36 * math.sin(a) * 0.64)
            d.line([(cx, cy), (x2, y2)], fill=col, width=lw)
            a_next = (i + 1) * math.pi / 4
            for rad in (11, 21, 31):
                p1 = (cx + round(rad * math.cos(a)), cy + round(rad * math.sin(a) * 0.64))
                pm = (cx + round(rad * 0.85 * math.cos((a + a_next) / 2)), cy + round(rad * 0.85 * math.sin((a + a_next) / 2) * 0.64))
                p2 = (cx + round(rad * math.cos(a_next)), cy + round(rad * math.sin(a_next) * 0.64))
                d.line([p1, pm, p2], fill=col, width=lw)

    draw_web(0, 64, rgba("#e8dcffb8"), 2)
    reg("spiderweb", 0, 64, 80, 56, "Hall maze spiderweb obstacle (lavender-white)")
    draw_web(80, 64, PINK, 3)
    reg("spiderweb_near", 80, 64, 80, 56, "Spiderweb highlighted pink when player is close enough to cut")

    # Gold key (32x32)
    cx, cy = 192, 80
    d.ellipse([cx - 7, cy - 13, cx + 7, cy + 1], outline=INK, width=5)
    d.ellipse([cx - 6, cy - 12, cx + 6, cy], outline=GOLD, width=3)
    d.rectangle([cx - 3, cy - 1, cx + 3, cy + 14], fill=INK)
    d.rectangle([cx - 2, cy, cx + 2, cy + 13], fill=GOLD)
    d.rectangle([cx + 1, cy + 7, cx + 9, cy + 11], fill=GOLD)
    d.rectangle([cx + 1, cy + 3, cx + 7, cy + 6], fill=GOLD)
    reg("key_gold", 176, 64, 32, 32, "Golden key pickup (Missing Missy hall maze)")

    # Torch / Lamp unlit & lit (32x48)
    for idx, (name, col, desc) in enumerate([
        ("torch_unlit", GOLD, "Unlit/collectible torch or wall lamp (gold flame)"),
        ("torch_lit", MINT, "Lit lamp / activated beacon (mint flame)"),
    ]):
        cx, cy = 208 + idx * 32 + 16, 88
        d.rectangle([cx - 5, cy - 2, cx + 5, cy + 15], fill=INK)
        d.rectangle([cx - 3, cy, cx + 3, cy + 13], fill=rgba("#6e5344"))
        d.ellipse([cx - 9, cy - 18, cx + 9, cy + 4], fill=col)
        draw_pixel_star(d, cx, cy - 6, PAPER, 6)
        reg(name, 208 + idx * 32, 64, 32, 48, desc)

    # Maze barred exit gate (80x72)
    for idx, (name, col, desc) in enumerate([
        ("maze_gate_locked", PINK, "Locked maze exit barred gate (pink)"),
        ("maze_gate_open", MINT, "Unlocked maze exit gate (mint)"),
    ]):
        ox = 288 + idx * 80
        draw_bevel_box(im, ox + 4, 68, 72, 64, INK, col)
        for i in range(-2, 3):
            d.rectangle([ox + 40 + i * 11, 77, ox + 43 + i * 11, 124], fill=col)
        reg(name, ox, 64, 80, 72, desc)

    # Maze wall tops & carpet junction runners (32x32)
    for idx, (name, body, top, desc) in enumerate([
        ("maze_wall_hall", rgba("#544158"), rgba("#ac7980"), "Hall maze wall top cap tile (purple-brown)"),
        ("maze_wall_cellar", rgba("#39405b"), rgba("#7584a2"), "Cellar maze wall top cap tile (slate blue)"),
    ]):
        ox = 464 + idx * 32
        d.rectangle([ox, 64, ox + 31, 95], fill=INK)
        d.rectangle([ox + 1, 65, ox + 30, 94], fill=body)
        d.rectangle([ox + 1, 65, ox + 30, 67], fill=top)
        reg(name, ox, 64, 32, 32, desc)

    for idx, (name, fill, trim, desc) in enumerate([
        ("maze_runner_red", rgba("#823e59"), GOLD, "Hall maze west-wing red/gold carpet runner tile"),
        ("maze_runner_teal", rgba("#32665e"), GOLD, "Hall maze east-wing teal/gold carpet runner tile"),
        ("maze_runner_blue", rgba("#365985"), BLUE, "Cellar maze blue carpet runner tile"),
    ]):
        ox = 528 + idx * 32
        d.rectangle([ox, 66, ox + 31, 93], fill=trim)
        d.rectangle([ox + 2, 68, ox + 29, 91], fill=fill)
        for i in range(6, 28, 8):
            d.rectangle([ox + i, 78, ox + i + 3, 81], fill=trim)
        reg(name, ox, 64, 32, 32, desc)

    # --- Row 2 (y=144): Pizza Base, Bush Flags, Flag Rings ---
    # Pizza base (176x88)
    cx, cy = 88, 192
    d.ellipse([cx - 81, cy - 31, cx + 81, cy + 41], fill=rgba("#502e31"))
    d.ellipse([cx - 81, cy - 34, cx + 81, cy + 34], fill=rgba("#cf7f46"))
    d.ellipse([cx - 76, cy - 34, cx + 76, cy + 28], fill=rgba("#ffdc8b"))
    d.ellipse([cx - 67, cy - 28, cx + 67, cy + 22], fill=rgba("#d45136"))
    reg("pizza_base", 0, 144, 176, 88, "McMartin pizza crust & tomato sauce base for the toss minigame")

    # Bush flags (48x64)
    for idx, (name, col, desc) in enumerate([
        ("flag_gold", GOLD, "Australian bush checkpoint flag (unclaimed gold)"),
        ("flag_mint", MINT, "Australian bush checkpoint flag (captured mint)"),
    ]):
        ox = 192 + idx * 48
        px, py = ox + 12, 204
        d.rectangle([px - 3, py - 53, px + 2, py], fill=INK)
        d.rectangle([px - 1, py - 52, px, py - 1], fill=PAPER)
        d.polygon([(px + 1, py - 52), (px + 30, py - 43), (px + 1, py - 34)], fill=col, outline=INK)
        reg(name, ox, 144, 48, 64, desc)

    # Bush flag capture rings (88x88)
    for idx, (name, col, w_ring, desc) in enumerate([
        ("flag_ring_base", INK, 6, "Bush flag ground capture ring track (dark ink)"),
        ("flag_ring_gold", GOLD, 4, "Bush flag capture ring progress (gold)"),
        ("flag_ring_mint", MINT, 4, "Bush flag capture ring completed (mint)"),
    ]):
        ox = 288 + idx * 88
        d.ellipse([ox + 5, 149, ox + 83, 227], outline=col, width=w_ring)
        reg(name, ox, 144, 88, 88, desc)

    # --- Row 2.5 (y=240): Luggage Cart, Moving Walkway, Seated Legs, TV Screen, Bush Hazard ---
    # Luggage cart (112x48, facing right; flipped horizontally for left)
    ox, oy = 0, 240
    d.ellipse([ox + 12, oy + 35, ox + 100, oy + 47], fill=(23, 20, 46, 85))
    for j in range(3):
        d.rectangle([ox + 12 + 30 * j, oy + 32, ox + 22 + 30 * j, oy + 42], fill=INK)
        d.rectangle([ox + 15 + 30 * j, oy + 35, ox + 19 + 30 * j, oy + 39], fill=rgba("#706b85"))
    d.rectangle([ox + 8, oy + 26, ox + 104, oy + 35], fill=INK)
    d.rectangle([ox + 10, oy + 28, ox + 102, oy + 33], fill=GOLD)
    d.rectangle([ox + 96, oy + 4, ox + 102, oy + 30], fill=INK)
    d.rectangle([ox + 98, oy + 6, ox + 100, oy + 28], fill=rgba("#8b8ea3"))
    reg("luggage_cart", 0, 240, 112, 48, "Airport runaway luggage cart chassis (wheels, flatbed, push handle)")

    # Moving walkway conveyor belt tiles (64x32, 2 frames)
    for f in range(2):
        ox = 128 + f * 64
        d.rectangle([ox + 6, 240, ox + 57, 271], fill=rgba("#44465c"))
        d.rectangle([ox + 9, 240, ox + 54, 271], fill=rgba("#62687a"))
        for row_y in range(0, 32, 16):
            yy = 240 + (row_y + f * 8) % 32
            d.rectangle([ox + 9, yy, ox + 54, min(271, yy + 1)], fill=rgba("#818a9b"))
        reg(f"walkway_{f}", ox, 240, 64, 32, f"Airport moving walkway conveyor tile frame {f + 1}")

    # Seated legs (side-facing right, and front-facing) 32x32
    ox, oy = 272, 240
    # Side seated legs (matching seated() in scenes.js)
    cx, cy = ox + 12, oy + 12
    d.rectangle([cx, cy - 2, cx + 13, cy + 4], fill=INK)
    d.rectangle([cx + 7, cy + 2, cx + 13, cy + 13], fill=INK)
    d.rectangle([cx + 8, cy + 2, cx + 11, cy + 9], fill=rgba("#363758"))
    d.rectangle([cx + 8, cy + 10, cx + 16, cy + 13], fill=rgba("#191727"))
    d.rectangle([cx - 6, cy - 3, cx + 9, cy + 4], fill=INK)
    d.rectangle([cx - 4, cy - 2, cx + 8, cy + 2], fill=rgba("#404466"))
    d.rectangle([cx - 2, cy - 1, cx + 7, cy], fill=rgba("#626481"))
    d.rectangle([cx + 3, cy + 2, cx + 9, cy + 13], fill=INK)
    d.rectangle([cx + 4, cy + 3, cx + 7, cy + 9], fill=rgba("#383959"))
    d.rectangle([cx + 3, cy + 11, cx + 13, cy + 15], fill=rgba("#171529"))
    d.rectangle([cx + 5, cy + 12, cx + 11, cy + 13], fill=rgba("#635d69"))
    reg("seated_legs_side", 272, 240, 32, 32, "Seated character bent knees & shoes (side view, flipped for left)")

    ox, oy = 304, 240
    cx, cy = ox + 16, oy + 14
    for lx in (-9, 2):
        d.rectangle([cx + lx, cy - 3, cx + lx + 7, cy + 3], fill=INK)
        d.rectangle([cx + lx + 1, cy - 2, cx + lx + 6, cy + 1], fill=rgba("#494868"))
    reg("seated_legs_front", 304, 240, 32, 32, "Seated character knees (front view, airplane seats)")

    # Frisket's gaming den animated TV screen (96x56, 2 frames)
    for f in range(2):
        ox = 352 + f * 96
        d.rectangle([ox + 3, 243, ox + 92, 292], fill=rgba("#282550"))
        for i, col in enumerate([PINK, MINT, GOLD, BLUE]):
            bx = ox + 8 + ((i * 15 + f * 30) % 67)
            d.rectangle([bx, 250 + i * 10, bx + 13, 254 + i * 10], fill=col)
        reg(f"tv_screen_{f}", ox, 240, 96, 56, f"Frisket's gaming den animated TV display frame {f + 1}")

    # Bush red trail hazard warning stripe (96x40)
    ox, oy = 544, 240
    d.rectangle([ox, oy + 1, ox + 95, oy + 38], fill=(249, 73, 85, 95))
    d.rectangle([ox, oy + 1, ox + 60, oy + 4], fill=PINK)
    d.rectangle([ox, oy + 35, ox + 60, oy + 38], fill=PINK)
    reg("hazard_stripe_warn", 544, 240, 96, 40, "Australian bush red trail hazard warning strip")

    # --- Row 3 (y=304): Combat FX, Projectiles, Slash Arcs, Rings, Shields ---
    # Bolts (32x32)
    for idx, (name, col, desc) in enumerate([
        ("bolt_pink", PINK, "Enemy energy bolt projectile (pink with white star core)"),
        ("bolt_mint", MINT, "Reflected player energy bolt projectile (mint)"),
    ]):
        cx, cy = idx * 32 + 16, 320
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=INK)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=col)
        draw_pixel_star(d, cx, cy, PAPER, 5)
        reg(name, idx * 32, 304, 32, 32, desc)

    # Melee slash arcs (96x96)
    for idx, (name, outer, inner, desc) in enumerate([
        ("slash_white", PAPER, MINT, "Player melee slash arc (combo hit 1 & 2, white/mint)"),
        ("slash_gold", GOLD, PAPER, "Player heavy melee slash arc (combo finisher 3, gold)"),
    ]):
        ox = 64 + idx * 96
        d.arc([ox + 8, 312, ox + 88, 392], 10, 260, fill=outer, width=6)
        d.arc([ox + 15, 319, ox + 81, 385], 35, 210, fill=inner, width=3)
        reg(name, ox, 304, 96, 96, desc)

    # Shockwave ring (96x96)
    d.ellipse([262, 310, 346, 394], outline=PAPER, width=2)
    d.ellipse([264, 312, 344, 392], outline=PINK, width=6)
    reg("shockwave_ring", 256, 304, 96, 96, "Boss expanding circular shockwave ring (pink/white)")

    # Blue barrier shield (96x96)
    d.ellipse([359, 311, 441, 393], fill=(145, 188, 255, 32), outline=BLUE, width=4)
    d.arc([356, 308, 444, 396], 0, 70, fill=PAPER, width=2)
    reg("shield_blue", 352, 304, 96, 96, "Ticket attendant protective blue energy shield")

    # Team burst ring (96x96)
    d.ellipse([456, 312, 536, 392], outline=MINT, width=6)
    reg("team_burst", 448, 304, 96, 96, "Party team-strike mint burst ring")

    # Enemy attack telegraph ring (96x96)
    d.ellipse([552, 312, 632, 392], outline=PINK, width=4)
    reg("tell_ring_pink", 544, 304, 96, 96, "Enemy melee/wave attack telegraph warning circle")

    # --- Row 4 (y=416): Dash Lane, Badges, Sparks, Particles, Shadows ---
    # Dash telegraph lane (128x32)
    d.rectangle([0, 420, 127, 443], fill=(255, 52, 91, 112))
    d.rectangle([0, 431, 127, 432], fill=PINK)
    reg("tell_dash_lane", 0, 416, 128, 32, "Enemy charge/dash telegraph lane (rotated & stretched)")

    # Tag sprint badge (48x48)
    cx, cy = 168, 440
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=BLUE, width=3)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=INK)
    reg("tag_badge", 144, 416, 48, 48, "Airport tag-sprint numbered checkpoint badge")

    # Lost bag target ring (48x48)
    d.ellipse([195, 419, 237, 461], outline=BLUE, width=3)
    reg("bag_ring_blue", 192, 416, 48, 48, "Airport lost luggage target ring (blue)")

    # Goal target ring (48x48)
    d.ellipse([243, 419, 285, 461], outline=GOLD, width=2)
    reg("goal_ring_gold", 240, 416, 48, 48, "Generic golden objective target ring")

    # Boss floor volley badges (32x32)
    d.ellipse([291, 419, 317, 445], fill=INK, outline=MINT, width=2)
    d.line([(298, 433), (303, 438), (311, 426)], fill=MINT, width=3)
    reg("floor_badge_safe", 288, 416, 32, 32, "Boss floor volley safe lane checkmark badge (mint)")

    d.ellipse([323, 419, 349, 445], fill=INK, outline=PINK, width=2)
    d.rectangle([335, 424, 337, 434], fill=PINK)
    d.rectangle([335, 437, 337, 439], fill=PINK)
    reg("floor_badge_danger", 320, 416, 32, 32, "Boss floor volley danger lane exclamation badge (pink)")

    # 4-color star sparks (16x16)
    for idx, (name, col, desc) in enumerate([
        ("spark_gold", GOLD, "Gold 4-point sparkle/hit spark"),
        ("spark_mint", MINT, "Mint 4-point dash/win spark"),
        ("spark_pink", PINK, "Pink 4-point damage/boss spark"),
        ("spark_paper", PAPER, "Cream-white 4-point highlight sparkle"),
    ]):
        ox = 368 + idx * 16
        draw_pixel_star(d, ox + 8, 424, col, 6)
        reg(name, ox, 416, 16, 16, desc)

    # Ambient particles (16x16)
    d.ellipse([435, 419, 444, 430], fill=(255, 247, 218, 140))
    reg("steam_puff", 432, 416, 16, 16, "Kitchen cooking steam puff particle")
    d.rectangle([451, 422, 460, 423], fill=(196, 255, 252, 130))
    d.rectangle([449, 425, 453, 426], fill=(203, 255, 255, 110))
    reg("water_ripple", 448, 416, 16, 16, "Water shimmer ripple particle")
    d.rectangle([471, 422, 472, 425], fill=(194, 244, 255, 205))
    reg("water_drop", 464, 416, 16, 16, "Fountain spray water droplet")
    d.rectangle([486, 422, 489, 425], fill=(255, 245, 153, 225))
    reg("ember", 480, 416, 16, 16, "Fireplace rising ember particle")
    d.rectangle([503, 419, 504, 428], fill=(221, 247, 255, 115))
    reg("rain_drop", 496, 416, 16, 16, "Garden rain streak particle")
    d.rectangle([516, 422, 522, 425], fill=(255, 219, 132, 130))
    reg("bush_leaf", 512, 416, 16, 16, "Australian bush blowing dust/leaf particle")

    # Hostile baggage marker (16x16)
    d.polygon([(547, 420), (557, 420), (552, 428)], fill=INK)
    d.polygon([(549, 421), (555, 421), (552, 426)], fill=PINK)
    reg("bag_marker_pink", 544, 416, 16, 16, "Hostile runaway baggage pink warning triangle")

    # Ground shadows & speaker highlight ellipses (48x16)
    d.ellipse([376, 451, 408, 461], fill=(23, 16, 38, 97))
    reg("shadow_actor", 368, 448, 48, 16, "Soft ground contact shadow under characters & animals")
    for idx, (name, col, x, y, desc) in enumerate([
        ("shadow_gold", GOLD, 416, 448, "Active speaker ground halo (Dylan - gold)"),
        ("shadow_mint", MINT, 464, 448, "Active speaker ground halo (Gianni - mint)"),
        ("shadow_pink", PINK, 512, 448, "Active speaker ground halo (Mary - pink)"),
        ("shadow_purple", PURPLE, 560, 448, "Active speaker ground halo (Missy - purple)"),
        ("shadow_blue", BLUE, 560, 464, "Active speaker ground halo (Frisket - blue)"),
    ]):
        d.ellipse([x + 5, y + 2, x + 43, y + 14], fill=(col[0], col[1], col[2], 170))
        reg(name, x, y, 48, 16, desc)

    im.save(SHEETS_DIR / "objects_fx.png")
    print(f"  {'objects_fx.png':24s} {im.width:4d}x{im.height:4d} ({len(regions)} sprites)")
    return {
        "objects_fx.png": {
            "category": "objects_fx",
            "width": im.width,
            "height": im.height,
            "regions": regions,
        }
    }


def generate_highway_sheet() -> dict:
    """Generate highway.png (512x544) for ALL Out of Perth highway sprites."""
    im = Image.new("RGBA", (512, 544), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    regions = {}

    def reg(name, x, y, w, h, desc):
        regions[name] = {"x": x, "y": y, "w": w, "h": h, "description": desc}

    def draw_car(ox, oy, braking: bool):
        # Origin matches road.js drawRoad car local coords (cx=72, cy=96 inside 144x112)
        cx, cy = ox + 72, oy + 96
        for tx in (-55, 39):
            d.rectangle([cx + tx, cy - 31, cx + tx + 15, cy + 6], fill=INK)
        d.rectangle([cx - 48, cy - 89, cx + 47, cy - 34], fill=INK)
        d.rectangle([cx - 43, cy - 85, cx + 42, cy - 37], fill=PINK)
        d.rectangle([cx - 39, cy - 79, cx + 38, cy - 45], fill=INK)
        d.rectangle([cx - 34, cy - 75, cx + 33, cy - 49], fill=rgba("#6193b1"))
        d.rectangle([cx - 60, cy - 51, cx + 59, cy - 7], fill=INK)
        d.rectangle([cx - 56, cy - 46, cx + 55, cy - 12], fill=rgba("#cd3f53"))
        d.rectangle([cx - 54, cy - 46, cx + 53, cy - 40], fill=PINK)
        for lx in (-50, 29):
            d.rectangle([cx + lx, cy - 37, cx + lx + 20, cy - 27], fill=INK)
            d.rectangle([cx + lx + 2, cy - 35, cx + lx + 18, cy - 29], fill=PINK if braking else PAPER)
        d.rectangle([cx - 62, cy - 19, cx + 61, cy - 9], fill=INK)
        d.rectangle([cx - 58, cy - 17, cx + 57, cy - 13], fill=rgba("#88859a"))
        d.rectangle([cx - 23, cy - 30, cx + 22, cy - 13], fill=GOLD)

    draw_car(0, 0, False)
    reg("car_normal", 0, 0, 144, 112, "Player red hatchback car (rear view, normal taillights; license plate center blank for driver initials)")
    draw_car(144, 0, True)
    reg("car_brake", 144, 0, 144, 112, "Player red hatchback car (rear view, pink brake lights glowing)")

    # Car ground shadow (144x40)
    d.ellipse([291, 4, 429, 36], fill=(23, 20, 46, 119))
    reg("car_shadow", 288, 0, 144, 40, "Car ground shadow oval")

    # Turbo exhaust flames (24x48 x 2)
    for f, length in enumerate([26, 40]):
        ox = 448 + f * 24
        d.polygon([(ox + 4, 2), (ox + 20, 2), (ox + 12, 2 + length)], fill=GOLD)
        d.polygon([(ox + 8, 2), (ox + 16, 2), (ox + 12, 2 + length // 2)], fill=PAPER)
        reg(f"turbo_flame_{f}", ox, 0, 24, 48, f"Car turbo boost exhaust flame frame {f + 1}")

    # Slipstream shield bubble (192x192)
    cx, cy = 96, 224
    d.ellipse([cx - 87, cy - 83, cx + 87, cy + 83], fill=(102, 230, 255, 69))
    d.ellipse([cx - 85, cy - 85, cx + 85, cy + 85], outline=MINT, width=3)
    for i in range(12):
        a = i * math.pi / 6
        draw_pixel_star(d, cx + round(85 * math.sin(a)), cy + round(84 * math.cos(a)), PAPER, 3)
    reg("slipstream_shield", 0, 128, 192, 192, "Slipstream turbo shield bubble with orbiting stars around the car")

    # Slalom boost gate arch (224x128)
    cx, cy = 320, 244
    d.arc([cx - 101, cy - 101, cx + 101, cy + 101], 180, 360, fill=INK, width=13)
    d.arc([cx - 98, cy - 98, cx + 98, cy + 98], 180, 360, fill=MINT, width=7)
    d.arc([cx - 95, cy - 95, cx + 95, cy + 95], 180, 360, fill=PAPER, width=2)
    draw_pixel_star(d, cx, cy - 100, GOLD, 10)
    reg("slalom_gate", 208, 128, 224, 128, "Highway green/mint slalom boost gate arch with gold top star")

    # Pickup aura circle (80x80)
    d.ellipse([437, 133, 507, 203], fill=MINT)
    d.ellipse([441, 137, 503, 199], outline=PAPER, width=2)
    reg("pickup_aura", 432, 128, 80, 80, "Mint glowing halo disc behind highway fuel & pizza pickups")

    # --- Bottom Row (y=336..528): Roadside Scenery Props (zero overlap with y=128..320!) ---
    # Reflector post (32x64 @ 0,464)
    cx, by = 16, 526
    d.rectangle([cx - 3, by - 50, cx + 2, by], fill=INK)
    d.rectangle([cx - 6, by - 50, cx + 5, by - 36], fill=GOLD)
    reg("prop_reflector", 0, 464, 32, 64, "Roadside yellow-topped highway reflector post")

    # Perth streetlight (64x176 @ 48,352 — arm pointing right; flipped for right roadside)
    bx, by = 56, 526
    d.rectangle([bx - 3, by - 170, bx + 3, by], fill=INK)
    d.rectangle([bx, by - 170, bx + 48, by - 162], fill=INK)
    d.rectangle([bx + 22, by - 162, bx + 48, by - 155], fill=PAPER)
    reg("prop_streetlight", 48, 352, 64, 176, "Perth highway streetlight pole (arm pointing right, flipped on opposite side)")

    # Outback red rock formation (112x64 @ 128,464)
    cx, by = 184, 526
    d.ellipse([cx - 43, by - 36, cx + 43, by + 4], fill=rgba("#874545"))
    d.ellipse([cx - 35, by - 42, cx + 15, by - 10], fill=rgba("#b45537"))
    reg("prop_rock", 128, 464, 112, 64, "Red Dirt outback roadside boulder formation")

    # Eucalyptus gum tree — Day & Dusk (128x192 each @ 256,336 & 384,336)
    for idx, (name, c_dark, c_light, desc) in enumerate([
        ("prop_tree_day", rgba("#435749"), rgba("#768548"), "Australian eucalyptus gum tree roadside prop (daytime)"),
        ("prop_tree_dusk", rgba("#313040"), rgba("#51505a"), "Australian eucalyptus gum tree roadside prop (dusk/nightfall)"),
    ]):
        cx, by = 256 + idx * 128 + 64, 526
        d.rectangle([cx - 7, by - 129, cx + 8, by], fill=rgba("#613e43"))
        d.ellipse([cx - 56, by - 186, cx + 56, by - 78], fill=c_dark)
        d.ellipse([cx - 61, by - 188, cx + 23, by - 124], fill=c_light)
        reg(name, 256 + idx * 128, 336, 128, 192, desc)

    im.save(SHEETS_DIR / "highway.png")
    print(f"  {'highway.png':24s} {im.width:4d}x{im.height:4d} ({len(regions)} sprites)")
    return {
        "highway.png": {
            "category": "highway",
            "width": im.width,
            "height": im.height,
            "regions": regions,
        }
    }


def extract_procedural_backdrops_and_logo() -> dict:
    """Render the exact procedural title logo, title backdrops, terrace, ending
    skyline, and highway skies via headless Chromium so there is zero visual drift.
    """
    html_path = ROOT / "dist" / "Party Street.html"
    assert html_path.exists(), "dist/Party Street.html must exist to capture existing procedural art"

    outputs = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM")
            or next(iter(glob.glob("/nix/store/*/bin/chromium")), None)
        )
        page = browser.new_page(viewport={"width": 800, "height": 480})
        page.goto(html_path.resolve().as_uri() + "#test")
        page.wait_for_function("!!window.test")

        images_b64 = page.evaluate("""() => {
          const out = {};
          // 1. Street signs logo (180x92)
          out['title_logo.png'] = streetSigns.toDataURL('image/png');
          // 2. Three title landscapes (400x240)
          out['backdrop_cuenca.png'] = landscape(0).toDataURL('image/png');
          out['backdrop_airport.png'] = landscape(1).toDataURL('image/png');
          out['backdrop_outback.png'] = landscape(2).toDataURL('image/png');

          // 3. Title foreground cobblestone terrace + dark footer (400x60 -> drawn at 2x = 800x120 at y=360)
          {
            const c = document.createElement('canvas');
            c.width = 400; c.height = 60;
            const ctx = c.getContext('2d');
            const b = (x,y,w,h,col) => { ctx.fillStyle = col; ctx.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h)); };
            b(0, 0, 400, 60, '#443154');
            b(0, 0, 400, 2, '#ffb769');
            for (let i = 0; i < 5; i++) {
              b(0, 5 + i * 7, 400, 1, ink);
              for (let x = (i % 2) * 25; x < 400; x += 50) b(x, 5 + i * 7, 1, 7, ink);
            }
            b(0, 32, 400, 28, ink);
            out['title_terrace.png'] = c.toDataURL('image/png');
          }

          // 4. Ending skyline backdrop WITHOUT the walking cast (800x480)
          {
            // Temporarily stub actor() and oval() for the cast loop in skyline()
            const origActor = actor;
            // Draw skyline on main canvas at now=0, omitting the cast
            g.clearRect(0, 0, 800, 480);
            sky(320, true);
            const rand = rng(444);
            for (let i = 0; i < 3; i++) {
              for (let x = -5; x < W; ) {
                const w = 16 + Math.floor(rand() * 10) * 4,
                  h = round(16 + rand() * 86 + i * 15),
                  y = 310 - h - i * 4;
                const color = ['#a55177', '#663760', '#35264d'][i];
                rect(x, y, w, h + 30, color);
                rect(x + 4, y - 6, w / 2, 8, color);
                if (rand() < 0.4) {
                  rect(x + 7, y - 24, 2, 22, color);
                  rect(x + 7, y - 25, 2, 2, pink);
                }
                for (let a = x + 5; a < x + w - 4; a += 8)
                  for (let b = y + 5; b < 300; b += 10)
                    if (rand() < 0.4)
                      rect(a, b, 4, 5, rand() > 0.4 ? '#ffca7777' : '#ffd392');
                x += w;
              }
            }
            for (let x = 0; x < W; x += 40) {
              rect(x, 300, 4, 54, ink);
              rect(x, 295, 6, 6, gold);
            }
            rect(0, 302, 800, 5, ink);
            rect(0, 318, 800, 3, ink);
            rect(0, 348, 800, 132, '#533b60');
            rect(0, 348, 800, 5, '#fa996d');
            for (let i = 0; i < 7; i++) {
              let y = 356 + i * i * 3;
              rect(0, y, 800, 3, '#362745');
              for (let x = (i % 2) * 66; x < 800; x += 132)
                rect(x, y, 3, i * 6 + 2, '#362745');
            }
            rect(0, 407, 800, 73, ink);
            // Downscale 2x to clean 400x240 native pixel-art backdrop
            const c = document.createElement('canvas');
            c.width = 400; c.height = 240;
            const ctx = c.getContext('2d');
            ctx.imageSmoothingEnabled = false;
            ctx.drawImage(canvas, 0, 0, 800, 480, 0, 0, 400, 240);
            out['backdrop_ending.png'] = c.toDataURL('image/png');
          }

          // 5. Highway skies (day & dusk, 400x96 -> drawn at 2x = 800x192)
          for (const [name, night] of [['backdrop_highway_day.png', false], ['backdrop_highway_dusk.png', true]]) {
            g.clearRect(0, 0, 800, 480);
            sky(192, night);
            const c = document.createElement('canvas');
            c.width = 400; c.height = 96;
            const ctx = c.getContext('2d');
            ctx.imageSmoothingEnabled = false;
            ctx.drawImage(canvas, 0, 0, 800, 192, 0, 0, 400, 96);
            out[name] = c.toDataURL('image/png');
          }
          return out;
        }""")
        browser.close()

    descs = {
        "title_logo.png": "PARTY STREET tilted red & teal street-sign logo with corner sparkles (180x92 native, drawn at 2x = 360x184).",
        "backdrop_cuenca.png": "Title backdrop 1: Cuenca, Ecuador sunset with terracotta rooftops, Andean hills, festive bunting, and the three blue cathedral domes (400x240, drawn at 2x).",
        "backdrop_airport.png": "Title backdrop 2: Airport departure concourse overlooking runway, control tower, waiting seats, and a climbing red-and-cream airliner (400x240, drawn at 2x).",
        "backdrop_outback.png": "Title backdrop 3: Western Australia outback sunset highway winding into red dirt, gum trees, windmill, and blue hatchback (400x240, drawn at 2x).",
        "title_terrace.png": "Title screen foreground cobblestone walkway ledge with warm sunset rim highlight and dark footer bar (400x60, drawn at 2x at bottom of title screen).",
        "backdrop_ending.png": "Ending screen sunset/night city skyline with glowing windows, balcony railing, and cobblestone promenade (400x240, drawn at 2x; characters walk live in front).",
        "backdrop_highway_day.png": "Out of Perth highway daytime sky with warm golden sun & drifting clouds (400x96, drawn at 2x).",
        "backdrop_highway_dusk.png": "Out of Perth highway twilight/nightfall sky with stars, purple-coral sunset, low sun & clouds (400x96, drawn at 2x).",
    }
    for name, data_url in images_b64.items():
        raw = base64.b64decode(data_url.split(",", 1)[1])
        (SHEETS_DIR / name).write_bytes(raw)
        im = Image.open(SHEETS_DIR / name)
        outputs[name] = {
            "category": "backdrop" if name.startswith("backdrop_") else "title",
            "width": im.width,
            "height": im.height,
            "description": descs[name],
        }
        print(f"  {name:24s} {im.width:4d}x{im.height:4d}")

    # Copy favicon icon
    icon_src = ROOT.parent / "archive-2015" / "Party Street Resources" / "icon.png"
    if icon_src.exists():
        shutil.copy2(icon_src, SHEETS_DIR / "icon.png")
        im = Image.open(SHEETS_DIR / "icon.png")
        outputs["icon.png"] = {
            "category": "icon",
            "width": im.width,
            "height": im.height,
            "description": "Browser favicon / game icon.",
        }
        print(f"  {'icon.png':24s} {im.width:4d}x{im.height:4d}")
    return outputs


def generate_annotated_guides(manifest: dict):
    """Create crisp grid-annotated reference PNGs in sheets_annotated/ for the
    AI pixel art model and human visual inspection (never imported into game).
    """
    ANNOTATED_DIR.mkdir(parents=True, exist_ok=True)
    for fname, info in manifest["sheets"].items():
        if info["category"] not in ("tiles", "ui", "objects_fx", "highway"):
            continue
        src = Image.open(SHEETS_DIR / fname).convert("RGBA")
        # Composite over a subtle dark checkerboard so transparent edges & white sprites pop
        bg = Image.new("RGBA", src.size, (26, 23, 42, 255))
        bd = ImageDraw.Draw(bg)
        for y in range(0, src.height, 16):
            for x in range(0, src.width, 16):
                if ((x // 16) + (y // 16)) % 2:
                    bd.rectangle([x, y, x + 15, y + 15], fill=(35, 31, 56, 255))
        bg.alpha_composite(src)
        d = ImageDraw.Draw(bg)

        if info["category"] == "tiles":
            # Light 32px grid
            for x in range(0, src.width, 32):
                d.line([(x, 0), (x, src.height)], fill=(255, 255, 255, 32))
            for y in range(0, src.height, 32):
                d.line([(0, y), (src.width, y)], fill=(255, 255, 255, 32))
            for idx, b in enumerate(info["blocks"], 1):
                x, y, w, h = b["x"], b["y"], b["w"], b["h"]
                d.rectangle([x, y, x + w - 1, y + h - 1], outline=(99, 239, 211, 210), width=1)
                tag = f"#{idx}"
                d.rectangle([x, y, x + len(tag) * 6 + 3, y + 10], fill=(23, 20, 46, 210))
                d.text((x + 2, y), tag, fill=(255, 206, 90, 255))
        else:
            for name, r in info["regions"].items():
                x, y, w, h = r["x"], r["y"], r["w"], r["h"]
                d.rectangle([x, y, x + w - 1, y + h - 1], outline=(99, 239, 211, 200), width=1)
                d.rectangle([x, y, min(src.width - 1, x + len(name) * 6 + 2), y + 10], fill=(23, 20, 46, 210))
                d.text((x + 1, y), name, fill=(255, 206, 90, 255))
        bg.save(ANNOTATED_DIR / fname)


def main():
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    src_images = find_source_images()
    ts = find_source_tileset()
    cat = find_source_catalogue()

    print("1. Extracting isolated thematic tile sheets...")
    old_to_new, tile_meta, tileset_sheets = extract_tile_sheets(src_images, ts, cat)

    print("2. Copying character/NPC/creature sheets...")
    char_meta = copy_character_sheets(src_images)

    print("3. Generating sprite sheets for all code-drawn visuals...")
    spider_meta = generate_spider_sheet()
    ui_meta = generate_ui_hud_sheet()
    obj_meta = generate_objects_fx_sheet()
    hwy_meta = generate_highway_sheet()

    print("4. Extracting procedural title logo, backdrops, and highway skies...")
    backdrop_meta = extract_procedural_backdrops_and_logo()

    # Build semantic named tile IDs for player/*.js so zero magic old IDs remain!
    def remap(tid: int) -> int:
        assert tid in old_to_new, f"Tile {tid} not in old_to_new!"
        return old_to_new[tid]

    # Contact shadow offsets (from original graphics.js lines 131-139)
    shadow_offsets = {}
    for tid in list(range(30123, 30129)):
        if tid in old_to_new:
            shadow_offsets[str(old_to_new[tid])] = 18
    for tid in list(range(30362, 30365)):
        if tid in old_to_new:
            shadow_offsets[str(old_to_new[tid])] = 24
    for tid in list(range(38408, 38412)) + list(range(30023, 30027)) + [31269] + list(range(31561, 31564)):
        if tid in old_to_new:
            shadow_offsets[str(old_to_new[tid])] = 30

    semantic_tiles = {
        "pizza": remap(38105),
        "spikes_up": remap(38033),
        "spikes_down": remap(38034),
        "suitcase1": remap(38100),
        "suitcase2": remap(38101),
        "cheese": remap(35094),
        "pesto": remap(35083),
        "basil": remap(32866),
        "secret_ingredient": remap(34283),
        "hedge": remap(2434),
        "hall_floor": remap(16756),
        "cellar_floor": remap(17400),
        "hall_wall": remap(9065),
        "cellar_wall": remap(12204),
        "water": remap(37186),
        "void_floor": remap(37993),
        "yard_hide_decor": [remap(38034), remap(38036)],
        "lights": [remap(t) for t in (30535, 34806, 35313, 31476, 31477) if t in old_to_new],
        "torch_tile": remap(35313),
        "shadow_offsets": shadow_offsets,
    }

    # Remap solid tile list (only solids actually used in our isolated sheets!)
    new_solids = sorted({old_to_new[t] for t in ts["solid"] if t in old_to_new and old_to_new[t] > 0})

    all_sheets = {}
    all_sheets.update(tile_meta)
    all_sheets.update(char_meta)
    all_sheets.update(spider_meta)
    all_sheets.update(ui_meta)
    all_sheets.update(obj_meta)
    all_sheets.update(hwy_meta)
    all_sheets.update(backdrop_meta)

    manifest = {
        "version": 1,
        "tile_size": 32,
        "tileset": {
            "sheets": tileset_sheets,
            "solid": new_solids,
            "tile_size": 32,
        },
        "semantic_tiles": semantic_tiles,
        "old_to_new_tile_id": {str(k): v for k, v in sorted(old_to_new.items())},
        "sheets": all_sheets,
    }
    (PACK_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    print("5. Generating annotated visual reference sheets...")
    generate_annotated_guides(manifest)
    print(f"\nDone! Wrote {len(all_sheets)} sheets to {SHEETS_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
