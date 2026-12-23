# Party Street — From-Scratch Tile Checklist (32×32 px per tile)

Every tile uses **16×16 native pixels**. Pack it at exactly 2× nearest-neighbor into its 32×32 cell. Each 2×2 block must have identical color and alpha, including text and outlines. Dimensions are given in tiles (`W×H`) and pixels.

---

## 1. Terrain & Outdoors (`tiles_terrain.png`)

### Ground & Water (tileable / autotile sets)
- **Cuenca grass + dirt edges**: 3×3 grass-on-dirt patch (`96×96`), 2×2 inner grass corners (`64×64`), 3×4 flat grass & brown dirt fills (`96×128`)
- **Australian outback grass + red dirt edges**: 3×3 dry yellow-grass on red-dirt patch (`96×96`), 2×2 inner corners (`64×64`), 3×4 dry grass & red dirt fills (`96×128`)
- **Water**: 1×1 open water tile (`32×32`) + 3×3 water shoreline on red dirt (`96×96`, center empty)
- **Roads & Sidewalks**:
  - 1×1 asphalt road tile (`32×32`)
  - 1×3 concrete sidewalk edge (top, middle, curb bottom — `32×96`)
  - 1×1 dashed horizontal lane stripe (`32×32`)
  - 1×1 vertical crosswalk stripes (`32×32`)

### Trees, Bushes & Foliage
- **Summer leafy trees** (Cuenca, yard, street): 3 variants — wide trunk (`3×4`), tall trunk (`3×4`), medium (`3×4`) + 3×1 tree ground shadow (`96×32`)
- **Pine / evergreen tree** (street): `3×5` (`96×160`)
- **Eucalyptus / gum trees** (Australian bush, farm, Perth, road): 4 variants — short/wide, gnarly, tall pale-bark, medium (`3×4` each)
- **Hedges & bushes**: 3×1 row of 3 bushes (`96×32` — middle bush is also the garden maze hedge!)
- **Dry outback grass tufts**: 3×1 row (`96×32`)
- **Outback red rock**: 2×1 boulder (`64×32`)
- **Flowers & wildflowers**:
  - Potted/garden flower patches (pink, red, blue, purple, yellow, orange — 11 tiles of `32×32`)
  - Scattered wildflowers on grass (11 tiles of `32×32`) + dry outback ground wildflowers (19 tiles of `32×32`)

---

## 2. Floors & Rugs (`tiles_floors.png`)

