# /// script
# dependencies = ["pillow"]
# ///
"""Pack a completed PixelLab character zip (with rotations + walk, attack, idle animations)
into assets/party-street/sheets/char_<id>.png, updating manifest.json and game/sprites/<id>.json.
"""

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "assets" / "party-street"
SHEETS = PACK / "sheets"
GAME_SPRITES = ROOT / "game" / "sprites"
DIRS = ["south", "west", "east", "north"]


def pad_to(im: Image.Image, fw: int, fh: int) -> Image.Image:
    im = im.convert("RGBA")
    if im.size == (fw, fh):
        return im
    out = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    out.paste(im, ((fw - im.width) // 2, (fh - im.height) // 2), im)
    return out


def pack_character(actor_id: str, extracted_dir: Path, category: str = "character"):
    rot_dir = extracted_dir / "Idle" / "rotations"
    anim_dir = extracted_dir / "Idle" / "animations"

    # Determine frame size from walk frames (e.g., 44x44)
    sample = Image.open(anim_dir / "walk" / "south" / "frame_000.png")
    fw, fh = sample.size
    walk_f = len(list((anim_dir / "walk" / "south").glob("frame_*.png")))
    has_atk = (anim_dir / "attack" / "south").exists()
    atk_f = len(list((anim_dir / "attack" / "south").glob("frame_*.png"))) if has_atk else 0
    has_idle = (anim_dir / "idle" / "south").exists()
    idle_f = len(list((anim_dir / "idle" / "south").glob("frame_*.png"))) if has_idle else 0
    cols = max(1 + walk_f, atk_f, idle_f)
    atk_row = 4 if has_atk else 0
    idle_row = 8 if has_atk else 4
    rows = 4 + (4 if has_atk else 0) + (4 if has_idle else 0)

    sheet = Image.new("RGBA", (cols * fw, rows * fh), (0, 0, 0, 0))
    foot_ys = []
    for r, d in enumerate(DIRS):
        stand = pad_to(Image.open(rot_dir / f"{d}.png"), fw, fh)
        bb = stand.getbbox()
        if bb:
            foot_ys.append(bb[3])
        sheet.paste(stand, (0, r * fh), stand)
        for i in range(walk_f):
            f = pad_to(Image.open(anim_dir / "walk" / d / f"frame_{i:03d}.png"), fw, fh)
            sheet.paste(f, ((1 + i) * fw, r * fh), f)
        if has_atk:
            for i in range(atk_f):
                f = pad_to(Image.open(anim_dir / "attack" / d / f"frame_{i:03d}.png"), fw, fh)
                sheet.paste(f, (i * fw, (atk_row + r) * fh), f)
        if has_idle:
            for i in range(idle_f):
                f = pad_to(Image.open(anim_dir / "idle" / d / f"frame_{i:03d}.png"), fw, fh)
                sheet.paste(f, (i * fw, (idle_row + r) * fh), f)

    foot_y = max(foot_ys) if foot_ys else fh - 6
    prefix = "npc" if category == "npc" else "char"
    fname = f"{prefix}_{actor_id}.png"
    sheet.save(SHEETS / fname)

    manifest = json.loads((PACK / "manifest.json").read_text())
    entry = {
        **manifest["sheets"].get(fname, {}),
        "category": category,
        "actor_id": actor_id,
        "width": cols * fw,
        "height": rows * fh,
        "frame_w": fw,
        "frame_h": fh,
        "cols": cols,
        "rows": rows,
        "scale": 2,
        "menu_scale": 3,
        "walk_frames": walk_f,
        "foot_y": foot_y,
    }
    if has_atk:
        entry["attack_row"] = atk_row
        entry["attack_frames"] = atk_f
    if has_idle:
        entry["idle_row"] = idle_row
        entry["idle_frames"] = idle_f
    manifest["sheets"][fname] = entry
    (PACK / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    sp_path = GAME_SPRITES / f"{actor_id}.json"
    if sp_path.exists():
        sp = json.loads(sp_path.read_text())
        sp["frame_w"] = fw
        sp["frame_h"] = fh
        sp["frames"] = 1 + walk_f
        sp["cycle"] = list(range(1, 1 + walk_f))
        sp_path.write_text(json.dumps(sp, indent=2) + "\n")

    print(f"Packed {fname}: {cols*fw}x{rows*fh} ({fw}x{fh}, walk={walk_f}, attack={atk_f}, idle={idle_f}, foot_y={foot_y})")


if __name__ == "__main__":
    cat = sys.argv[3] if len(sys.argv) > 3 else "character"
    pack_character(sys.argv[1], Path(sys.argv[2]), cat)
