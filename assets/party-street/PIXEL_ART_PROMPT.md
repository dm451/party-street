# Party Street: The Video Game — Pixel Art Visual Overhaul Pack

This pack contains **100% of the visual assets** used by *Party Street: The Video Game* — every map tile, character, NPC, creature, UI panel, HUD meter, icon, combat effect, minigame prop, highway sprite, logo, and backdrop — isolated from the bloated source libraries with zero unused tiles.

- **Editable sprite sheets (to redraw & overwrite):** `assets/party-street/sheets/` (32 PNG files)
- **Annotated reference guides (with grid & block/sprite IDs — DO NOT import):** `assets/party-street/sheets_annotated/`
- **In-game screenshots (visual & lighting context):** `assets/party-street/screenshots/` (19 PNG files)
- **Machine-readable layout manifest:** `assets/party-street/manifest.json`
- **Archived full LPC source library (unused by game):** `assets/lpc-archive/`

---

## 1. Master Prompt for the Pixel Art AI Model

Copy and paste this brief alongside the target sprite sheet(s), the matching annotated guide from `sheets_annotated/`, and relevant screenshots from `screenshots/`:

```text
You are creating a cohesive, hand-crafted pixel art visual overhaul for "Party Street: The Video Game", a vibrant comedic top-down 2D RPG / action-adventure.

GAME WORLD & TONE:
- Act 1 (Cuenca, Ecuador): Warm, colorful, cozy Latin-American city life — sunlit homes, tiled kitchens, cobblestone Party Street, bus terminal, bustling Mariscal Lamar Airport, and Missy's booby-trapped backyard garden.
- Act 2 (Flight & Western Australia): A 15-hour flight to Perth, an OutRun-style sunset highway drive into the outback, dusty red-dirt eucalyptus bush trails, and a chaotic goat farm.
- Act 3 (Frisket's House & Finale): A moody, lantern-lit manor hallway full of cobwebs and spiders, a pitch-black cellar, and a glowing retro gaming den for the final boss battles.
- Tone: Charming, punchy, expressive, colorful indie pixel art (think Mother 3 / Eastward / Stardew Valley / Scott Pilgrim energy — warm highlights, crisp dark indigo outlines #17142e instead of harsh pure black, readable silhouettes at 1x and 2x scale).

SHARED PALETTE ANCHORS:
- Deep ink outline/shadow: #17142e
- Warm cream highlight/text: #fff3d5
- Accent gold (Dylan / objectives / stars): #ffce5a
- Accent mint (Gianni / safe zones / turbo / shields): #63efd3
- Accent coral-pink (Mary / hearts / danger / bosses): #ff657e
- Accent lavender-purple (Missy / dialogue trim): #bf9aff
- Accent sky blue (Frisket / frost / luggage / maps): #91bcff

CRITICAL TECHNICAL RULES (MUST FOLLOW EXACTLY):
1. PRESERVE EXACT PIXEL DIMENSIONS: Output PNG must match the input sheet's exact width x height down to the pixel. Do not crop, pad, resize, or shift any sprites.
2. PURE TRANSPARENT BACKGROUND: Keep all empty space 100% transparent alpha (RGBA). No background color, no checkerboard, no blurry anti-aliased edge halos, no drop-shadow bleed outside a sprite's bounding box.
3. TILE DENSITY: Use 16x16 native pixels per 32x32 world tile. Every aligned 2x2 block must have identical RGBA values, including signs and outlines.
   STRICT CELL & REGION BOUNDARIES: Every 32x32 map tile, 64x64 character frame, and named UI/FX region MUST stay strictly inside its exact original rectangle (see the annotated guide PNG). Never move or rearrange objects.
4. SEAMLESS MULTI-TILE OBJECTS: Connected multi-tile blocks (trees, rugs, walls, roofs, couches, bus, cars, fountains, counters, beds) are kept intact on the tile sheets. Paint across their internal 32px boundaries seamlessly so they assemble cleanly in-game.
5. CONSISTENT PERSPECTIVE: Top-down 3/4 RPG view for all tiles_*, char_*, npc_*, creature_*, and objects_fx.png sprites; flat crisp pixel UI for ui_hud.png; behind-the-car 3D road perspective for highway.png; scenic wide pixel-art illustrations for backdrop_*.png.
6. CHARACTER FRAME ALIGNMENT: All char_*.png and npc_*.png sheets are 576x256 (9 columns x 4 rows of 64x64). Row 0 = facing down, Row 1 = facing left, Row 2 = facing right, Row 3 = facing up. Col 0 = standing idle, Cols 1-8 = smooth 8-frame walk cycle. Keep feet aligned at the exact same baseline (~y=56 inside each 64x64 cell) across all 36 frames.
7. SPECIAL ENGINE INTERACTIONS:
   - npc_*.png shirts: The engine dynamically tints torso clothing pixels in rows y=35..52 of each 64x64 cell to create varied airport crowds. Keep NPC shirts colored (not pure grey and not warm skin-tone) inside y=35..52.
   - ui_hud.png 9-slice panels (48x48): Sliced with 16px corners + stretched 16px center edges. Keep the middle 16px horizontal and vertical border strips uniform/repeatable.
   - ui_hud.png 3-slice bars (32x16): Sliced with 6px left/right end caps + stretched middle 20px. Keep the middle 20px horizontally uniform.
   - highway.png car_normal & car_brake: Keep the rectangular yellow license plate center blank so the engine can draw the driver's 3-letter initials (DYL, GIA, MAR, MIS) on top.
```

---

## 2. Complete Sheet-by-Sheet Inventory & Descriptions