- **Wood floors**:
  - 3×1 warm wood plank shades (`96×32` — home, Mary's, room, den)
  - 1×1 dark wood planks (`32×32` — hall)
  - 1×1 diagonal herringbone wood (`32×32` — airport)
  - 1×1 light brown wood tile (`32×32` — airport)
- **Tiles & Carpets**:
  - 1×1 white diamond kitchen tile (`32×32` — home)
  - 1×2 pale grey airport floor tile (`32×64`)
  - 1×1 stone/herringbone grey tile (`32×32` — airport)
  - 1×1 light geometric carpet (`32×32` — airport)
  - 1×1 dark blue geometric carpet (`32×32` — plane)
  - 1×1 gritty dark cellar stone/dirt floor (`32×32` — cellar)
  - 1×1 solid dark void/out-of-bounds floor (`32×32`)
- **Airport Floor Lanes** (from `party_fixtures`):
  - 5×1 (`160×32`): Up chevron, left chevron, right chevron, horizontal yellow lane line, vertical yellow lane line
- **Decorative Rugs** (each is a 3×3 tiled rug = `96×96`):
  - Blue rug, Green rug, Gold rug, Purple rug, Dark charcoal rug, Slate grey rug, Cream rug (7 rugs total)

---

## 3. Architecture, Walls, Doors & Windows (`tiles_architecture.png`)

### Interior & Exterior Walls (each is a 3×3 top/mid/bottom wall set = `96×96` unless noted)
- **Cream painted wall** (home) — `3×3`
- **Pale blue-grey painted wall** (room) — `3×3`
- **Blue-and-white striped wallpaper** (Mary's house) — `3×3`
- **Dark floral manor wallpaper** (Frisket's hall) — `3×3`
- **Dark jagged stone cellar/dungeon wall** (cellar, den) — `3×6` (2 variants)
- **Stucco / grainy exterior walls** (Cuenca street, airport, bus, Perth, yard): warm cream, cool grey, light sand, brown stucco, peach stucco (5 sets of `3×3`)
- **Farmhouse wood siding** (farm): horizontal light-grey siding + brown vertical siding pieces (~15 tiles)
- **Stone brick wall + plaster trim** (exterior/yard): `3×1` (`96×32`)

### Roofs, Chimneys & Fountains
- **Red shingle roof** (street) — `3×3` (`96×96`)
- **Terracotta tile roof** (street, bus, yard) — `3×3` (`96×96`)
- **Brick chimney** (farm, street, yard) — `1×2` (`32×64`)
- **Tiered water fountain** (airport, street) — `2×3` (`64×96`)

### Doors, Windows, Stairs & Pillars
- **12-panel wooden door** (`1×2`, `32×64`) + **doorframe top** (`1×1`) + **short entrance step** (`1×1`)
- **Arched double wooden doors** (`2×2`, `64×64`): closed warm brown, closed dark wood, open dark wood (3 variants)
- **Glass sliding entrance doors** (airport, Perth, bus): `3×2` (`96×64`) + metal security shutter (`2×1`)
- **Wooden interior stairs** (hall, cellar): `2×2` (`64×64`)
- **Ornamental home windows**: 2×1 top half & 2×1 bottom sill (`64×32` each)
- **Stone exterior windows**: 2 variants (`1×1` each)
- **Tall classical pillars** (`1×3`, `32×96`): white stone (airport), dark grey stone (hall), dark wood (cellar)
- **Cellar floor drain** (`1×1`)

### Fences, Storefronts & Airplane Cabin
- **Plain wooden ranch fence** (farm, road, yard): horizontal & vertical posts/rails (7 tiles)
- **Ornamental street fences**: brown wooden railing (`3×1`) & wrought-iron fence (`3×1`)
- **Airport storefront glazing & dividers**:
  - 3×2 colorful glazed terminal shop windows (`96×64`)
  - 3×1 hedge-and-wood planter divider + post (`96×32`)
  - 2×1 glass pillar & display frame (`64×32`) + 1×1 vertical glass edge
- **Airplane cabin interior** (plane map — `7×2`, 10 tiles): fuselage wall + oval window, aisle divider, blue passenger seat, daylight sky + cloud, starry night sky

---

## 4. Furniture (`tiles_furniture.png`)

### Seating & Beds
- **Double beds** (`2×2` each): dark blue bed & light blue bed (2 variants)
- **Sofas**: cream 3-seat couch (`3×2`), tan leather 3-seat couch (`3×2`), rear-facing cream couch (`3×1`), small loveseat (`2×1`)
- **Long ottomans / benches**: yellow, red, teal (`2×1` each)
- **Airport waiting chairs** (`4×1`): blue front, blue back, orange front, orange back
- **Dining & office chairs**: 4 yellow/wood dining chairs (`1×1` each), 2 dark hall chairs (`1×1` each), 1 swivel office chair (`1×1`)
- **Bar stools**: yellow top (`1×1`), green top (`1×1`)

### Tables, Counters & Storage
- **Ornate dining table with tablecloth** (`3×4`, `96×128`)
- **Rough dark wood hall table** (`1×3`, `32×96`)
- **Card / coffee tables** (`3×2`, `96×64`) & **small end table** (`1×1`)
- **Office / shop desks** (`6×2` — 2 connected desks, `192×64`)
- **Kitchen countertop / island** (`3×2`, `96×64`) + **countertop sink** (`1×1`)
- **Vanity desk with lit mirror** (`2×2`, `64×64`)
- **Wooden dresser** (`2×2`, `64×64`)
- **Tall bookshelf** (`2×3`, `64×96`) & **wall kitchen cabinet** (`1×1`)
- **Wooden crates** (3 sizes: `1×1` each), **wooden barrel** (`1×2`), **treasure/storage chest** (`1×1`)
- **Farm water trough** (`2×1`)

### Appliances, Fireplaces, Lamps & Decor
- **Fridge** (`1×2`), **modern stove/oven** (`1×2`), **water cooler** (`1×2`)
- **Widescreen TVs**: large gaming TV (`3×2`) + living room TV (`3×2`)
- **Vending machines** (airport): `3×2` (`96×64`)
- **Fireplaces**: red brick fireplace (`3×3`, home) & dark wood/stone fireplace (`3×3`, hall)
- **Lamps & lighting**: floor lamp (`1×2`, cream shade), Victorian candelabra (`1×2`), teal floor lamp (`1×2`), outdoor streetlamps (`1×3` lit & unlit)
- **Grandfather clock** (`1×3`), **standing mirror** (`2×2`), **folding room divider screen** (`1×2`)
- **Potted plants & flower planter** (4 varieties, `1×2` each)
- **Trash bins** (3 styles, `1×1` each)
- **Fashion shop dress forms / mannequins** (airport — 5 tiles of `1×1`)

---

## 5. Props, Vehicles, Food, Traps & Signs (`tiles_props.png`)

### Vehicles (exterior maps)
- **City Bus** (bus terminal): `6×3` (`192×96`)
- **Cars** (`3×2`, `96×64` each): white car, blue car, red car

### Gameplay Pickups & Traps (used directly in minigames!)
- **McMartin Pizza** (`1×1`) — cutscene, highway & bush heal pickup
- **4 Pizza Ingredients** (`1×1` each): cheese wedge, bowl of pesto, basil herb sprig, secret ingredient bowl
- **2 Suitcases / Luggage** (`1×1` each): brown suitcase, blue suitcase (airport carousels, carts, lost luggage, highway fuel)
- **Floor Spike Traps** (`1×1` each): spikes retracted (holes), spikes extended (up)
- **Red Floor Button / Switch** (`1×1`) & **Warning Triangle Sign** (`1×1`)

### Signs & Street Fixtures
- **Airport signs**: `FLIGHTS PER 14:00` board (`2×1`), `PERTH WA` sign (`2×1`), `BUS` sign (`2×1`), `RENT CAR` sign (`2×1`)
- **Australian road signs** (`1×1` each): yellow kangaroo crossing sign, `100` speed limit sign
- **Cuenca street signs**: blue arrow signs (`2×1`), sign poles (2 tiles of `1×1`), orange traffic cone (`1×1`)
- **Shop awning** (striped red/cream — `4×1`), **airport queue stanchion & barrier** (`5×1`), **doormat** (`1×1`)

### Music Shop, Interior Clutter & Atmosphere
- **3 Electric/Acoustic Guitars** (`1×2` each: red, blue, brown) + **guitar amp** (`1×1`) + **radiator/vent** (`1×1`)
- **Food & Kitchen**: loaf of bread, plates (2), burger, steak/sandwich, coffee maker, cutting board/clutter (2) — all `1×1`
- **Electronics & Desk**: laptops (3 variants), game console/controllers, loose papers (2), red rotary phone — all `1×1`
- **Wall Decor**: gold curtains (`2×2`), blue curtains (`2×2`), 3 bedroom/den posters (`3×1`), 2 hall portraits (`1×1` each), still-life painting (`1×1`)
- **Lighting & Fire**: table lamp, wall sconce, cellar wall torch, fireplace flames, campfire — all `1×1`
- **Spooky & Farm Props**: corner cobweb (`1×1`), skeleton (`1×1`), hay bale (`2×3`), stacked lumber (`2×1` & `1×1`), fabric baskets (2 variants of `1×2`)

---

## 6. Non-Tile Sprites (Summary — for when you do characters/UI/FX next)
- **5 Main Characters** (`64×64` × 9 walk frames × 4 dirs): Dylan, Gianni, Mary, Missy, Frisket
- **5 NPCs** (`64×64` × 9 × 4): Guy, Guy 2, Girl, Granny, Attendant
- **5 Creatures** (2 walk frames each): Dog (`32×32`), Goat (`32×32`), Giant Goat (`64×64`), Kangaroo (`48×48`), Spider (`32×32`)
- **UI & HUD** (`ui_hud.png`): 9 panels, 5 bar fills, cursor, divider, 2 lane pips, 2 hearts, 2 stars, 5 pins, 2 arrows, 3 cursors/chevrons, 13 icons, 3 map dots, 2 gate rings
- **Minigame Objects & FX** (`objects_fx.png`): sawblades, garden pads, frost orb, laser emitter/beam, spiderwebs, gold key, torches, maze gate/wall/runners, pizza base, bush flags & rings, luggage cart, moving walkway, seated legs, gaming TV, bolts, slashes, shockwave, shield, telegraphs, sparks, particles, shadows
- **Highway** (`highway.png`): car (normal/brake), shadow, turbo flames, slipstream shield, slalom gate, pickup aura, reflector post, streetlight, outback rock, gum tree (day/dusk)
- **Title & Backdrops**: PARTY STREET logo, title terrace, Cuenca sunset, Airport terminal, Outback road, Ending skyline, Highway day/dusk skies
