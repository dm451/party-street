# /// script
# dependencies = ["playwright"]
# ///
"""Capture fresh, up-to-date screenshots of every major Party Street scene, UI
state, and minigame from dist/Party Street.html into assets/party-street/screenshots/.
"""

import glob
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "party-street" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
URL = (ROOT / "dist" / "Party Street.html").resolve().as_uri() + "#test"

SHOTS = [
    ("01_title_cuenca.png", "title(); titleStart = now; draw();"),
    ("02_title_airport.png", "title(); titleStart = now - 500; draw();"),
    ("03_title_outback.png", "title(); titleStart = now - 1000; draw();"),
    ("04_home_kitchen_talk.png", "enter(16); shown = 999; fade = 0; draw();"),
    ("05_home_pizza_toss.png", "enter(24); mode = 'game'; fade = 0; state.bag = [T.cheese, T.pesto, T.basil, T.secret_ingredient]; state.phase = 3; state.perfect = 2; state.cursor = 0.72; draw();"),
    ("06_mary_house_talk.png", "enter(83); shown = 999; fade = 0; draw();"),
    ("07_party_street_talk.png", "enter(140); shown = 999; fade = 0; draw();"),
    ("08_bus_queue_combat.png", "enter(146); mode = 'game'; fade = 0; for (let i=0; i<35; i++) update(); state.swing = 8; draw();"),
    ("09_trap_garden.png", "enter(186, {stage: 3}); mode = 'game'; fade = 0; state.phase = 1; state.hazardTime = 165; for (let i=0; i<5; i++) update(); draw();"),
    ("10_airport_terminal.png", "enter(290, {first: 0}); mode = 'game'; fade = 0; for (let i=0; i<20; i++) update(); draw();"),
    ("11_airport_map_overlay.png", "enter(290, {first: 0}); mode = 'game'; fade = 0; state.showMap = true; draw();"),
    ("12_plane_exterior.png", "enter(320); time = 68; shown = 999; fade = 0; draw();"),
    ("12_plane_flight.png", "enter(323); time = 60; shown = 999; fade = 0; draw();"),
    ("12_perth_arrival.png", "enter(330); time = 100; shown = 999; fade = 0; draw();"),
    ("13_highway_out_of_perth.png", "enter(349); mode = 'game'; fade = 0; state.distance = 2500; state.speed = 1.65; state.rings = 2; state.slipstream = 120; draw();"),
    ("14_australian_bush.png", "enter(366, {stage: 1}); mode = 'game'; fade = 0; state.flags[0].charge = 35; state.flags[1].charge = 50; state.hazardTime = 115; draw();"),
    ("15_farm_herd.png", "enter(375); mode = 'game'; fade = 0; for(let i=0;i<42;i++) update(); draw();"),
    ("15_farm_shockwave.png", "enter(375); mode = 'game'; fade = 0; state.foes = []; const boss = spawn(state, 'giant_goat', 16, 15, 114); boss.move = 'wave'; boss.tell = 1; for(let i=0;i<45;i++) update(); draw();"),
    ("15_farm_giant_goat.png", "enter(375); mode = 'game'; fade = 0; state.foes = []; spawn(state, 'giant_goat', 16, 13, 114); state.foes[0].tell = 20; state.foes[0].move = 'dash'; state.foes[0].angle = 1.4; draw();"),
    ("16_hall_keys_webs_spiders.png", "enter(420); mode = 'game'; fade = 0; state.hero.x = state.webs[0].x - 24; state.hero.y = state.webs[0].y; state.foes[0].x = state.hero.x + 76; state.foes[0].y = state.hero.y + 8; state.items[0].x = state.hero.x - 56; state.items[0].y = state.hero.y + 22; explore(state); draw();"),
    ("17_den_boss_fab_duo.png", "enter(552); mode = 'game'; fade = 0; state.phase = 1; state.volley = 35; finale(state); draw();"),
    ("18_briefing_screen.png", "enter(186); fade = 0; state.ready = 18; draw();"),
    ("19_ending_screen.png", "enter(596); fade = 0; draw();"),
]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM")
            or next(iter(glob.glob("/nix/store/*/bin/chromium")), None)
        )
        page = browser.new_page(viewport={"width": 800, "height": 480})
        page.goto(URL)
        page.wait_for_function("!!window.test")
        page.evaluate("Math.random = rng(42);")

        for fname, js in SHOTS:
            page.evaluate(f"() => {{ {js} }}")
            page.locator("canvas").screenshot(path=str(OUT / fname))
            print(f"  captured {fname}")
        browser.close()
    print(f"Saved {len(SHOTS)} screenshots to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