| Sheet File | Category | Dimensions | Grid / Contents |
|---|---|---|---|
| `sheets/tiles_terrain.png` | tiles | `640×704` | 20×22 tiles (32×32), 25 intact blocks, 195 active tiles |
| `sheets/tiles_architecture.png` | tiles | `640×896` | 20×28 tiles (32×32), 42 intact blocks, 221 active tiles |
| `sheets/tiles_floors.png` | tiles | `512×320` | 16×10 tiles (32×32), 13 intact blocks, 82 active tiles |
| `sheets/tiles_furniture.png` | tiles | `640×736` | 20×23 tiles (32×32), 47 intact blocks, 194 active tiles |
| `sheets/tiles_props.png` | tiles | `640×608` | 20×19 tiles (32×32), 44 intact blocks, 133 active tiles |
| `sheets/char_dylan.png` | character | `576×256` | 9×4 frames (64×64) — actor `dylan` |
| `sheets/char_gianni.png` | character | `576×256` | 9×4 frames (64×64) — actor `gianni` |
| `sheets/char_mary.png` | character | `576×256` | 9×4 frames (64×64) — actor `mary` |
| `sheets/char_missy.png` | character | `576×256` | 9×4 frames (64×64) — actor `missy` |
| `sheets/char_frisket.png` | character | `576×256` | 9×4 frames (64×64) — actor `frisket` |
| `sheets/npc_guy.png` | npc | `576×256` | 9×4 frames (64×64) — actor `guy` |
| `sheets/npc_guy2.png` | npc | `576×256` | 9×4 frames (64×64) — actor `guy2` |
| `sheets/npc_girl.png` | npc | `576×256` | 9×4 frames (64×64) — actor `girl` |
| `sheets/npc_granny.png` | npc | `576×256` | 9×4 frames (64×64) — actor `granny` |
| `sheets/npc_attendant.png` | npc | `576×256` | 9×4 frames (64×64) — actor `attendant` |
| `sheets/creature_dog.png` | creature | `64×32` | 2×1 frames (32×32) — actor `dog` |
| `sheets/creature_goat.png` | creature | `64×32` | 2×1 frames (32×32) — actor `goat` |
| `sheets/creature_giant_goat.png` | creature | `128×64` | 2×1 frames (64×64) — actor `giant_goat` |
| `sheets/creature_kangaroo.png` | creature | `96×48` | 2×1 frames (48×48) — actor `kangaroo` |
| `sheets/creature_spider.png` | creature | `64×32` | 2×1 frames (32×32) — actor `spider` |
| `sheets/ui_hud.png` | ui | `512×320` | 50 named sprite regions (see `sheets_annotated/ui_hud.png`) |
| `sheets/objects_fx.png` | objects_fx | `640×512` | 71 named sprite regions (see `sheets_annotated/objects_fx.png`) |
| `sheets/highway.png` | highway | `512×544` | 13 named sprite regions (see `sheets_annotated/highway.png`) |
| `sheets/title_logo.png` | title | `180×92` | PARTY STREET tilted red & teal street-sign logo with corner sparkles (180x92 native, drawn at 2x = 360x184) |
| `sheets/backdrop_cuenca.png` | backdrop | `400×240` | Title backdrop 1: Cuenca, Ecuador sunset with terracotta rooftops, Andean hills, festive bunting, and the three blue cathedral domes (400x240, drawn at 2x) |
| `sheets/backdrop_airport.png` | backdrop | `400×240` | Title backdrop 2: Airport departure concourse overlooking runway, control tower, waiting seats, and a climbing red-and-cream airliner (400x240, drawn at 2x) |
| `sheets/backdrop_outback.png` | backdrop | `400×240` | Title backdrop 3: Western Australia outback sunset highway winding into red dirt, gum trees, windmill, and blue hatchback (400x240, drawn at 2x) |
| `sheets/title_terrace.png` | title | `400×60` | Title screen foreground cobblestone walkway ledge with warm sunset rim highlight and dark footer bar (400x60, drawn at 2x at bottom of title screen) |
| `sheets/backdrop_ending.png` | backdrop | `400×240` | Ending screen sunset/night city skyline with glowing windows, balcony railing, and cobblestone promenade (400x240, drawn at 2x; characters walk live in front) |
| `sheets/backdrop_highway_day.png` | backdrop | `400×96` | Out of Perth highway daytime sky with warm golden sun & drifting clouds (400x96, drawn at 2x) |
| `sheets/backdrop_highway_dusk.png` | backdrop | `400×96` | Out of Perth highway twilight/nightfall sky with stars, purple-coral sunset, low sun & clouds (400x96, drawn at 2x) |
| `sheets/icon.png` | icon | `500×500` | Browser favicon / game icon |

### A. Tile Sheets (`32×32` grid, multi-tile objects kept intact with 1-tile padding)

#### `tiles_terrain.png` — `640×704` (20 cols × 22 rows, 195 tiles)
Annotated guide: `sheets_annotated/tiles_terrain.png`

| Block | Pixel Rect (`x,y,w,h`) | Grid | Source Asset(s) | Used In Maps |
|---|---|---|---|---|
| `#1` | `0,0,288,256` | 9×8 | lpc_custom | bush, farm, perth, road |
| `#2` | `320,0,192,256` | 6×8 | trees_summer | bus, street, yard |
| `#3` | `544,0,96,160` | 3×5 | trees_summer | street |
| `#4` | `0,288,160,128` | 5×4 | lpc_custom | bush, road |
| `#5` | `192,288,96,128` | 3×4 | lpc_custom | bush, farm, perth, road |
| `#6` | `320,288,96,128` | 3×4 | terrain_summer | bus, street, yard |
| `#7` | `448,288,96,96` | 3×3 | lpc_custom | bush, farm, perth, road |
| `#8` | `0,448,96,96` | 3×3 | lpc_custom | bush |
| `#9` | `128,448,96,96` | 3×3 | terrain_summer | bus, street, yard |
| `#10` | `256,448,32,96` | 1×3 | sidewalk_terrain | bus, perth, street |
| `#11` | `320,448,224,64` | 7×2 | flowers | street, yard |
| `#12` | `0,576,160,64` | 5×2 | wildflowers_summer | street |
| `#13` | `192,576,64,64` | 2×2 | lpc_custom | bush, farm, road |
| `#14` | `288,576,64,64` | 2×2 | terrain_summer | yard |
| `#15` | `384,576,96,32` | 3×1 | lpc_custom | bush, road |
| `#16` | `512,576,96,32` | 3×1 | plants_summer | code, street, yard |
| `#17` | `0,672,96,32` | 3×1 | trees_summer | bus, bush, farm, perth, road, street, yard |
| `#18` | `128,672,64,32` | 2×1 | lpc_custom | bush, farm, road |
| `#19` | `224,672,32,32` | 1×1 | base_road_tile | bus, perth, road |
| `#20` | `288,672,32,32` | 1×1 | lpc_custom | airport, bush |
| `#21` | `352,672,32,32` | 1×1 | traffic_markings | bus, perth, road |
| `#22` | `416,672,32,32` | 1×1 | traffic_markings | street |
| `#23` | `480,672,32,32` | 1×1 | wildflowers_summer | street |
| `#24` | `544,672,32,32` | 1×1 | wildflowers_summer | street |
| `#25` | `608,672,32,32` | 1×1 | wildflowers_summer | street |

