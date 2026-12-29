# Collision and related animation clocks

The 22 archived replays contain 21 runs (749 POST samples) for these
14 fighter/motion pairs. Every run starts at raw zero. The expected public
counter is `int(raw) + 1` throughout each run. None of these pairs has
`framedata.csv` rows or `hitbox_catalog.json` poses.

| Internal fighter | Transition | Runs | Raw counters |
| --- | --- | ---: | --- |
| Falcon (2) | 88→6→7 | 2 | 6 wraps 28→0 over 51 samples; 7 restarts and holds at 50 over 78 samples |
| Mewtwo (16) | 88→6→7 | 2 | 6 wraps 29→0 over 51 samples; 7 restarts and holds at 31 over 78 samples |
| Falcon (2), Young Link (20) | 28→203, 26→203 respectively | 4 | Six zeros then 1–39, twice per fighter |
| DK (3) | 237→238 | 2 | 14 samples at about 2.23611 per tick; 10 at about 3.15686 |
| Young Link (20) | 88→247 | 2 | 0–7 and 0–19 |
| DK (3), Young Link (20) | 20→249 | 2 | 0–16 and 0–19 respectively |
| Samus (13) | 14→264 | 1 | 0–69 |
| Jigglypuff (15) | 325→326 | 4 | 16 zeros each |
| Jigglypuff (15) | 344→345 | 1 | 0–44 |
| Nana (11), follower | 361→365 | 1 | 0–42 |

## Native paths

References use doldecomp `d15c9cf` under `src/melee/ft/`. Common `ftCo_`
files below are in `chara/ftCommon/`.

- `ft_0D31.c:703–729,751–756,768–779,834–854`: DeadUpFall (6) starts
  at zero using DamageFall animation (`ftmotionstates.c:204–216`).
  The timed camera impact (7) restarts at zero. A wrap within 6 is
  still the same run. Flat and ice variants follow separate paths.
- `ftwalljump.c:112–114` and `ftCo_PassiveWall.c:68–96,123–127`:
  wall jump (203) starts at zero with rate zero while the timer runs.
  A wall-tech continuation can carry current time; these runs came from jumps.
- `ftCo_Rebound.c:20–42`: Rebound (238) starts at zero with speed
  derived from clank length and damage state. Keep each fractional POST
  until Console truncates it. ReboundStop (237) and DamageIce (325)
  have no animation (`ftmotionstates.c`, `ftCo_SM_None`).
- `ftCo_FlyReflect.c:41–55,197–205` and `ftCo_StopWall.c:51–52`:
  wall reflection (247) and wall stop (249) each request zero at rate one.
- `ftCo_AppealS.c:53–104`: Samus takes the common AppealSR (264)
  path at zero. Facing and animation availability affect selection.
  Young Link and Dr. Mario have separate dispatches.
- `ftCo_DamageIce.c:480–508`: DamageIceJump (326) uses zero time and
  zero rate. A separate escape timer advances.
- `chara/ftPurin/ftPr_Init.c:81–89`, `ftCo_JumpAerialF1.c:85–110`
  and `ftCo_JumpAerial.c:145–159`: jump count selects the fifth aerial
  jump (345); the jump helper requests zero at rate one.
- `chara/ftNana/ftNn_SpecialHi.c:115–120,251–283`: Belay startup
  expiry launches Nana into 365 at zero. Transfers between 362 and 365
  carry animation time. Those transfers were absent here.

The evidence covers only the listed pairs and transitions. Run lengths
describe observations. They establish neither action limits nor elapsed
time from a repeated counter.

## Reproduction

```sh
python scripts/reduce_collision_clocks.py "$ARCHIVE" | cmp - test_artifacts/collision_clocks.jsonl
python -m unittest test_collision_clocks
```

The reducer checks the corpus digest shared with `reduce_capture_clocks.py`
and each replay SHA-256. Each line contains the zero-based digest-sort
ordinal, first game frame, one-based port, fighter, preceding motion,
motion and every raw counter in order. Runs require consecutive POSTs
on the same port and follower channel. `CounterStream` feeds the stored
values through offline Console on a synthetic port, nesting Nana under Popo.
