# Party Street: The Video Game — task runner. `just` lists everything.
# The engine is a separate repo; these recipes use the party-street-attempt-3 worktree
# of it, so engine changes for this game stay off Hunny's main.

hunny := env("HUNNY_SRC", justfile_directory() / "../../Hunny/party-street-attempt-3")
game := justfile_directory() / "game"
container := if `command -v podman || true` != "" { "podman" } else { "docker" }

_default:
    @just --list

# Serve this game with the local engine checkout: editor at http://localhost:7781, MCP at /mcp
serve port="7781":
    just -f "{{hunny}}/justfile" serve "{{game}}" {{port}}

# Check the game for errors without starting the server
validate:
    cd "{{hunny}}" && nix develop --command cargo run -q --release -p hunny-server -- validate --project "{{game}}"

# Commit everything in game/ as a checkpoint and push it: just save "Add the bowling alley map"
save message:
    git add -A game
    git commit -m "{{message}}"
    git push

# Run the server in a container (home server). Needs a hunny image: see compose.yaml
up:
    {{container}} compose up -d

# Stop the container
down:
    {{container}} compose down

# Package the complete, private offline game (also validates & syncs assets/party-street/sheets/)
build:
    #!/usr/bin/env bash
    set -eu
    for lib in /nix/store/*zlib*/lib/libz.so.1 /nix/store/*gcc*/lib/libstdc++.so.6; do
        if [[ -f "$lib" ]]; then export LD_LIBRARY_PATH="$(dirname "$lib"):${LD_LIBRARY_PATH:-}"; fi
    done
    uv run build.py

# Validate replacement sprite sheets in assets/party-street/sheets/, sync to game/images/, and rebuild
import-art: build
    @echo "Art pack validated, synced to game/images/, and built into dist/Party Street.html"

# Play on localhost without exposing the editor or the original script
play port="7782": build
    @echo "http://127.0.0.1:{{port}}/Party%20Street.html"
    python3 -m http.server {{port}} --bind 127.0.0.1 --directory dist

# Assemble the website in public/: the promo page from site/ with the browser build at /play/
site: build
    rm -rf public
    cp -r site public
    mkdir -p public/play
    cp "dist/Party Street.html" public/play/index.html
    cp -r dist/music public/play/music
    cd dist && python3 -c 'import zipfile; zipfile.ZipFile("Party Street.zip").extract("LPC credits.txt", "../public/play")'
    python3 tools/build_credits_page.py "public/play/LPC credits.txt" public/credits/index.html
    rm public/credits.template.html

# Preview the website at http://127.0.0.1:7783
site-preview port="7783": site
    python3 -m http.server {{port}} --bind 127.0.0.1 --directory public

# Run the complete browser route, saves, pause and film playback
test: build
    ./test-browser

# Package the private offline build for Linux, Windows and macOS
desktop: build
    cd desktop && npm ci --ignore-scripts && npm run build