#### `tiles_architecture.png` — `640×896` (20 cols × 28 rows, 221 tiles)
Annotated guide: `sheets_annotated/tiles_architecture.png`

| Block | Pixel Rect (`x,y,w,h`) | Grid | Source Asset(s) | Used In Maps |
|---|---|---|---|---|
| `#1` | `0,0,192,192` | 6×6 | Grainy Plain Wall | airport, bus, perth, street |
| `#2` | `224,0,96,192` | 3×6 | Jagged Stone Walls | cellar, code, den |
| `#3` | `352,0,128,128` | 4×4 | Plain Fence A | farm, road, yard |
| `#4` | `0,224,192,96` | 6×3 | Grainy Plain Wall | street, yard |
| `#5` | `224,224,96,96` | 3×3 | Floral Wallpaper A | code, hall |
| `#6` | `352,224,96,96` | 3×3 | Hipped Shingle Roof A | street |
| `#7` | `480,224,96,96` | 3×3 | Painted Walls | room |
| `#8` | `0,352,96,96` | 3×3 | Painted Walls | home |
| `#9` | `128,352,96,96` | 3×3 | Striped Wallpaper A | mary |
| `#10` | `256,352,96,96` | 3×3 | lpc_custom | bus, street, yard |
| `#11` | `384,352,64,96` | 2×3 | Fountain A | airport, street |
| `#12` | `480,352,64,96` | 2×3 | Siding, Plain | farm |
| `#13` | `576,352,32,96` | 1×3 | Siding, Plain | farm |
| `#14` | `0,480,32,96` | 1×3 | Siding, Plain | farm |
| `#15` | `64,480,32,96` | 1×3 | Stone Pillar A | airport |
| `#16` | `128,480,32,96` | 1×3 | Stone Pillar A | hall |
| `#17` | `192,480,32,96` | 1×3 | Stone Pillar A | cellar |
| `#18` | `256,480,256,64` | 8×2 | lpc_custom | airport, farm, perth, plane, street, yard |
| `#19` | `0,608,224,64` | 7×2 | lpc_custom | plane |
| `#20` | `256,608,96,64` | 3×2 | party_fixtures | airport |
| `#21` | `384,608,64,64` | 2×2 | Arched Double Doors A | farm, street |
| `#22` | `480,608,64,64` | 2×2 | Arched Double Doors A | hall |
| `#23` | `576,608,64,64` | 2×2 | Arched Double Doors A | cellar |
| `#24` | `0,704,64,64` | 2×2 | Wood Interior Stairs A | cellar, hall |
| `#25` | `96,704,32,64` | 1×2 | 12 Panel Door A | bus, farm, home, perth, street, yard |
| `#26` | `160,704,32,64` | 1×2 | Brick Chimney A | farm, street, yard |
| `#27` | `224,704,96,32` | 3×1 | Ornamental Fence A | street |
| `#28` | `352,704,96,32` | 3×1 | Ornamental Fence B | street |
| `#29` | `480,704,96,32` | 3×1 | party_fixtures | airport, bus, den, home, perth, street, yard |
| `#30` | `0,800,64,32` | 2×1 | Ornamental Windows A | farm, home, mary, room |
| `#31` | `96,800,64,32` | 2×1 | Ornamental Windows A | farm, home, mary, room |
| `#32` | `192,800,64,32` | 2×1 | party_fixtures | airport |
| `#33` | `288,800,32,32` | 1×1 | Doorframe A | bus, farm, home, perth, street, yard |
| `#34` | `352,800,32,32` | 1×1 | Drain A | cellar |
| `#35` | `416,800,32,32` | 1×1 | Short Steps A | bus, farm, perth, street, yard |
| `#36` | `480,800,32,32` | 1×1 | Siding, Plain | farm |
| `#37` | `544,800,32,32` | 1×1 | Siding, Plain | farm |
| `#38` | `608,800,32,32` | 1×1 | Siding, Plain | farm |
| `#39` | `0,864,32,32` | 1×1 | Siding, Plain | farm |
| `#40` | `64,864,32,32` | 1×1 | Stone Windows A | bus, perth, street, yard |
| `#41` | `128,864,32,32` | 1×1 | Stone Windows A | bus, perth, street, yard |
| `#42` | `192,864,32,32` | 1×1 | party_fixtures | airport |

#### `tiles_floors.png` — `512×320` (16 cols × 10 rows, 82 tiles)
Annotated guide: `sheets_annotated/tiles_floors.png`

| Block | Pixel Rect (`x,y,w,h`) | Grid | Source Asset(s) | Used In Maps |
|---|---|---|---|---|
| `#1` | `0,0,416,192` | 13×6 | Diamond Rug, tiling, Wood Floor A | airport, code, den, hall, home, mary, room |
| `#2` | `448,0,32,64` | 1×2 | Tile B | airport |
| `#3` | `0,224,128,32` | 4×1 | party_fixtures | airport |
| `#4` | `160,224,96,32` | 3×1 | Wood Floor A | den, home, mary, room |
| `#5` | `288,224,32,32` | 1×1 | Diamond Tile B | home |
| `#6` | `352,224,32,32` | 1×1 | Geometric Carpet C | airport |
| `#7` | `416,224,32,32` | 1×1 | Geometric Carpet C | plane |
| `#8` | `480,224,32,32` | 1×1 | Gritty Dirt | cellar, code |
| `#9` | `0,288,32,32` | 1×1 | Herringbone A | airport |
| `#10` | `64,288,32,32` | 1×1 | Tile B | airport |
| `#11` | `128,288,32,32` | 1×1 | Wood Floor B | airport |
| `#12` | `192,288,32,32` | 1×1 | lpc_custom | airport, cellar, den, hall, home, mary, plane, room |
| `#13` | `256,288,32,32` | 1×1 | party_fixtures | airport |

#### `tiles_furniture.png` — `640×736` (20 cols × 23 rows, 194 tiles)
Annotated guide: `sheets_annotated/tiles_furniture.png`

