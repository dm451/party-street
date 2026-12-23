# Party Street: The Video Game

A top-down RPG built on the Hunny engine. This repo holds the game only:
`game/` is JSON and PNG files. The engine is a separate repo
(`../../Hunny/party-street-attempt-3`, github.com/dm451/hunny).

## How to work on the game

- Build the game through the `hunny` MCP server (`.mcp.json`, port 7779), not
  by editing files in `game/` by hand. The server holds the project in memory
  and writes the files; hand edits are invisible to it until `project_reload`.
  If the server is not running, start it with `just serve`.
- Call the `guide` tool first: it is the engine manual (data model, script
  commands, how to playtest).
- Playtest what you build with `play_start` / `play_input`, and finish with
  `project_validate` reporting no errors.
- Save progress with `just save "<what changed>"` once a piece of work
  validates and plays correctly. One checkpoint per finished piece, not per edit.
- Several agents share one live server and one `game/` folder. Stay inside the
  area you were given (a map, a questline) and do not rewrite what another
  agent is working on. There are no worktrees for game content.

## Repos and publishing

- `origin` (`dm451/party-street`) is **public** and holds only the clean
  history that starts at v1.0.0. Local `attempt-3` pushes to its `main`.
- `archive` (`dm451/party-street-archive`) is private and holds everything
  before that, including RPG Maker's commercial art. Never push `main`,
  `attempt-1`, `fable` or `attempt-3-archive` to `origin`, and never merge
  them into `attempt-3`.
- Each push to `main` deploys https://partystreetgame.party. To update the
  desktop downloads as well, push a version tag:
  `git tag v1.1.0 && git push origin v1.1.0`.

## The engine variant

This game builds against the `party-street-attempt-3` branch of Hunny, not `main`. If the
game needs an engine change, make it in that worktree and keep it on that
branch; the intent is that it can be rebased onto or merged back into Hunny
`main`, or become a fork, once it settles. Do not edit the engine from this
repo.

If a change is general rather than Party Street specific, open an issue on the
engine repo instead and carry on:

    gh issue create --repo dm451/hunny --title "..." --body "..."

## Source material

`../archive-2015/Party Street Resources/` holds 2015-16 character and face art
(dylan, gianni, mary, phone, icon), sprite reference sheets added in 2026, and
`scriptEDIT2-2.rtf`, Missy's script with her edit marks (blue = changed,
yellow = change requested).

The game's dialogue was extracted from that script into `story/script.json`,
with Missy's blessing to use and publish it in the game and on its site. That
file is now the source of truth: edit dialogue there, not in the RTF. Each
line's `cue` is its line number in the original RTF and is a stable ID the
player code refers to, so never renumber cues. Leave the RTF itself out of the
repo. Art may be adapted into `game/images/` as the game needs it.
