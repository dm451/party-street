"""Generate assets/party-street/PIXEL_ART_PROMPT.md from manifest.json so every
dimension, block number, and sprite coordinate is 100% accurate.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "assets" / "party-street"
manifest = json.loads((PACK / "manifest.json").read_text())
sheets = manifest["sheets"]

lines = []
w = lines.append

w("# Party Street: The Video Game — Pixel Art Visual Overhaul Pack")
w("")
w("This pack contains **100% of the visual assets** used by *Party Street: The Video Game* — every map tile, character, NPC, creature, UI panel, HUD meter, icon, combat effect, minigame prop, highway sprite, logo, and backdrop — isolated from the bloated source libraries with zero unused tiles.")
w("")
w("- **Editable sprite sheets (to redraw & overwrite):** `assets/party-street/sheets/` (32 PNG files)")
w("- **Annotated reference guides (with grid & block/sprite IDs — DO NOT import):** `assets/party-street/sheets_annotated/`")
w("- **In-game screenshots (visual & lighting context):** `assets/party-street/screenshots/` (19 PNG files)")
w("- **Machine-readable layout manifest:** `assets/party-street/manifest.json`")
w("- **Archived full LPC source library (unused by game):** `assets/lpc-archive/`")
w("")
w("---")
w("")
w("## 1. Master Prompt for the Pixel Art AI Model")
w("")
w("Copy and paste this brief alongside the target sprite sheet(s), the matching annotated guide from `sheets_annotated/`, and relevant screenshots from `screenshots/`:")
w("")
w("```text")
w("You are creating a cohesive, hand-crafted pixel art visual overhaul for \"Party Street: The Video Game\", a vibrant comedic top-down 2D RPG / action-adventure.")
w("")
w("GAME WORLD & TONE:")
w("- Act 1 (Cuenca, Ecuador): Warm, colorful, cozy Latin-American city life — sunlit homes, tiled kitchens, cobblestone Party Street, bus terminal, bustling Mariscal Lamar Airport, and Missy's booby-trapped backyard garden.")
w("- Act 2 (Flight & Western Australia): A 15-hour flight to Perth, an OutRun-style sunset highway drive into the outback, dusty red-dirt eucalyptus bush trails, and a chaotic goat farm.")
w("- Act 3 (Frisket's House & Finale): A moody, lantern-lit manor hallway full of cobwebs and spiders, a pitch-black cellar, and a glowing retro gaming den for the final boss battles.")
w("- Tone: Charming, punchy, expressive, colorful indie pixel art (think Mother 3 / Eastward / Stardew Valley / Scott Pilgrim energy — warm highlights, crisp dark indigo outlines #17142e instead of harsh pure black, readable silhouettes at 1x and 2x scale).")
w("")
w("SHARED PALETTE ANCHORS:")
w("- Deep ink outline/shadow: #17142e")
w("- Warm cream highlight/text: #fff3d5")
w("- Accent gold (Dylan / objectives / stars): #ffce5a")
w("- Accent mint (Gianni / safe zones / turbo / shields): #63efd3")
w("- Accent coral-pink (Mary / hearts / danger / bosses): #ff657e")
w("- Accent lavender-purple (Missy / dialogue trim): #bf9aff")
w("- Accent sky blue (Frisket / frost / luggage / maps): #91bcff")
w("")
w("CRITICAL TECHNICAL RULES (MUST FOLLOW EXACTLY):")
w("1. PRESERVE EXACT PIXEL DIMENSIONS: Output PNG must match the input sheet's exact width x height down to the pixel. Do not crop, pad, resize, or shift any sprites.")
w("2. PURE TRANSPARENT BACKGROUND: Keep all empty space 100% transparent alpha (RGBA). No background color, no checkerboard, no blurry anti-aliased edge halos, no drop-shadow bleed outside a sprite's bounding box.")
w("3. STRICT CELL & REGION BOUNDARIES: Every 32x32 map tile, 64x64 character frame, and named UI/FX region MUST stay strictly inside its exact original rectangle (see the annotated guide PNG). Never move or rearrange objects.")
w("4. SEAMLESS MULTI-TILE OBJECTS: Connected multi-tile blocks (trees, rugs, walls, roofs, couches, bus, cars, fountains, counters, beds) are kept intact on the tile sheets. Paint across their internal 32px boundaries seamlessly so they assemble cleanly in-game.")
w("5. CONSISTENT PERSPECTIVE: Top-down 3/4 RPG view for all tiles_*, char_*, npc_*, creature_*, and objects_fx.png sprites; flat crisp pixel UI for ui_hud.png; behind-the-car 3D road perspective for highway.png; scenic wide pixel-art illustrations for backdrop_*.png.")
w("6. CHARACTER FRAME ALIGNMENT: All char_*.png and npc_*.png sheets are 576x256 (9 columns x 4 rows of 64x64). Row 0 = facing down, Row 1 = facing left, Row 2 = facing right, Row 3 = facing up. Col 0 = standing idle, Cols 1-8 = smooth 8-frame walk cycle. Keep feet aligned at the exact same baseline (~y=56 inside each 64x64 cell) across all 36 frames.")
w("7. SPECIAL ENGINE INTERACTIONS:")
w("   - npc_*.png shirts: The engine dynamically tints torso clothing pixels in rows y=35..52 of each 64x64 cell to create varied airport crowds. Keep NPC shirts colored (not pure grey and not warm skin-tone) inside y=35..52.")
w("   - ui_hud.png 9-slice panels (48x48): Sliced with 16px corners + stretched 16px center edges. Keep the middle 16px horizontal and vertical border strips uniform/repeatable.")
w("   - ui_hud.png 3-slice bars (32x16): Sliced with 6px left/right end caps + stretched middle 20px. Keep the middle 20px horizontally uniform.")
w("   - highway.png car_normal & car_brake: Keep the rectangular yellow license plate center blank so the engine can draw the driver's 3-letter initials (DYL, GIA, MAR, MIS) on top.")
w("```")
w("")
w("---")
w("")
w("## 2. Complete Sheet-by-Sheet Inventory & Descriptions")
w("")

# Summary table
w("| Sheet File | Category | Dimensions | Grid / Contents |")
w("|---|---|---|---|")
for fname, info in sheets.items():
    cat = info["category"]
    dim = f"{info['width']}×{info['height']}"
    if cat == "tiles":
        detail = f"{info['cols']}×{info['rows']} tiles (32×32), {len(info['blocks'])} intact blocks, {info['used_tiles']} active tiles"
    elif cat in ("character", "npc", "creature"):
        detail = f"{info['cols']}×{info['rows']} frames ({info['frame_w']}×{info['frame_h']}) — actor `{info['actor_id']}`"
    elif cat in ("ui", "objects_fx", "highway"):
        detail = f"{len(info['regions'])} named sprite regions (see `sheets_annotated/{fname}`)"
    else:
        detail = info.get("description", "").split(".")[0]
    w(f"| `sheets/{fname}` | {cat} | `{dim}` | {detail} |")
w("")

# Detailed tile sheets
w("### A. Tile Sheets (`32×32` grid, multi-tile objects kept intact with 1-tile padding)")
w("")
for fname, info in sheets.items():
    if info["category"] != "tiles":
        continue
    w(f"#### `{fname}` — `{info['width']}×{info['height']}` ({info['cols']} cols × {info['rows']} rows, {info['used_tiles']} tiles)")
    w(f"Annotated guide: `sheets_annotated/{fname}`")
    w("")
    w("| Block | Pixel Rect (`x,y,w,h`) | Grid | Source Asset(s) | Used In Maps |")
    w("|---|---|---|---|---|")
    for idx, b in enumerate(info["blocks"], 1):
        maps_str = ", ".join(b["maps"])
        w(f"| `#{idx}` | `{b['x']},{b['y']},{b['w']},{b['h']}` | {b['cols']}×{b['rows']} | {b['label']} | {maps_str} |")
    w("")

# Characters, NPCs, Creatures
w("### B. Characters, NPCs & Creatures")
w("")
w("| File | Dimensions | Frame Grid | Description |")
w("|---|---|---|---|")
for fname, info in sheets.items():
    if info["category"] not in ("character", "npc", "creature"):
        continue
    w(f"| `{fname}` | `{info['width']}×{info['height']}` | {info['cols']}×{info['rows']} of `{info['frame_w']}×{info['frame_h']}` | {info['description']} |")
w("")

# Code-generated sprite sheets (ui_hud, objects_fx, highway)
w("### C. UI, Gameplay Objects, Combat FX & Highway Sprite Sheets")
w("")
for fname in ("ui_hud.png", "objects_fx.png", "highway.png"):
    info = sheets[fname]
    w(f"#### `{fname}` — `{info['width']}×{info['height']}` ({len(info['regions'])} sprites)")
    w(f"Annotated guide: `sheets_annotated/{fname}`")
    w("")
    w("| Sprite Name | Pixel Rect (`x,y,w,h`) | Description |")
    w("|---|---|---|")
    for rname, r in info["regions"].items():
        w(f"| `{rname}` | `{r['x']},{r['y']},{r['w']},{r['h']}` | {r['description']} |")
    w("")

# Backdrops, Title, Logo, Icon
w("### D. Title Logo, Backdrops & Game Icon")
w("")
w("| File | Dimensions | Description |")
w("|---|---|---|")
for fname, info in sheets.items():
    if info["category"] not in ("title", "backdrop", "icon"):
        continue
    w(f"| `{fname}` | `{info['width']}×{info['height']}` | {info['description']} |")
w("")

# Screenshots guide
w("---")
w("")
w("## 3. In-Game Screenshots (`assets/party-street/screenshots/`)")
w("")
w("Provide these screenshots alongside the sprite sheets so the model sees scale, camera framing, lighting/vignettes, and how UI/FX layer over the tilemaps:")
w("")
shot_notes = [
    ("01_title_cuenca.png", "Title screen (Cuenca sunset backdrop, PARTY STREET street-sign logo, walking cast at 3× scale, cobblestone terrace, main menu 9-slice panel)."),
    ("02_title_airport.png", "Title screen cycling to Airport terminal & climbing airliner backdrop."),
    ("03_title_outback.png", "Title screen cycling to Western Australia outback sunset road backdrop."),
    ("04_home_kitchen_talk.png", "Dylan's House kitchen cutscene — dialogue 9-slice box, nameplate, active speaker pin & halo, warm interior lighting."),
    ("05_home_pizza_toss.png", "McMartin Pizza toss minigame — pizza base sprite, ingredient tiles, gold/empty stars, timing meter bar + green/gold zones + needle."),
    ("06_mary_house_talk.png", "Mary's House interior cutscene — striped wallpaper, living room furniture, cast framing."),
    ("07_party_street_talk.png", "Party Street (Cuenca) exterior — cobblestone/road tiles, terracotta roofs, trees, flowers, dollar sign callout."),
    ("08_bus_queue_combat.png", "Cuenca Bus Terminal combat — city bus tiles, melee slash arc FX, commuter NPC enemies with HP bars, HUD hearts & dash bar."),
    ("09_trap_garden.png", "Missy's Backyard trap garden — hedges, spinning sawblades on rails, floor spikes with warning rings, laser gate, frost orb, numbered/completed pads."),
    ("10_airport_terminal.png", "Mariscal Lamar Airport terminal — bustling tintable NPC crowd, storefront glass, directional floor lanes, departure timer, found-friend badges, minimap."),
    ("11_airport_map_overlay.png", "Airport full directory map overlay — blue-trimmed 9-slice panel, shop visit checkmarks, color-coded map dots."),
    ("12_plane_flight.png", "15-hour flight to Perth — airplane cabin interior tiles, seated character legs, floating pink music notes."),
    ("13_highway_out_of_perth.png", "Out of Perth OutRun highway — red hatchback car, turbo exhaust flames, slipstream shield bubble, gum trees, reflector posts, slalom gate, kangaroo/goat hazards, turbo/distance HUD."),
    ("14_australian_bush.png", "Australian Bush — red dirt, eucalyptus trees, outback rocks, kangaroo warning sign, checkpoint flag & radial capture ring."),
    ("15_farm_giant_goat.png", "Frisket's Farm boss arena — Giant Goat boss, red charge telegraph lane, pink `!` alert, fence & hay props, boss HP bar."),
    ("16_hall_keys_webs_spiders.png", "Frisket's Dark Hall maze — dark lantern vignette, maze wall caps & carpet runners, golden key, normal & highlighted spiderwebs, spider sprite with HP bar."),
    ("17_den_boss_fab_duo.png", "Frisket's Gaming Den final boss (The Fab Duo) — Missy + Frisket dual boss bars, floor volley safe ✓ / danger ! badges, rugs & bookshelves."),
    ("18_briefing_screen.png", "Minigame briefing screen — live preview frame, blue keycap boxes, leader selector with gold chevrons, hold-to-start bar."),
    ("19_ending_screen.png", "Ending credits screen — night city skyline backdrop, PARTY STREET logo, walking cast, THE END panel."),
]
w("| Screenshot | What It Shows |")
w("|---|---|")
for fn, note in shot_notes:
    w(f"| `screenshots/{fn}` | {note} |")
w("")

# Re-import instructions
w("---")
w("")
w("## 4. How to Import the New Pixel Art Sheets Back Into the Game")
w("")
w("1. Save the AI-generated replacement PNGs directly into `assets/party-street/sheets/`, keeping the exact same filenames and exact pixel dimensions listed above.")
w("2. Run:")
w("   ```bash")
w("   just import-art")
w("   ```")
w("   This automatically validates every sheet's exact pixel dimensions against `manifest.json`, syncs the tile/character sheets into `game/images/`, and rebuilds `dist/Party Street.html`.")
w("3. Verify everything plays and validates cleanly:")
w("   ```bash")
w("   ./test-browser && just validate")
w("   ```")
w("4. (Optional) Recapture updated screenshots to inspect your new art across all 19 scenes:")
w("   ```bash")
w("   uv run tools/capture_screenshots.py")
w("   ```")
w("")

out_path = PACK / "PIXEL_ART_PROMPT.md"
out_path.write_text("\n".join(lines))
print(f"Wrote {out_path.relative_to(ROOT)} ({len(lines)} lines)")
