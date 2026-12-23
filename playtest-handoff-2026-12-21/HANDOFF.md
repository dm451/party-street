# Party Street Playtest Handoff (2026-12-21)

Everything from the previous chat is collected here so you can pick up cleanly in a new session.

## Rules / Preferences from Dylan
- **Pixel art rule:** For ALL new pixel art and refinements, consult **PixelLab only** (`pixellab` MCP).
- **Git rule:** Commit all progress first before changing; **do not delete the old airport map or events** (experiment with a new map alongside it).
- **Live Tailscale server already running:** `http://localhost:7782/Party%20Street.html` (PID `2142090`, serving `dist/`).

## Screenshots (`screenshots/`)
| File | Note |
| --- | --- |
| `01_mcmartin_favicon.png` | New pixel-art rendition of McMartin sandwich icon (**done** — saved to `assets/party-street/sheets/icon.png`). |
| `02_walk_animation_mary_mouth_arms.png` | Mary's mouth opens on a single frame (`char_mary.png` row 0, col 8); other chars swing both arms forward/back together instead of alternating. |
| `03_curtain_outline.png` | Curtain textures have inconsistent outline (yellow curtains are `tiles_props.png` cols 0–1, rows 9–10, tile IDs `1801, 1802, 1821, 1822`; blue pair is cols 3–4, rows 9–10). |
| `04_yellow_carpet_spark_contrast.png` | Search spark icon in first minigame (`cue === 24`) is hard to see over yellow carpet at Dylan's house. |
| `05_pizza_dialogue_phone_icon.png` | Phone icon/Mary call badge during pizza dialogue (`s === 16`, `cue >= 39`) is floating far right (`x=316` / `x=294`) instead of above Dylan's head (`x≈144`). |
| `06_mary_house_lineup.png` | Outside Mary's house (`s === 77`), characters are lined up awkwardly / Dylan facing up. |
| `07_cuenca_money_box.png` | Sidewalk money in Cuenca cutscene (`s === 129`, `cue >= 140`) renders inside a mint-bordered UI box (`box(742, 401, ...)`). |
| `08_ticket_bus_minigame.png` | Ticket/bus minigame (`cue === 146`) feels illogical; needs diverse Latin/Cuenca NPCs; brainstorm a long side-scrolling Cuenca beat-'em-up to the bus stop. |
| `09_yard_minigame_overview.jpg` | Yard gravel ground (`tiles_terrain.png` IDs `231–233, 251–253`) looks high-density noisy vs clean pixel art; also prefers one huge continuous yard instead of 5 restarts. |
| `10_yard_minigame_closeup.png` | Close-up of the inconsistent yard gravel density next to clean props/traps. |
| `11_missy_yard_mary_facing_away.png` | In Missy's yard dialogue (`s === 182`, `cue < 202`), Mary faces right (`d=2`) away from Dylan & Gianni instead of facing them until Missy comes out. |
| `12_final_fight_mary_facing_away.png` | Final fight (`cue === 552`): `actor("mary", 432, 200, 3)` faces UP away from the fight. Change to `0`. |
| `13_fab_duo_volley_blinking.png` | During Missy / Fab Duo volley (`finale(q)` in `player/games.js`), bosses blink at `0.48` alpha because `battle(q)` returns early before decrementing `e.flash`! |
| `14_post_fab_duo_facing.png` | Cutscene after Fab Duo (`s === 463`, `cue >= 554`): character facing directions look random (Dylan faces down, Mary faces up at wall, etc.). |
| `15_ending_screen.jpg` | Add a text message before THE END rolls: `"Thanks for playing Party Street!"` then `"Merry Christmas, Gianni."` |

