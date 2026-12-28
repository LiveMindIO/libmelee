# Sleep and grounded Bind clocks

Use raw POST_FRAME counter + 1 for common motions 297–300. All 40
recorded entries start at raw 0. The counter measures animation time;
it cannot tell a bot when the victim will escape.

## Native paths

At [doldecomp d15c9cf][ft], `ftmotionstates.c` assigns 297–299 to
DamageSong, DamageSongWait and DamageSongRv (FuraSleepStart, Loop and
End), and 300 to DamageBind (FuraFura). Sleep here refers to the victim
reaction, distinct from common motion 11.

- [DamageSong][song] enters each motion at frame 0, rate 1. Startup
  initializes `grab_timer`. `inlineB0` decrements it and checks mash
  before testing startup animation completion. Expiry goes directly to
  299. Otherwise startup completion enters 298, retaining the timer.
  Wait checks that timer each tick. Recovery ends on animation completion.
- [DamageBind][bind] selects 300 only on the ground, at frame 0, rate 1.
  Its separate timer and mash parameters govern release. The [air path][air]
  selects DamageFall or the parasol path.

## Archived POST_FRAME runs

| Motion | Runs | Samples | Observation |
| --- | ---: | ---: | --- |
| 297 | 13 | 384 | Twelve 30-packet starts enter 298. Game 10, fighter 18 goes from raw 23 to 299 raw 0 at frame 6423. |
| 298 | 12 | 1,144 | Fighters 10, 2 and 20 each wrap 109→0 once. Fighter 16 reaches 136 without wrapping. Game 5 exits to 87 at frame 3526; the other eleven waits enter 299. |
| 299 | 12 | 553 | All restart at zero, including the skipped wait. Three exit to 226. |
| 300 | 3 | 196 | Fighters 25 and 15 show raw 0,0,0,1 with hitlag 3,2,1,0. All three exit to 87 or 89. |

The three wraps map to public 110→1 within a continuous wait. The Bind
freeze maps to 1,1,1,2. No within-run forward skips occurred. These
observations establish neither a universal loop length nor a fixed duration.
The roster check uses synthetic packets for all 27 fighter IDs.

## Reproduce

From the library root, with the local 22-replay archive:

```sh
python scripts/reduce_sleep_clocks.py "$ARCHIVE/public-matches" | cmp - test_artifacts/sleep_clocks.jsonl
python -m unittest test_sleep_clocks
```

The reducer checks the same sorted sidecar digest as `reduce_capture_clocks.py`
and verifies every replay against its SHA-256. Each numeric row stores
zero-based digest ordinal, first game frame, one-based port, fighter,
previous motion, motion, next motion, initial hitlag, then every raw
counter. Nana uses her own follower stream. The reducer checks contiguous
boundaries, grounded samples and the complete hitlag countdown before
retaining only its initial value. The test replays these counters through
synthetic Console packets. It does not infer the player's mash inputs.

[ft]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[song]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_DamageSong.c#L37-L115
[bind]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_DamageBind.c#L51-L75
[air]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_DamageFall.c#L98-L112
