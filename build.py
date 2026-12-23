# /// script
# dependencies = ["pillow"]
# ///
"""Build the private, offline player from Hunny maps and story/script.json."""

import base64
import io
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path
from PIL import Image
from tools.check_stamps import check_stamps

# The dialogue, keyed by cue number. Cues are the line numbers of the
# 2015 screenplay it was extracted from, so they are stable IDs, not order.
lines = {
    r["cue"]: [r["who"], r["text"], r["mood"]]
    for r in json.loads(Path("story/script.json").read_text())
}
assert len(lines) == 385 and lines[62][0] == "mary" and lines[594][0] == "missy"


def enc(data):
    return base64.b64encode(data).decode()


def inline(im):
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return enc(buf.getvalue())


pack = Path("assets/party-street")
sheets_dir = pack / "sheets"
manifest = json.loads((pack / "manifest.json").read_text())
ts = json.loads(Path("game/tilesets/party_street.json").read_text())
game_images = Path("game/images")

def check_tile_grid(image, name):
    """Every world texel must occupy exactly 2x2 identical RGBA pixels."""
    rgba = image.convert("RGBA")
    size = (rgba.width // 2, rgba.height // 2)
    native = rgba.resize(size, Image.Resampling.NEAREST)
    scaled = native.resize(rgba.size, Image.Resampling.NEAREST)
    if rgba.tobytes() != scaled.tobytes():
        from PIL import ImageChops
        x, y, *_ = ImageChops.difference(rgba, scaled).getbbox(alpha_only=False)
        raise ValueError(f"{name} breaks the 16px tile grid at pixel ({x}, {y})")


# Validate every sheet in assets/party-street/sheets/ and sync tiles/actors into game/images/
for fname, info in manifest["sheets"].items():
    sp = sheets_dir / fname
    assert sp.exists(), f"Missing art sheet: {sp}"
    with Image.open(sp) as im:
        if info["category"] == "tiles":
            check_tile_grid(im, fname)
        assert im.size == (info["width"], info["height"]), (
            f"{fname}: expected {info['width']}x{info['height']}, got {im.width}x{im.height}"
        )
    if info["category"] in ("tiles", "character", "npc", "creature"):
        dst = game_images / fname
        if not dst.exists() or sp.stat().st_mtime > dst.stat().st_mtime or sp.stat().st_size != dst.stat().st_size:
            shutil.copy2(sp, dst)

semantic_tiles = manifest["semantic_tiles"]
maps = {}
used = {0}
for val in semantic_tiles.values():
    if isinstance(val, int):
        used.add(val)
    elif isinstance(val, list):
        used.update(val)
    elif isinstance(val, dict):
        used.update(int(k) for k in val.keys())

for path in Path("game/maps").glob("*.json"):
    if path.stem.startswith("lib_"):
        continue
    m = json.loads(path.read_text())
    layers = []
    for layer in m["layers"]:
        if not layer["rows"]:
            continue
        a = [int(t) for r in layer["rows"] for t in r.split()]
        assert len(a) == m["width"] * m["height"]
        used.update(a)
        layers.append(
            dict(
                name=layer["name"],
                above=layer.get("above", False),
                shadow=layer.get("shadow", False),
                opacity=layer.get("opacity", 255),
                tiles=a,
            )
        )
    if path.stem == "home":
        # The doorway lamp was stamped one row too high on the wall.
        # Move the whole fixture, including its light and solid foot.
        decor = next(l["tiles"] for l in layers if l["name"] == "decor")
        w = m["width"]
        i = 2 * w + 12
        if decor[i:i + 3*w:w] == [1269, 1289, 0]:
            decor[i:i + 3*w:w] = [0, 1269, 1289]
    check_stamps(path.stem, m["width"], layers, ts["solid"])
    maps[path.stem] = dict(w=m["width"], h=m["height"], name=m["name"], layers=layers)

# Pack only the cells the player uses from the isolated category tile sheets.
atlas = Image.new("RGBA", (1024, 32 * ((len(used) + 31) // 32)))
ids = {t: i for i, t in enumerate(sorted(used))}
for s in ts["sheets"]:
    with Image.open(sheets_dir / s["image"]) as im:
        cols = im.width // 32
        rows = im.height // 32
        for t, i in ids.items():
            k = t - s["first"]
            if not 0 <= k < cols * rows:
                continue
            x = (k % cols) * 32
            y = (k // cols) * 32
            atlas.paste(im.crop((x, y, x + 32, y + 32)), (i % 32 * 32, i // 32 * 32))

# Reuse the two-panel PixelLab glazing from the terminal in place of
# the dense grey lattice. Interior sills end partway down the lower cell.
def cell(t):
    i = ids[t]
    return i % 32 * 32, i // 32 * 32


def packed(t):
    x, y = cell(t)
    return atlas.crop((x, y, x + 32, y + 32))


for upper, lower, height in [(941, 944, 44), (983, 985, 64)]:
    pane = Image.new("RGBA", (32, 64))
    pane.paste(packed(752), (0, 0))
    pane.paste(packed(772), (0, 32))
    pane = pane.resize((16, height // 2), Image.Resampling.NEAREST).resize(
        (32, height), Image.Resampling.NEAREST)
    atlas.paste(pane.crop((0, 0, 32, 32)), cell(upper))
    atlas.paste(pane.crop((0, 32, 32, 64)), cell(lower))

check_tile_grid(atlas, "packed world atlas")

pics = {"atlas": inline(atlas)}
sprites_meta = {}
actors_meta = {}
for fname, info in manifest["sheets"].items():
    cat = info["category"]
    raw_b64 = enc((sheets_dir / fname).read_bytes())
    if cat in ("character", "npc", "creature"):
        pics[info["actor_id"]] = raw_b64
        if "scale" in info:
            actors_meta[info["actor_id"]] = {
                k: info[k]
                for k in (
                    "frame_w",
                    "frame_h",
                    "scale",
                    "menu_scale",
                    "walk_frames",
                    "attack_row",
                    "attack_frames",
                    "idle_row",
                    "idle_frames",
                    "foot_y",
                )
                if k in info
            }
    elif cat in ("ui", "objects_fx", "highway"):
        key = Path(fname).stem
        pics[key] = raw_b64
        sprites_meta[key] = {
            rname: {k: v for k, v in r.items() if k != "description"}
            for rname, r in info["regions"].items()
        }
    elif cat in ("title", "backdrop", "font", "effect"):
        pics[Path(fname).stem] = raw_b64

credits_path = Path("assets/lpc-archive/CREDITS-lpc.md")
if not credits_path.exists():
    credits_path = Path("art/CREDITS-lpc.md")
credits = credits_path.read_text()
lpc_revised = Path("art/lpc-revised-credits")  # copied from ../asset-library/lpc-revised
for path in sorted(lpc_revised.rglob("Credits.txt")):
    credits += (
        "\n"
        + str(path.parent.relative_to(lpc_revised))
        + "\n"
        + path.read_text(errors="replace")
    )
# The recorded soundtrack: game/audio/"<slot> - <Scene> - <Song>.mp3" (slots
# in soundtrack.md). Too big to inline, so each is re-encoded to a 128 kbps MP3
# beside the HTML in dist/music/, and only redone when its source changes.
music = {}
music_dir = Path("dist/music")
music_dir.mkdir(parents=True, exist_ok=True)
ffmpeg = shutil.which("ffmpeg")
for path in sorted(Path("game/audio").glob("*")):
    slot = re.match(r"(\d+(?:-\d+)?) - ", path.name)
    if not slot or path.suffix.lower() not in (".mp3", ".ogg", ".wav"):
        continue
    if slot[1] in music:
        print("two tracks for slot", slot[1], "- using", path.name)
    # Drop silence before the first note so songs start with their scene. The
    # two intro parts are cut to join seamlessly, so leave those alone.
    trim = "" if slot[1] in ("0-1", "0-2") else "silenceremove=start_periods=1:start_threshold=-50dB,"
    dst = music_dir / (path.stem + (" (LUFS-16, trimmed).mp3" if trim else " (LUFS-16).mp3"))
    if not dst.exists() or dst.stat().st_mtime < path.stat().st_mtime:
        args = ["-y", "-loglevel", "error", "-i", str(path), "-map", "0:a"]
        encoder = [ffmpeg] if ffmpeg else ["nix", "shell", "nixpkgs#ffmpeg", "--command", "ffmpeg"]
        target = trim + "loudnorm=I=-16:TP=-1.5:LRA=11"
        report = subprocess.run(
            [*encoder, "-hide_banner", "-i", str(path), "-map", "0:a", "-af", target + ":print_format=json", "-f", "null", "-"],
            capture_output=True, text=True, check=True,
        ).stderr
        stats = json.loads(report[report.rindex("{"):report.rindex("}")+1])
        for field in ("I", "TP", "LRA", "thresh"):
            target += f":measured_{field}=" + stats["input_" + field.lower()]
        target += ":linear=true:offset=" + stats["target_offset"]
        tmp = dst.with_suffix(".tmp.mp3")
        subprocess.run([*encoder, *args, "-af", target, "-ar", "44100", "-ac", "2", "-b:a", "128k", str(tmp)], check=True)
        tmp.replace(dst)
    music[slot[1]] = dst.name
for stale in music_dir.glob("*"):
    if stale.name not in music.values():
        stale.unlink()
data = dict(
    script=lines,
    maps=maps,
    ids=ids,
    tiles=semantic_tiles,
    sprites=sprites_meta,
    actors=actors_meta,
    font=manifest["font"],
    solids=ts["solid"],
    pics=pics,
    credits=credits,
    film=enc(Path("assets/film/suit walk.webm").read_bytes()),
    music=music,
)
js = "\n".join(
    Path("player", name + ".js").read_text()
    for name in ("audio", "graphics", "scenes", "games", "airport", "airport_v2", "road", "title", "main")
)
icon_file = sheets_dir / "icon.png"
font_file = pack / "PartyStreetPixel.ttf"
font_b64 = enc(font_file.read_bytes()) if font_file.exists() else ""
html = (
    Path("player/index.html")
    .read_text()
    .replace("PARTY_ICON", enc(icon_file.read_bytes()))
    .replace("PARTY_FONT", font_b64)
    .replace(
        "/*PLAYER*/",
        "const data="
        + json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
        + ";\n"
        + js,
    )
)
out = Path("dist/Party Street.html")
out.parent.mkdir(exist_ok=True)
out.write_text(html)
with zipfile.ZipFile(out.with_suffix(".zip"), "w", zipfile.ZIP_DEFLATED) as z:
    z.write(out, out.name)
    z.writestr("LPC credits.txt", credits)
    for name in music.values():
        z.write(music_dir / name, "music/" + name, zipfile.ZIP_STORED)
print(out, len(html), len(lines), "lines", len(used), "tiles", len(music), "songs")
