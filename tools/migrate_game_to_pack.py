"""Archive full LPC sheets/maps into assets/lpc-archive/ and migrate game/ to
use the isolated Party Street sprite sheets from assets/party-street/sheets/.
"""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAME_DIR = ROOT / "game"
ARCHIVE_DIR = ROOT / "assets" / "lpc-archive"
PACK_DIR = ROOT / "assets" / "party-street"
SHEETS_DIR = PACK_DIR / "sheets"


def sync_sheets_to_game(manifest: dict):
    """Copy active tileset & character/creature sheets from assets/party-street/sheets/
    into game/images/ and verify dimensions match manifest.json.
    """
    errors = []
    from PIL import Image

    for fname, info in manifest["sheets"].items():
        p = SHEETS_DIR / fname
        if not p.exists():
            errors.append(f"Missing sheet: {p}")
            continue
        im = Image.open(p)
        if (im.width, im.height) != (info["width"], info["height"]):
            errors.append(
                f"{fname}: expected {info['width']}x{info['height']}, got {im.width}x{im.height}"
            )
    if errors:
        raise SystemExit("Art pack validation failed:\n  " + "\n  ".join(errors))

    for fname, info in manifest["sheets"].items():
        if info["category"] in ("tiles", "character", "npc", "creature"):
            shutil.copy2(SHEETS_DIR / fname, GAME_DIR / "images" / fname)


def main():
    manifest = json.loads((PACK_DIR / "manifest.json").read_text())
    old_to_new = {int(k): v for k, v in manifest["old_to_new_tile_id"].items()}

    # 1. Archive full LPC images, gallery maps, original tileset, and original sprite JSONs
    (ARCHIVE_DIR / "images").mkdir(parents=True, exist_ok=True)
    (ARCHIVE_DIR / "maps").mkdir(parents=True, exist_ok=True)
    (ARCHIVE_DIR / "tilesets").mkdir(parents=True, exist_ok=True)
    (ARCHIVE_DIR / "sprites").mkdir(parents=True, exist_ok=True)

    lpc_images = [
        "lpc_terrain.png", "lpc_walls.png", "lpc_walls2.png", "lpc_floors.png",
        "lpc_building.png", "lpc_furniture.png", "lpc_items.png", "lpc_street.png",
        "lpc_custom.png", "party_fixtures.png",
        "lpc_dylan.png", "lpc_gianni.png", "lpc_mary.png", "lpc_missy.png",
        "lpc_frisket.png", "lpc_guy.png", "lpc_guy2.png", "lpc_girl.png",
        "lpc_granny.png", "lpc_attendant.png", "lpc_dog.png", "lpc_goat.png",
        "lpc_giant_goat.png", "lpc_kangaroo.png",
        "airport-light.png", "phone.png", "phone_call.png",
    ]
    moved_imgs = 0
    for name in lpc_images:
        src = GAME_DIR / "images" / name
        if src.exists():
            shutil.move(str(src), str(ARCHIVE_DIR / "images" / name))
            moved_imgs += 1

    moved_maps = 0
    for p in sorted((GAME_DIR / "maps").glob("lib_*.json")):
        shutil.move(str(p), str(ARCHIVE_DIR / "maps" / p.name))
        moved_maps += 1

    old_ts = GAME_DIR / "tilesets" / "lpc.json"
    if old_ts.exists():
        shutil.move(str(old_ts), str(ARCHIVE_DIR / "tilesets" / "lpc.json"))

    for p in sorted((GAME_DIR / "sprites").glob("lpc_*.json")):
        shutil.move(str(p), str(ARCHIVE_DIR / "sprites" / p.name))

    # Archive LPC catalogue and credits copy
    if (ROOT / "art" / "lpc-catalogue.json").exists():
        shutil.copy2(ROOT / "art" / "lpc-catalogue.json", ARCHIVE_DIR / "lpc-catalogue.json")
    if (ROOT / "art" / "CREDITS-lpc.md").exists():
        shutil.copy2(ROOT / "art" / "CREDITS-lpc.md", ARCHIVE_DIR / "CREDITS-lpc.md")

    print(f"Archived {moved_imgs} LPC/unused images and {moved_maps} lib_* gallery maps to assets/lpc-archive/")

    # 2. Copy isolated Party Street sheets into game/images/
    sync_sheets_to_game(manifest)

    # 3. Write new game/tilesets/party_street.json
    (GAME_DIR / "tilesets" / "party_street.json").write_text(
        json.dumps(manifest["tileset"], indent=2) + "\n"
    )

    # 4. Write clean game/sprites/*.json for all 15 characters/NPCs/creatures (including spider!)
    for fname, info in manifest["sheets"].items():
        if info["category"] not in ("character", "npc", "creature"):
            continue
        actor_id = info["actor_id"]
        is_human = info["rows"] == 4
        sprite_def = {
            "image": fname,
            "frame_w": info["frame_w"],
            "frame_h": info["frame_h"],
            "frames": info["cols"],
            "frame_ticks": 6 if is_human else 20,
            "stand": 0,
            "cycle": list(range(1, 9)) if is_human else [0, 1],
        }
        (GAME_DIR / "sprites" / f"{actor_id}.json").write_text(
            json.dumps(sprite_def, indent=2) + "\n"
        )

    # 5. Update game/project.json player sprite name
    proj_path = GAME_DIR / "project.json"
    proj = json.loads(proj_path.read_text())
    if proj.get("player", {}).get("sprite", "").startswith("lpc_"):
        proj["player"]["sprite"] = proj["player"]["sprite"][4:]
    proj_path.write_text(json.dumps(proj, indent=2) + "\n")

    # 6. Remap all 15 game maps (tile IDs, tileset name, entity sprite names)
    remapped_maps = 0
    for p in sorted((GAME_DIR / "maps").glob("*.json")):
        m = json.loads(p.read_text())
        if m.get("tileset") == "party_street":
            continue
        m["tileset"] = "party_street"
        for layer in m.get("layers", []):
            new_rows = []
            for row in layer.get("rows", []):
                cells = []
                for tok in row.split():
                    tid = int(tok)
                    if tid == 0:
                        cells.append("0")
                    else:
                        assert tid in old_to_new, f"Unmapped tile {tid} in {p.name}/{layer['name']}"
                        cells.append(str(old_to_new[tid]))
                new_rows.append(" ".join(cells))
            layer["rows"] = new_rows
        for ent in m.get("entities", []):
            if isinstance(ent.get("sprite"), str) and ent["sprite"].startswith("lpc_"):
                ent["sprite"] = ent["sprite"][4:]
        if isinstance(m.get("player_sprite"), str) and m["player_sprite"].startswith("lpc_"):
            m["player_sprite"] = m["player_sprite"][4:]
        p.write_text(json.dumps(m, indent=2) + "\n")
        remapped_maps += 1

    print(f"Migrated {remapped_maps} maps, 15 sprites, and party_street.json tileset in game/")


if __name__ == "__main__":
    main()
