# There is no tie goes to the runner (29.7 s, 1080x1920)
One slow grounder to the shortstop (`rt`, `tools/physics.py` `slow`); the batter-runner's arrival at first is set against the ball's arrival (`tArr = TA + d`: +0.05 s out by a hair in the hook, +0.10 s a clear out, -0.10 s a clear safe). New in `field.js`: the runner steps on the bag with the foot IK (`rn` spec `touch`, `short`), and the first base umpire's call (`s.ump`, `s.call = { kind: "out"|"safe", t0 }`, `callPose`). Throw timing in `tools/plan.json`.
| Time | Scene |
|---|---|
| 0.0 | Hook: an extremely close play, frozen and zoomed in; TIE GOES TO THE RUNNER? crossed out, NOT A RULE |
| 4.0 | 1. Who gets there first? out vs safe side by side, close-ups |
| 12.2 | 2. Umpires judge the timing: low first-base camera, slow motion, the call |
| 17.4 | 3. Close doesn't mean a tie: from the stands, two slow-motion angles |
| 24.0 | One more close play; OUT and SAFE side by side; THERE IS NO TIE GOES TO THE RUNNER. |