## Additional Notes (no screenshot)
- **Auto-start music:** Attempt playback immediately on launch + global gesture unlock (done in `player/audio.js` — note browsers still block unmuted autoplay without interaction).
- **UI Palette:** Brainstorm alternatives to dark purple `#17142e` — see `palette_options.png` (A: Cuenca Terracotta & Espresso, B: Party Street Sign Forest & Brass, C: Sunlit Parchment, D: Midnight Navy & Teal).
- **Auto-scrolling text bug:** `ShiftLeft`, `ShiftRight`, and `KeyX` all share boolean `keys.b` in `player/main.js`, and holding `k.b` zips text at 4x + auto-advances every 0.6s. Track `e.code`s in a `Set`, clear on `blur`/`visibilitychange`, and prevent `b` from auto-advancing across subsequent lines.
- **Broken cinematic zooms:** `drawTalk` (`player/scenes.js`) snaps `tZoom()` instantaneously from `0.1` to `0.55` around `(400, 184)` instead of smoothly zooming onto Dylan's face for `cue 101–102` ("inkling of mistrust") and `cue 268` ("TO AUSTRALIA", plus `252`).
- **Mary hug animation (`s === 182`, cues `202–208`):** Speed up sprint, tighten hug glomp animation, pause music during `200–221` (already added to `player/audio.js`), then move Mary down-right and turn her to face everyone naturally.
- **Airport v2 map experiment (keep old `airport.json`!):** Branching hallway mall, talk to shopkeepers asking for Gianni/Mary with comedic rejections, moving walkways push backward on outbound search and help sprint back to gate after finding both.
- **Last airport dialogue music (`cue 294–319`):** Silence it; start slot 11 (`Sleepyhead`) only on the plane (`cue >= 320`) (already updated in `player/audio.js`).
- **"These tickets are return?" (`cue 333`):** Australian/British English for **round-trip** — after groaning about the brutal 15-hour flight ("I never want to do that again"), Missy casually reveals they have to fly back too.
- **SFX polish:** Louder text streaming blip, punchier Frisket dungeon door knock (already rewritten in `player/audio.js`), plus dog bark, footsteps, hug, goat battle SFX, Missy/Fab Duo boss SFX (synthesized helpers already added in `player/audio.js`, still need wiring in `main.js`, `scenes.js`, `games.js`).
- **Jukebox / Soundtrack menu:** Unlock `"Soundtrack"` on main menu when `save.done` is true (helpers `soundtrackList()`, `jukeboxToggle()`, `jukeboxStop()` already added in `player/audio.js`; UI wiring in `player/main.js` still pending).

## Uncommitted Changes Already in Workspace
- `assets/party-street/sheets/icon.png` — replaced with PixelLab 64x64 pixel-art McMartin sandwich icon.
- `assets/party-street/manifest.json` — updated `icon.png` dimensions to `64x64`.
- `player/audio.js` — autoplay unlock listener, louder master gain (`0.85`), punchier wooden `knock`, new SFX (`step`, `bark`, `hug`, `goat_*`, `missy_warn`, `volley_*`, `reflect`, `combo`, `phase`, `highfive`, `zoom`), silenced cues `200–221` and `294–319`, added jukebox helpers. (Not yet built into `dist/`.)

## PixelLab Drafts & In-Progress Job IDs (`pixellab-drafts/`)
Don't re-spend generations! Check these existing jobs first:
- **Completed & saved:** `icon_mcmartin_64x64.png` (job `2daec8b7-421c-45b0-8ce4-61789328db47`)
- **Completed (not yet applied):** `spark_search_32x32.png` (job `3b92eb5a-b952-4289-8fd7-78e6e05a46ca`) — vivid cyan-white sparkle with dark outline for yellow carpet.
- **Completed (needs head-only composite!):** `mary_f8_closed_mouth_44x44.png` (job `71e1d973-afca-44dc-bc69-35acfb71d9a4`) — mouth is fixed cleanly, but PixelLab crossed her legs; composite ONLY the mouth/chin region onto `char_mary.png` row 0, col 8.
- **In progress (poll via PixelLab MCP):**
  - Yellow curtain outline edit: `edit_image_pixen` job `e23ee537-f60d-44da-8671-2b6a66053730`
  - Blue curtain outline edit: `edit_image_pixen` job `11bf6d95-a58e-489c-a135-45d197ed84d9`
  - Yard gravel seamless 32x32 tiles: `create_tiles_pro` tile_id `a14b8f1a-e5c8-4e93-928c-158571861ef0`
- **Also noticed while inspecting sheets:** `npc_granny.png` row 3, frame 7 (walking up/away) randomly shows her face on the back of her head.