| Block | Pixel Rect (`x,y,w,h`) | Grid | Source Asset(s) | Used In Maps |
|---|---|---|---|---|
| `#1` | `0,0,96,128` | 3×4 | Table, Ornate Wood | home |
| `#2` | `128,0,64,128` | 2×4 | Beds, Double C | mary, room |
| `#3` | `224,0,224,96` | 7×3 | Crate, TV, Widescreen | bush, cellar, den, farm, hall, home, yard |
| `#4` | `480,0,160,96` | 5×3 | Chest, Planter | airport, bus, cellar, den, hall, home, mary, perth, room, street, yard |
| `#5` | `0,160,128,96` | 4×3 | Desk, Vanity, Lighting, Outdoors | bus, farm, mary, perth, street |
| `#6` | `160,160,128,96` | 4×3 | Fireplace, Lighting, Floor | airport, cellar, den, home |
| `#7` | `320,160,96,96` | 3×3 | Fireplace | hall |
| `#8` | `448,160,64,96` | 2×3 | Cabinet | airport, den, hall, home, mary, room |
| `#9` | `544,160,32,96` | 1×3 | Clock, Grandfather | hall |
| `#10` | `608,160,32,96` | 1×3 | Table, Rough Wood | hall |
| `#11` | `0,288,192,64` | 6×2 | Desk, Office | airport, hall, home, mary, plane, room |
| `#12` | `224,288,96,64` | 3×2 | Countertop | home |
| `#13` | `352,288,96,64` | 3×2 | Sofa, Casual A | hall |
| `#14` | `480,288,96,64` | 3×2 | Sofa, Casual A | room |
| `#15` | `0,384,96,64` | 3×2 | TV, Widescreen | home |
| `#16` | `128,384,96,64` | 3×2 | Table, Card | den, home, mary, room |
| `#17` | `256,384,96,64` | 3×2 | Vending Machine | airport |
| `#18` | `384,384,64,64` | 2×2 | Dresser | home, mary, room |
| `#19` | `480,384,64,64` | 2×2 | Mirror, Standing | airport, hall, mary |
| `#20` | `576,384,32,64` | 1×2 | Barrel | bush, cellar, den, farm, hall, yard |
| `#21` | `0,480,32,64` | 1×2 | Fridge | den, home |
| `#22` | `64,480,32,64` | 1×2 | Lighting, Floor | hall |
| `#23` | `128,480,32,64` | 1×2 | Lighting, Floor | mary |
| `#24` | `192,480,32,64` | 1×2 | Oven, Modern | home |
| `#25` | `256,480,32,64` | 1×2 | Standing Screen | mary |
| `#26` | `320,480,32,64` | 1×2 | Water Cooler | bus, den, plane |
| `#27` | `384,480,192,32` | 6×1 | Ottoman, Long A | airport, bus, mary, perth, room, street |
| `#28` | `0,576,128,32` | 4×1 | Chair, Dining C | airport, home, mary |
| `#29` | `160,576,128,32` | 4×1 | party_fixtures | airport |
| `#30` | `320,576,96,32` | 3×1 | Sofa Set, Casual A | home, mary |
| `#31` | `448,576,64,32` | 2×1 | Chair, Dining C | hall |
| `#32` | `544,576,64,32` | 2×1 | Sofa Set, Casual A | den, home |
| `#33` | `0,640,64,32` | 2×1 | Trough | farm |
| `#34` | `96,640,32,32` | 1×1 | Bar Stools | home |
| `#35` | `160,640,32,32` | 1×1 | Bar Stools | mary |
| `#36` | `224,640,32,32` | 1×1 | Bin | bus, perth, street |
| `#37` | `288,640,32,32` | 1×1 | Bin | airport |
| `#38` | `352,640,32,32` | 1×1 | Bin | perth |
| `#39` | `416,640,32,32` | 1×1 | Cabinet | home |
| `#40` | `480,640,32,32` | 1×1 | Chair, Office | mary, room |
| `#41` | `544,640,32,32` | 1×1 | Dress Form | airport |
| `#42` | `608,640,32,32` | 1×1 | Dress Form | airport |
| `#43` | `0,704,32,32` | 1×1 | Dress Form | airport |
| `#44` | `64,704,32,32` | 1×1 | Dress Form | airport |
| `#45` | `128,704,32,32` | 1×1 | Dress Form | airport |
| `#46` | `192,704,32,32` | 1×1 | End Table | den, home, mary, room |
| `#47` | `256,704,32,32` | 1×1 | Sink, Countertop | home, plane |

#### `tiles_props.png` — `640×608` (20 cols × 19 rows, 133 tiles)
Annotated guide: `sheets_annotated/tiles_props.png`

