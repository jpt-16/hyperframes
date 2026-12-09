# How a second baseman turns the double play (29.0 s, 1080x1920, 30 fps) - silent build

Voiceover not supplied: captions are timed to a natural read of the script and start at each section's window (2 / 8 / 16 / 24 s). Effects only (glove on the catch, tap on the throw, whooshes on cuts, impact on the end card, quiet crowd); no music.

| Time | Scene |
|---|---|
| 0-2 | Hook, FREEZE: shortstop just fielded it, 2B near the bag, runner sprinting from first |
| 2-8 | THE SETUP (blue pill), slow motion: grounder, runner breaking, 2B heading for the bag |
| 8-16 | Red "stand and wait" figure vs the real 2B whose feet keep moving; pill HE DOESN'T WAIT (orange) |
| 16-24 | THE TURN (green pill ONE MOTION): catch, foot on the bag, throw, runner slides; ball path ribbon short -> second -> first |
| 24-29 | SLOW MOTION replay, end card, BASEBALL DECODED |

Reused: field/players/stadium/fonts/sfx/`dpScene` double-play rig from `right-out`; overlay components, CSS, captions, pills, tags, end card from `catcher-dirt`.
New: `B2G` red ghost figure, `TR_DP` ribbons (`s.dpt`), `s.ghost`, and the second baseman keeps moving until just before the catch in a double play (`pl.dp` in `poseReceiver`).
Build: `python3 tools/physics.py; python3 build.py; node render_par.js . chunks 30 29 90 <port>`.
