# take: why MLB hitters take pitches right down the middle (48.6 s, 1080x1920)

Scenes: hook (ball's-eye, hitter's eyes, strike) / a mistake or a decision / the plan (nine-cell zone) / recognition (type, location, movement; two pitches, one release) /
the count (two panes, same pitch: ahead vs two strikes, with zone insets) / sequencing / strike vs. good pitch to hit / not every take is a plan / choose the pitch.

New rig bits in `assets/field.js`: `s.grid` + `s.cells` (nine-cell zone, lit cells), zone/chase/cells in the hitter scene.
Zone cells and insets are illustrations, not measured data.

Build: `python3 tools/physics.py; $HYPERFRAMES_PYTHON tools/vo.py && python3 tools/assemble.py; python3 build.py; node render_par.js ...`
Artifact: https://claude.ai/artifact/5GvzmC4bvmxzjyiyJyqq7L