| Block | Pixel Rect (`x,y,w,h`) | Grid | Source Asset(s) | Used In Maps |
|---|---|---|---|---|
| `#1` | `0,0,96,128` | 3×4 | lpc_custom | bus, perth, street |
| `#2` | `128,0,512,96` | 16×3 | lpc_custom | airport, bush, cellar, code, den, farm, hall, home, mary, perth, plane, road, room, street, yard |
| `#3` | `0,160,192,96` | 6×3 | lpc_custom | bus |
| `#4` | `224,160,64,96` | 2×3 | Hay & Straw | farm |
| `#5` | `320,160,192,64` | 6×2 | lpc_custom | airport, bus, cellar, den, farm, hall, home, mary, perth, road, room, street, yard |
| `#6` | `544,160,96,64` | 3×2 | lpc_custom | code, perth, road |
| `#7` | `0,288,64,64` | 2×2 | Curtains | home, room |
| `#8` | `96,288,64,64` | 2×2 | Curtains | mary |
| `#9` | `192,288,32,64` | 1×2 | Fabric Baskets | airport |
| `#10` | `256,288,32,64` | 1×2 | Fabric Baskets | airport |
| `#11` | `320,288,160,32` | 5×1 | party_fixtures | airport, bus, cellar, den, farm, hall |
| `#12` | `512,288,128,32` | 4×1 | party_fixtures | bus, perth, road, street |
| `#13` | `0,384,96,32` | 3×1 | Posters | den, mary, room |
| `#14` | `128,384,64,32` | 2×1 | Dishes A | airport, hall, home, mary, room |
| `#15` | `224,384,64,32` | 2×1 | Laptop | airport, den, room |
| `#16` | `320,384,64,32` | 2×1 | Loose Paper | airport, hall, home, mary, room |
| `#17` | `416,384,64,32` | 2×1 | Lumber | bush, farm |
| `#18` | `512,384,64,32` | 2×1 | traffic_sign_arrow | street |
| `#19` | `608,384,32,32` | 1×1 | Bread A | airport, home |
| `#20` | `0,448,32,32` | 1×1 | Cheese A | code, home |
| `#21` | `64,448,32,32` | 1×1 | Coffee Maker | airport, home, mary, plane |
| `#22` | `128,448,32,32` | 1×1 | Dungeon Elements | cellar, hall |
| `#23` | `192,448,32,32` | 1×1 | Fire, Camp | bush |
| `#24` | `256,448,32,32` | 1×1 | Fire, Fireplace | hall, home |
| `#25` | `320,448,32,32` | 1×1 | Games | den, home, room |
| `#26` | `384,448,32,32` | 1×1 | Hamburgers | airport, den |
| `#27` | `448,448,32,32` | 1×1 | Hamburgers | mary |
| `#28` | `512,448,32,32` | 1×1 | Herbs & Spices | code, home |
| `#29` | `576,448,32,32` | 1×1 | Kitchen Clutter A | home |
| `#30` | `0,512,32,32` | 1×1 | Kitchen Clutter A | airport, code, hall, home, mary, room |
| `#31` | `64,512,32,32` | 1×1 | Laptop | airport, mary |
| `#32` | `128,512,32,32` | 1×1 | Lighting, Table | mary, room |
| `#33` | `192,512,32,32` | 1×1 | Lighting, Wall | den, hall |
| `#34` | `256,512,32,32` | 1×1 | Lighting, Wall | cellar |
| `#35` | `320,512,32,32` | 1×1 | Lumber | bush |
| `#36` | `384,512,32,32` | 1×1 | Meals | code, home |
| `#37` | `448,512,32,32` | 1×1 | Paintings, Portraits | hall |
| `#38` | `512,512,32,32` | 1×1 | Paintings, Portraits | hall |
| `#39` | `576,512,32,32` | 1×1 | Paintings, Still Life | mary |
| `#40` | `0,576,32,32` | 1×1 | Rotary Phones | home |
| `#41` | `64,576,32,32` | 1×1 | Skeletons A | cellar |
| `#42` | `128,576,32,32` | 1×1 | sign_poles | street |
| `#43` | `192,576,32,32` | 1×1 | sign_poles | street |
| `#44` | `256,576,32,32` | 1×1 | traffic_cones | bus, road |

### B. Characters, NPCs & Creatures

| File | Dimensions | Frame Grid | Description |
|---|---|---|---|
| `char_dylan.png` | `576×256` | 9×4 of `64×64` | Main cast (protagonist): Dylan — spiky brown hair, green sweater, blue jeans, dark shoes. 9 cols x 4 rows of 64x64 (rows: down, left, right, up; col 0 idle, cols 1-8 walk). |
| `char_gianni.png` | `576×256` | 9×4 of `64×64` | Main cast: Gianni — spiky black hair, bright blue collared shirt, dark grey pants, white sneakers. 9x4 of 64x64. |
| `char_mary.png` | `576×256` | 9×4 of `64×64` | Main cast: Mary — shoulder-length brown hair, purple top, dark leggings/pants, dark shoes. 9x4 of 64x64. |
| `char_missy.png` | `576×256` | 9×4 of `64×64` | Main cast & boss: Missy — short reddish-brown hair, red t-shirt, blue shorts, brown boots. 9x4 of 64x64. |
| `char_frisket.png` | `576×256` | 9×4 of `64×64` | Main cast & boss: Frisket — blonde hair, teal/cyan shirt, brown pants, dark boots. 9x4 of 64x64. |
| `npc_guy.png` | `576×256` | 9×4 of `64×64` | NPC traveller/commuter (male 1) — tintable clothing for airport crowds & bus queue enemies. 9x4 of 64x64. |
| `npc_guy2.png` | `576×256` | 9×4 of `64×64` | NPC traveller/commuter (male 2) — tintable clothing for airport crowds & bus queue enemies. 9x4 of 64x64. |
| `npc_girl.png` | `576×256` | 9×4 of `64×64` | NPC traveller/commuter (female) — tintable clothing for airport crowds & bus queue enemies. 9x4 of 64x64. |
| `npc_granny.png` | `576×256` | 9×4 of `64×64` | NPC traveller/commuter (older woman with silver hair) — airport crowds, lost luggage NPC, bus queue. 9x4 of 64x64. |
| `npc_attendant.png` | `576×256` | 9×4 of `64×64` | NPC airport attendant / ticket lady — airport crowds & uniform character. 9x4 of 64x64. |
| `creature_dog.png` | `64×32` | 2×1 of `32×32` | Mitzi the dog — cute terrier/dog in Missy's backyard cutscene. 2 frames of 32x32 (facing right; flipped left in code). |
| `creature_goat.png` | `64×32` | 2×1 of `32×32` | Australian farm/highway goat — white farm goat enemy & road hazard. 2 frames of 32x32. |
| `creature_giant_goat.png` | `128×64` | 2×1 of `64×64` | Giant Goat boss — oversized horned white goat boss at Frisket's farm. 2 frames of 64x64. |
| `creature_kangaroo.png` | `96×48` | 2×1 of `48×48` | Australian kangaroo — brown kangaroo enemy in the bush & highway hazard. 2 frames of 48x48. |
| `creature_spider.png` | `64×32` | 2×1 of `32×32` | Creepy purple-black spider enemy with glowing pink eyes in the bush, dark hall, and cellar. 2 walk frames of 32x32. |

### C. UI, Gameplay Objects, Combat FX & Highway Sprite Sheets

#### `ui_hud.png` — `512×320` (50 sprites)
Annotated guide: `sheets_annotated/ui_hud.png`

