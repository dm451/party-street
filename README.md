# Party Street

On macOS, Windows or Linux, extract **[Party Street.zip](dist/Party%20Street.zip)** and open **[Party Street.html](dist/Party%20Street.html)** in a current desktop browser. For browser hosting, serve the extracted folder over HTTPS or localhost. The offline HTML contains the game, dialogue, LPC credits and original intro movie. The soundtrack plays from the `music/` folder beside it, so keep the two together. The ZIP contains the same build, the music folder and a separate credits file. The soundtrack is covers of other artists' songs.

## Desktop packages

Extract the archive for your computer and keep its files together. The apps are not signed with a paid developer certificate, so Windows and macOS warn on first launch. The macOS apps have not been notarized. If your operating system blocks an app, the browser ZIP runs the same campaign.

| Platform | Archive in `releases/` | Launch |
| --- | --- | --- |
| Windows x64 | `Party Street-win32-x64.zip` | `Party Street.exe` |
| Apple Silicon Mac | `Party Street-darwin-arm64.zip` | `Party Street.app` |
| Intel Mac | `Party Street-darwin-x64.zip` | `Party Street.app` |
| Linux x64 | `Party Street-linux-x64.zip` | `Party Street` |

Each desktop app stores progress in its own local profile. Browser saves remain in the browser.

## Controls

| Action | Keyboard | Standard gamepad |
| --- | --- | --- |
| Move or steer | Arrows or WASD | D-pad or left stick |
| Confirm, interact, attack, turbo | Z, Space or Enter | A |
| Run, dash, fast-forward dialogue, brake | X or Shift | B |
| Terminal or explored maze map | Hold C | Hold X |
| Skip movie | Hold Z | Hold A |
| Pause | Escape | Menu / Start |
| Audio or fullscreen | M or F | Settings menu |

Connect an Xbox controller and press a button to switch prompts. If the browser blocks sound, click once or press a key. Unplugging the active controller pauses gameplay.

Use left and right to choose a leader on the preview screen. Release confirm, then hold it to start. A tap finishes a line before advancing it. Pause to retry a challenge, change settings or return to the title. Assist adds health and longer protection. Finishing the story unlocks a **Skip sections** setting, off by default, which adds Skip section to the pause and retry menus. Finishing the story also unlocks Arcade, which replays any challenge without moving the story checkpoint. Normal runs can earn stars for finishing, matching the par time and taking two hits or fewer.

Progress lives in browser storage. Continue resumes dialogue or restarts the current challenge, garden or bush section. The airport also checkpoints the search, including companions, clues and remaining time. You have eight minutes to search. After the reunion you have one minute to return to Gate 04, including on retry. The clock stops during pause, map viewing and shop dialogue. A different browser, device, file path or URL may have a separate save.

## Challenge tips

- In the garden, collect snowflakes to stop the traps and blades. The blue timer shows how long you have left. Stand on a lit pad to wait safely for a gap.
- In the airport, clear both waves and speak to the clerk at each stop. Ride the westbound belts back and dodge approaching carts.
- On the four highway legs, watch the three lane indicators for hazards and brake for tight gaps. Drive through three green gates to earn a boost. On the bush trails, stand inside each flag circle until it turns green. Dash across the red warning strip.
- In the house and cellar, hold C to check explored paths. Find every item to open the gate.
- On the highway, drive through three green gates to earn three seconds of turbo and protection. Near misses refill turbo.
- Bait a charging goat into a fence, then strike while it’s dazed. Slash through webs or dash past them. In the cellar, collecting a torch briefly stuns nearby spiders.

## Build and test

From this checkout, with uv and just installed, use the following commands.

- `just desktop` builds the game and packages the four Electron apps. It needs Node.js 22.12 or newer, npm, Python 3 and network access for dependencies. To package just one target after building, run `cd desktop && npm ci --ignore-scripts && npm run build -- linux-x64`, substituting the target from the table. Mac apps packaged on Linux or Windows will not open, because only a Mac can sign them; use the ones from a GitHub release.
- `just build` packages the HTML and ZIP under `dist/`.
- `just play` rebuilds and serves the game at [localhost](http://127.0.0.1:7782/Party%20Street.html) on the local machine.
- `just test` builds and runs a Playwright route on normal difficulty, from the main menu to the ending. Set CHROMIUM to the browser executable if needed.
- `just serve` starts the Hunny map editor and MCP on port 7781. The editor's stock play button previews the base maps. Use the offline HTML or `just play` for the full campaign.
- `just validate` runs Hunny validation against the map project.

The Hunny worktree is `../../Hunny/party-street-attempt-3` by default. The browser player in `player/` reads the project's actual map layers, tile IDs, collision flags and LPC sheets through `build.py`. It handles continuous movement, camera staging, cues, combat, driving, sound and saves independently of the editor. Rebuild after changing map data or player code.

## Publishing

`.github/workflows/publish.yml` does this on GitHub:

- Each push to `main` builds the game, runs the playtest and deploys the website to Cloudflare Pages.
- Each version tag also packages the four desktop apps and attaches them to a GitHub release. The website links to the latest release. To publish one, run `git tag v1.1 && git push origin v1.1`.

Deploying needs two repository secrets, `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. Without the token, the workflow skips the deploy with a warning.

## Soundtrack

The music lives in `game/audio/`. You can browse and preview it on the editor's Assets page. Name each file `<slot> - <Scene> - <Song>.mp3`, for example `22 - Ending - Song.mp3`. The slot number decides where the song plays (see `soundtrack.md`). A slot with no file keeps the song from the scene before it. `just build` normalizes the tracks to a target of −16 LUFS and re-encodes them to 128 kbps in `dist/music/`. This needs `ffmpeg`, or `nix` to fetch it. The songs are committed in `game/audio/`, so a fresh clone builds the full soundtrack.

The dialogue lives in `story/script.json`, one line per entry with its cue, speaker, mood and text. Edit it there and rebuild. Cue numbers are stable IDs taken from the line numbers of Missy's original 2015 script, so they skip around; never renumber them. The mood is kept for later portrait work. The intro movie is `assets/film/suit walk.webm`. Keep the 2015 archive and generated files out of version control. The LPC credits screen includes `art/CREDITS-lpc.md` and the LPC Revised credits in `art/lpc-revised-credits/`, copied from the sibling `../asset-library/lpc-revised/`. Copy them again if that library gains new sheets.
