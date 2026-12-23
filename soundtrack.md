# Party Street soundtrack slots

Put a song in `game/audio/` named `<slot> - <Scene> - <Song>.mp3` and run
`just build`. The slot number decides where it plays (`player/audio.js`).
A slot with no file keeps the song from the scene before it.

| Slot | Where it plays | Cues | Song |
| --- | --- | --- | --- |
| 1 | Title and menus | title | Don't Look Back in Anger |
| 2 | Challenge cleared (one-shot jingle) | | *empty* |
| 3 | Game over / time up (one-shot jingle) | | *empty* |
| 4 | Mary's house and the Frisket reveal | 77–125 | Counting Stars |
| 5 | Challenge 1: McMartin pizza | 24 | *empty* |
| 6 | Pizza and Mary's call (silent) | 27–62 | *empty* |
| 7 | Cuenca streets, knocking at Missy's | 129–178 | *empty*: Counting Stars plays on, then Dashboard after challenge 2 |
| 8 | Challenge 2: Rush hour | 146 | Dashboard |
| 9 | Arrival at Missy’s | 182–185 | *empty* |
| 10 | The back way | 186 | Loser |
| 11 | Airport after the search | 293–314 | Sleepyhead |
| 12 | Challenge 4: Final call | 290 | Lonely Boy |
| 13 | Retired | — | *empty* |
| 14 | Plane | 320–325 | *empty*: Sleepyhead plays on |
| 15 | Challenge 5: Out of Perth | 349 | Mr. Brightside |
| 16 | The bush and the farm | 353–373 | Left Hand Free |
| 17 | Challenges 6–7: Into the bush, Mind the goats | 366, 375 | Float On |
| 18 | Frisket's dark house | 379–454 | Clint Eastwood |
| 19 | Challenges 8–10: Lights out, Missing Missy, In the dark | 385, 420, 458 | Seven Nation Army |
| 20 | The den: confrontation, twist, "brawl me" | 463–548 | The System Only Dreams in Total Darkness |
| 21 | Boss: Missy | 522 | Lazaretto |
| 21-2 | Boss: the Fab Duo | 552 | Little Dark Age |
| 22 | The End card | 596 | *empty* |
| 23 | Stinger: dun dun DUUUN (one-shot) | 102, 237, 252 | *empty* |

Dialogue after the back way (189–270), before the airport search, after landing in Perth and after the duo fight has no music. Other dialogue uses 72% of the normal music volume.

`just build` trims silence from the start of each song so it begins with its scene.

The intro movie (cue 64) keeps its own audio.