| Sprite Name | Pixel Rect (`x,y,w,h`) | Description |
|---|---|---|
| `panel_default` | `0,0,48,48` | Default HUD/menu box (9-slice, 16px corners) |
| `panel_dialog` | `48,0,48,48` | Dialogue box & title menu frame (9-slice, lavender edge) |
| `panel_gold` | `96,0,48,48` | Gold-trimmed panel (Dylan nameplate, result box, prompts) |
| `panel_mint` | `144,0,48,48` | Mint-trimmed panel (Gianni nameplate, toasts, shop signs) |
| `panel_blue` | `192,0,48,48` | Blue-trimmed panel (Frisket nameplate, map, keycaps, frost) |
| `panel_pink` | `240,0,48,48` | Pink-trimmed panel (Mary nameplate, warnings, danger) |
| `panel_purple` | `288,0,48,48` | Purple-trimmed panel (Missy nameplate) |
| `panel_slate` | `336,0,48,48` | Airport departure board panel (steel-blue trim) |
| `panel_menu_hi` | `384,0,48,48` | Selected menu row gold highlight bar |
| `bar_track_dark` | `0,64,32,16` | Dark recessed meter track (3-slice horizontal) |
| `bar_fill_mint` | `32,64,32,16` | Mint progress fill (dash, turbo, highway distance, search) |
| `bar_fill_pink` | `64,64,32,16` | Pink HP bar fill (boss & enemy health) |
| `bar_fill_gold` | `96,64,32,16` | Gold fill (pizza toss perfect zone) |
| `bar_fill_blue` | `128,64,32,16` | Blue fill (frost freeze countdown bar) |
| `bar_cursor` | `160,64,16,32` | Pizza toss timing meter moving needle |
| `bar_divider` | `176,64,8,24` | Highway progress bar leg divider tick |
| `lane_pip_safe` | `192,64,32,16` | Highway safe lane indicator pip (mint) |
| `lane_pip_danger` | `224,64,32,16` | Highway blocked lane indicator pip (pink) |
| `heart_full` | `0,112,32,32` | Full health heart (pink) |
| `heart_empty` | `32,112,32,32` | Empty health heart (muted purple) |
| `star_full` | `64,112,32,32` | Filled gold star (clear rating, arcade, pizza toss) |
| `star_empty` | `96,112,32,32` | Unfilled empty star |
| `pin_gold` | `0,160,32,32` | Bouncing downward pin (Dylan / default objective) |
| `pin_mint` | `32,160,32,32` | Bouncing downward pin (Gianni / airport player) |
| `pin_pink` | `64,160,32,32` | Bouncing downward pin (Mary) |
| `pin_purple` | `96,160,32,32` | Bouncing downward pin (Missy) |
| `pin_blue` | `128,160,32,32` | Bouncing downward pin (Frisket / luggage objective) |
| `arrow_gold` | `160,160,32,32` | Off-screen objective arrow pointing right (rotated in code) |
| `arrow_blue` | `192,160,32,32` | Off-screen luggage/sidequest arrow pointing right |
| `menu_cursor` | `224,160,32,32` | Menu selection cursor arrow (dark ink) |
| `chevron_left` | `256,160,32,32` | Leader select left arrow |
| `chevron_right` | `288,160,32,32` | Leader select right arrow |
| `icon_pause` | `0,208,32,32` | Pause icon (top-right corner during dialogue) |
| `icon_plane` | `32,208,32,32` | Airplane icon (airport HUD timer & map) |
| `icon_check` | `64,208,32,32` | Mint checkmark icon (found friends, completed pads, visited shops) |
| `icon_excl_pink` | `96,208,32,32` | Pink exclamation alert (enemy attack telegraph) |
| `icon_excl_gold` | `128,208,32,32` | Gold exclamation alert (cutscene surprise) |
| `icon_quest` | `160,208,32,32` | Blue question mark icon (airport side-quest NPC) |
| `icon_music_gold` | `192,208,32,32` | Gold music note (phone ring, street music) |
| `icon_music_pink` | `224,208,32,32` | Pink music note (airplane k-pop) |
| `icon_music_mint` | `256,208,32,32` | Mint music note (Perth arrival) |
| `icon_phone` | `288,208,32,32` | Phone icon (Mary calling) |
| `icon_dollar` | `320,208,32,32` | Dollar sign icon (finding money on Party Street) |
| `icon_frost` | `352,208,32,32` | Snowflake icon (frost freeze timer & pickup) |
| `icon_walkway_arrows` | `384,208,32,32` | Bi-directional moving walkway arrows |
| `map_dot_mint` | `0,256,16,16` | Map dot (player position) |
| `map_dot_blue` | `16,256,16,16` | Map dot (lost luggage / side quest) |
| `map_dot_gold` | `32,256,16,16` | Map dot (friends / exit / maze objectives) |
| `gate_ring_off` | `64,256,32,32` | Highway HUD uncollected gate ring |
| `gate_ring_on` | `96,256,32,32` | Highway HUD collected gate ring with star |

#### `objects_fx.png` — `640×512` (71 sprites)
Annotated guide: `sheets_annotated/objects_fx.png`

| Sprite Name | Pixel Rect (`x,y,w,h`) | Description |
|---|---|---|
| `sawblade_0` | `0,0,48,48` | Spinning garden sawblade frame 1 (pink hub) |
| `sawblade_1` | `48,0,48,48` | Spinning garden sawblade frame 2 (rotated teeth) |
| `sawblade_frozen` | `96,0,48,48` | Frozen garden sawblade (blue hub when frost active) |
| `pad_idle` | `144,0,48,48` | Garden floor pad — inactive (grey) |
| `pad_active` | `192,0,48,48` | Garden floor pad — next target (gold) |
| `pad_done` | `240,0,48,48` | Garden floor pad — activated/safe zone (mint) |
| `frost_pickup` | `288,0,48,48` | Garden frost/snowflake bonus pickup orb |
| `laser_emitter_off` | `336,0,32,32` | Garden laser gate post (safe/standby) |
| `laser_emitter_on` | `368,0,32,32` | Garden laser gate post (active/firing) |
| `laser_beam_warn` | `400,0,16,64` | Laser gate warning beam (gold) |
| `laser_beam_on` | `416,0,16,64` | Laser gate active lethal beam (pink/white) |
| `blade_rail` | `448,0,32,16` | Sawblade ground track rail tile |
| `trap_ring_warn` | `480,0,48,48` | Spike trap warning ring (gold) |
| `trap_ring_active` | `528,0,48,48` | Spike trap active danger ring (pink) |
| `spiderweb` | `0,64,80,56` | Hall maze spiderweb obstacle (lavender-white) |
| `spiderweb_near` | `80,64,80,56` | Spiderweb highlighted pink when player is close enough to cut |
| `key_gold` | `176,64,32,32` | Golden key pickup (Missing Missy hall maze) |
| `torch_unlit` | `208,64,32,48` | Unlit/collectible torch or wall lamp (gold flame) |
| `torch_lit` | `240,64,32,48` | Lit lamp / activated beacon (mint flame) |
| `maze_gate_locked` | `288,64,80,72` | Locked maze exit barred gate (pink) |
| `maze_gate_open` | `368,64,80,72` | Unlocked maze exit gate (mint) |
| `maze_wall_hall` | `464,64,32,32` | Hall maze wall top cap tile (purple-brown) |
| `maze_wall_cellar` | `496,64,32,32` | Cellar maze wall top cap tile (slate blue) |
| `maze_runner_red` | `528,64,32,32` | Hall maze west-wing red/gold carpet runner tile |
| `maze_runner_teal` | `560,64,32,32` | Hall maze east-wing teal/gold carpet runner tile |
| `maze_runner_blue` | `592,64,32,32` | Cellar maze blue carpet runner tile |
| `pizza_base` | `0,144,176,88` | McMartin pizza crust & tomato sauce base for the toss minigame |
| `flag_gold` | `192,144,48,64` | Australian bush checkpoint flag (unclaimed gold) |
| `flag_mint` | `240,144,48,64` | Australian bush checkpoint flag (captured mint) |
| `flag_ring_base` | `288,144,88,88` | Bush flag ground capture ring track (dark ink) |
| `flag_ring_gold` | `376,144,88,88` | Bush flag capture ring progress (gold) |
| `flag_ring_mint` | `464,144,88,88` | Bush flag capture ring completed (mint) |
| `luggage_cart` | `0,240,112,48` | Airport runaway luggage cart chassis (wheels, flatbed, push handle) |
| `walkway_0` | `128,240,64,32` | Airport moving walkway conveyor tile frame 1 |
| `walkway_1` | `192,240,64,32` | Airport moving walkway conveyor tile frame 2 |
| `seated_legs_side` | `272,240,32,32` | Seated character bent knees & shoes (side view, flipped for left) |
| `seated_legs_front` | `304,240,32,32` | Seated character knees (front view, airplane seats) |
| `tv_screen_0` | `352,240,96,56` | Frisket's gaming den animated TV display frame 1 |
| `tv_screen_1` | `448,240,96,56` | Frisket's gaming den animated TV display frame 2 |
| `hazard_stripe_warn` | `544,240,96,40` | Australian bush red trail hazard warning strip |
| `bolt_pink` | `0,304,32,32` | Enemy energy bolt projectile (pink with white star core) |
| `bolt_mint` | `32,304,32,32` | Reflected player energy bolt projectile (mint) |
| `slash_white` | `64,304,96,96` | Player melee slash arc (combo hit 1 & 2, white/mint) |
| `slash_gold` | `160,304,96,96` | Player heavy melee slash arc (combo finisher 3, gold) |
| `shockwave_ring` | `256,304,96,96` | Boss expanding circular shockwave ring (pink/white) |
| `shield_blue` | `352,304,96,96` | Ticket attendant protective blue energy shield |
| `team_burst` | `448,304,96,96` | Party team-strike mint burst ring |
| `tell_ring_pink` | `544,304,96,96` | Enemy melee/wave attack telegraph warning circle |
| `tell_dash_lane` | `0,416,128,32` | Enemy charge/dash telegraph lane (rotated & stretched) |
| `tag_badge` | `144,416,48,48` | Airport tag-sprint numbered checkpoint badge |
| `bag_ring_blue` | `192,416,48,48` | Airport lost luggage target ring (blue) |
| `goal_ring_gold` | `240,416,48,48` | Generic golden objective target ring |
| `floor_badge_safe` | `288,416,32,32` | Boss floor volley safe lane checkmark badge (mint) |
| `floor_badge_danger` | `320,416,32,32` | Boss floor volley danger lane exclamation badge (pink) |
| `spark_gold` | `368,416,16,16` | Gold 4-point sparkle/hit spark |
| `spark_mint` | `384,416,16,16` | Mint 4-point dash/win spark |
| `spark_pink` | `400,416,16,16` | Pink 4-point damage/boss spark |
| `spark_paper` | `416,416,16,16` | Cream-white 4-point highlight sparkle |
| `steam_puff` | `432,416,16,16` | Kitchen cooking steam puff particle |
| `water_ripple` | `448,416,16,16` | Water shimmer ripple particle |
| `water_drop` | `464,416,16,16` | Fountain spray water droplet |
| `ember` | `480,416,16,16` | Fireplace rising ember particle |
| `rain_drop` | `496,416,16,16` | Garden rain streak particle |
| `bush_leaf` | `512,416,16,16` | Australian bush blowing dust/leaf particle |
| `bag_marker_pink` | `544,416,16,16` | Hostile runaway baggage pink warning triangle |
| `shadow_actor` | `368,448,48,16` | Soft ground contact shadow under characters & animals |
| `shadow_gold` | `416,448,48,16` | Active speaker ground halo (Dylan - gold) |
| `shadow_mint` | `464,448,48,16` | Active speaker ground halo (Gianni - mint) |
| `shadow_pink` | `512,448,48,16` | Active speaker ground halo (Mary - pink) |
| `shadow_purple` | `560,448,48,16` | Active speaker ground halo (Missy - purple) |
| `shadow_blue` | `560,464,48,16` | Active speaker ground halo (Frisket - blue) |

#### `highway.png` — `512×544` (13 sprites)
Annotated guide: `sheets_annotated/highway.png`

| Sprite Name | Pixel Rect (`x,y,w,h`) | Description |
|---|---|---|
| `car_normal` | `0,0,144,112` | Player red hatchback car (rear view, normal taillights; license plate center blank for driver initials) |
| `car_brake` | `144,0,144,112` | Player red hatchback car (rear view, pink brake lights glowing) |
| `car_shadow` | `288,0,144,40` | Car ground shadow oval |
| `turbo_flame_0` | `448,0,24,48` | Car turbo boost exhaust flame frame 1 |
| `turbo_flame_1` | `472,0,24,48` | Car turbo boost exhaust flame frame 2 |
| `slipstream_shield` | `0,128,192,192` | Slipstream turbo shield bubble with orbiting stars around the car |
| `slalom_gate` | `208,128,224,128` | Highway green/mint slalom boost gate arch with gold top star |
| `pickup_aura` | `432,128,80,80` | Mint glowing halo disc behind highway fuel & pizza pickups |
| `prop_reflector` | `0,464,32,64` | Roadside yellow-topped highway reflector post |
| `prop_streetlight` | `48,352,64,176` | Perth highway streetlight pole (arm pointing right, flipped on opposite side) |
| `prop_rock` | `128,464,112,64` | Red Dirt outback roadside boulder formation |
| `prop_tree_day` | `256,336,128,192` | Australian eucalyptus gum tree roadside prop (daytime) |
| `prop_tree_dusk` | `384,336,128,192` | Australian eucalyptus gum tree roadside prop (dusk/nightfall) |

### D. Title Logo, Backdrops & Game Icon

| File | Dimensions | Description |
|---|---|---|
| `title_logo.png` | `180×92` | PARTY STREET tilted red & teal street-sign logo with corner sparkles (180x92 native, drawn at 2x = 360x184). |
| `backdrop_cuenca.png` | `400×240` | Title backdrop 1: Cuenca, Ecuador sunset with terracotta rooftops, Andean hills, festive bunting, and the three blue cathedral domes (400x240, drawn at 2x). |
| `backdrop_airport.png` | `400×240` | Title backdrop 2: Airport departure concourse overlooking runway, control tower, waiting seats, and a climbing red-and-cream airliner (400x240, drawn at 2x). |
| `backdrop_outback.png` | `400×240` | Title backdrop 3: Western Australia outback sunset highway winding into red dirt, gum trees, windmill, and blue hatchback (400x240, drawn at 2x). |
| `title_terrace.png` | `400×60` | Title screen foreground cobblestone walkway ledge with warm sunset rim highlight and dark footer bar (400x60, drawn at 2x at bottom of title screen). |
| `backdrop_ending.png` | `400×240` | Ending screen sunset/night city skyline with glowing windows, balcony railing, and cobblestone promenade (400x240, drawn at 2x; characters walk live in front). |
| `backdrop_highway_day.png` | `400×96` | Out of Perth highway daytime sky with warm golden sun & drifting clouds (400x96, drawn at 2x). |
| `backdrop_highway_dusk.png` | `400×96` | Out of Perth highway twilight/nightfall sky with stars, purple-coral sunset, low sun & clouds (400x96, drawn at 2x). |
| `icon.png` | `500×500` | Browser favicon / game icon. |

---

## 3. In-Game Screenshots (`assets/party-street/screenshots/`)

Provide these screenshots alongside the sprite sheets so the model sees scale, camera framing, lighting/vignettes, and how UI/FX layer over the tilemaps:

| Screenshot | What It Shows |
|---|---|
| `screenshots/01_title_cuenca.png` | Title screen (Cuenca sunset backdrop, PARTY STREET street-sign logo, walking cast at 3× scale, cobblestone terrace, main menu 9-slice panel). |
| `screenshots/02_title_airport.png` | Title screen cycling to Airport terminal & climbing airliner backdrop. |
| `screenshots/03_title_outback.png` | Title screen cycling to Western Australia outback sunset road backdrop. |
| `screenshots/04_home_kitchen_talk.png` | Dylan's House kitchen cutscene — dialogue 9-slice box, nameplate, active speaker pin & halo, warm interior lighting. |
| `screenshots/05_home_pizza_toss.png` | McMartin Pizza toss minigame — pizza base sprite, ingredient tiles, gold/empty stars, timing meter bar + green/gold zones + needle. |
| `screenshots/06_mary_house_talk.png` | Mary's House interior cutscene — striped wallpaper, living room furniture, cast framing. |
| `screenshots/07_party_street_talk.png` | Party Street (Cuenca) exterior — cobblestone/road tiles, terracotta roofs, trees, flowers, dollar sign callout. |
| `screenshots/08_bus_queue_combat.png` | Cuenca Bus Terminal combat — city bus tiles, melee slash arc FX, commuter NPC enemies with HP bars, HUD hearts & dash bar. |
| `screenshots/09_trap_garden.png` | Missy's Backyard trap garden — hedges, spinning sawblades on rails, floor spikes with warning rings, laser gate, frost orb, numbered/completed pads. |
| `screenshots/10_airport_terminal.png` | Mariscal Lamar Airport terminal — bustling tintable NPC crowd, storefront glass, directional floor lanes, departure timer, found-friend badges, minimap. |
| `screenshots/11_airport_map_overlay.png` | Airport full directory map overlay — blue-trimmed 9-slice panel, shop visit checkmarks, color-coded map dots. |
| `screenshots/12_plane_flight.png` | 15-hour flight to Perth — airplane cabin interior tiles, seated character legs, floating pink music notes. |
| `screenshots/13_highway_out_of_perth.png` | Out of Perth OutRun highway — red hatchback car, turbo exhaust flames, slipstream shield bubble, gum trees, reflector posts, slalom gate, kangaroo/goat hazards, turbo/distance HUD. |
| `screenshots/14_australian_bush.png` | Australian Bush — red dirt, eucalyptus trees, outback rocks, kangaroo warning sign, checkpoint flag & radial capture ring. |
| `screenshots/15_farm_giant_goat.png` | Frisket's Farm boss arena — Giant Goat boss, red charge telegraph lane, pink `!` alert, fence & hay props, boss HP bar. |
| `screenshots/16_hall_keys_webs_spiders.png` | Frisket's Dark Hall maze — dark lantern vignette, maze wall caps & carpet runners, golden key, normal & highlighted spiderwebs, spider sprite with HP bar. |
| `screenshots/17_den_boss_fab_duo.png` | Frisket's Gaming Den final boss (The Fab Duo) — Missy + Frisket dual boss bars, floor volley safe ✓ / danger ! badges, rugs & bookshelves. |
| `screenshots/18_briefing_screen.png` | Minigame briefing screen — live preview frame, blue keycap boxes, leader selector with gold chevrons, hold-to-start bar. |
| `screenshots/19_ending_screen.png` | Ending credits screen — night city skyline backdrop, PARTY STREET logo, walking cast, THE END panel. |

---

## 4. How to Import the New Pixel Art Sheets Back Into the Game

1. Save the AI-generated replacement PNGs directly into `assets/party-street/sheets/`, keeping the exact same filenames and exact pixel dimensions listed above.
2. Run:
   ```bash
   just import-art
   ```
   This automatically validates every sheet's exact pixel dimensions against `manifest.json`, syncs the tile/character sheets into `game/images/`, and rebuilds `dist/Party Street.html`.
3. Verify everything plays and validates cleanly:
   ```bash
   ./test-browser && just validate
   ```
4. (Optional) Recapture updated screenshots to inspect your new art across all 19 scenes:
   ```bash
   uv run tools/capture_screenshots.py
   ```
