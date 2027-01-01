# Jigglypuff (15): Pound, right-facing Sing and Rest, Rollout

**Four of seven** motions support a phase-selected next-key prediction from
a positive counter on the reviewed path. [The test][test] checks 617 CSV
rows, 17 phases and 379 poses. Only `PuffClockTests.test_selected_next_keys`
belongs in the [positive recount][count]: 366 rows, 14 phases, 260 poses,
**232** successful lookups across 200 distinct motion/frame pairs.

| Motion | DAT | Fresh raw → candidate public | CSV keys (active) | Catalog active | Positive probes |
| --- | --- | --- | --- | --- | ---: |
| 363 / 364 Pound | 317 / 318 | 1 → 1 | 1–45 (12–27) | 12–27, two IDs | 32 / 32 |
| 367 Sing | 321 | 1 → 1 | 1–179 (28–125) | 28–125 | 98 |
| 368 air Sing | 322 | 1 → 1 | 1–97 (28–97) | 28–125 | 70 |
| 371 Rest | 325 | 1 → 1 | 1–249 (1) | 1 | 0 |
| 350 Rollout release | 304 | 0 → 1, frozen | 1 only (1) | 1–59 static | 0 |
| 358 air release | 312 | 0 → 1, frozen | 2 only (2), parsed 1 | 1–59 static | 0 |

Read `contexts["15:<motion>"]` in the [paired report](public-frame-verification.md#reproduce).
All seven `actiondata.csv` flags are `False`. Only 350/358 need Console
supplements. Only 358 shifts a CSV key. Keep every pose. Neither bundled
replay supplies these transitions.

## Advancing clocks

The [motion table][init] identifies the callbacks. These five motions
[start at 0, rate 1][clock]. The [first evaluation][aobj] samples 0; `ftAnim_8006EBA4` reaches
1 before entry returns. Ground/air switches carry `cur_anim_frame` at rate
1 with `SkipHit | UpdateCmd`: retain slots and skip already-due fighter
commands during the seek. The tests feed those counters through synthetic
Console packets, including repeats. Predictions use uninterrupted motions.

- **[Pound][pound]** (38–55, 131–158): `0x16B/0x16C`, common [switches][switch].
  Absolute 12 creates IDs 0 and 1 at `0x3d90/0x3da4` (bones 0/30, damage 13).
  Absolute 28 clears both at `0x3dc0`. Air stick angle changes velocity
  (80–129); the package check uses a stationary initial state.
- **[Sing][sing]** (42–69, 115–165): facing +1 selects 367/368. As in
  [365/366][left], absolute 18 then 28 creates ID 0 at `0x3df4`. Relative
  +8, absolute 69, +8, absolute 113 resize it; +5 and +8 clear at 126.
  Ground-only even at size 200. Air motion 368 runs out of movement rows
  during phase four. All 28 selected probes for 98–125 miss without
  inserting rows. There is no recorded air clear.
- **[Rest][rest]** (22–54, 84–122): absolute 1 creates ID 0 at `0x3e60`
  (bone 5, damage 28); +1 clears at 2. [Prediction][lookup] starts strictly
  after the parsed counter. At 1 the only active key is already current.
  Starting at 0 would fabricate a predecessor. The 372 switch checks parser
  continuity only; no 372 recording or pose was substituted.

## Rollout: frozen release

[Native code][roll] sets loop time and rate to 0 (368–405, 515–551).
Full charge retains both. Releasing B from either loop or full charge
(703–743, 778–818) carries 0 at speed 0. The extra animation evaluation
adds zero. Ground loss and qualifying landings preserve time and slots
(1152–1200, 1312–1375). Reversal clears before 351 and can re-enter 350
at speed 0 (745–770, 909–961).

At script time **0**, ground creates IDs 0–2 (`0x3c30`–`0x3c58`) then
writes interaction value 0 for 1/2; air creates ID 0 (`0x3d1c`). The
[filtered catalog][filter] keeps only ID 0 for each. The [relative wait][wait]
of 10 cannot expire while [dispatch][dispatch] subtracts zero. Each catalog
has 59 identical poses. Callbacks independently update scale, rotation,
group, duration, speed-dependent enablement and damage (152–196, 270–298,
430–474, 594–644). Static damage 10 and the pose count cannot certify these.

The [import][import] already has ground key 1 and air key 2 (CSV lines
6945, 7370). The [recorder][recorder] could promote a repeated zero to 2,
but zero on the first sample would set `True`. Neither `False` flag nor either lone
row establishes the original raw sequence. At `2149831`, an overlapping
target yielded predictions 1 and 2 from public 0. Neither release has
an advancing successor. Project the single air sample to 1, retain ground
1 and preserve raw filters. At public 1, unfiltered range and both forms
of `in_range` return zero. Phase-selected range still sees static reach
of about 1.953 in each direction. Neither result proves a clear.

## Separate recordings and collision passes

Eight [offline runs](public-frame-verification.md#offline-roster-profile)
used two Jigglypuffs. Each was repeated with stock Slippi Recording,
once with `2149831` and once with `91999c4`. The two recordings matched
on all 8,384 retained POST_FRAME samples (frame, port, fighter, motion,
percent and raw float bits). Separate collision runs matched both sets
of inputs and all 1,423 pre-tick snapshots. Motion, counter and percent
matched **2,146/2,146** late player samples at `tick − 123`. Comparing
one frame earlier or later failed 603 and 595 times respectively.

| Motion | Observed raw | Public | POST_FRAME samples |
| --- | --- | --- | ---: |
| Startup 346/347/354/355 | 1–15 | 1–15 | 225 |
| Charge 348/356 | 0 | 1 (already normalized) | 513 |
| Full 349/357 | 0 | 1 | 200 |
| Release 350/358 | 0 | 1 | 1,010 |
| Ground turn 351 | 0 | 1 | 162 |
| Air turn 359 | not seen | 1 on transferred 0 | 0 |
| Hit 362 | 0 | 1 | 54 |
| End 352/353/360/361 | 0–31 | 1–32 | 160 |

Of **2,324** Rollout samples, 1,586 changed by +1, including 1,431
previous zeros. No startup or already-corrected charge sample changed.
Six grounded reversals took 27 ticks each. Edge attempts stopped at
the boundary. Air turn and carried end counters are [callback][roll]
and synthetic parser checks only, not captures.

Two separate changes account for the other 185 corrected samples
(14 previous zeros). Six platform drops from 39 enter 244 at raw 0
and advance through 21. After 360/361, three helpless falls enter 35
at raw 0 and can wrap 7→0. Three unrelated fast-walk samples on the
`hit` path still truncate to zero after fractional wraps, not fresh entries.

- `original` and `mirror`: landing can carry only ID 0 into 350,
  and leaving the ground can carry IDs 0–2 into 358. All 417 airborne
  release passes match the sole air recording's ID 0 radius and relative
  X/Y within 0.000002. This supports the frozen key, not a universal trajectory.
- `end`: both players keep only IDs 1 and 2 for 105 passes after the
  first three-slot pass. The counter never changes.
- `hit`: at tick 278 ID 0 on 350 was accepted for 18 damage. Before
  POST_FRAME 155, the attacker switched to 362 and the victim to 87.
  This is the only motion disagreement in 1,016 release, turn and hit
  collision passes compared with the recordings. The next 53 collision
  passes show no slots on 362. This does not establish another charge's damage.

## Reproduce

Run `python -m unittest test_puff_clocks test_rollout_witnesses` without
a disc. The [witness tests](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_rollout_witnesses.py) expand
recorded spans through synthetic Console packets. The positive tests use
a stationary Fox at each pose's X, plus distant and air exclusions.
Pound, Rest and Sing were not sampled in the Rollout runs.

To regenerate from private captures, set `TRACE_ROOT` to the directory
containing `offline/`, `turn/`, `rollout/`, `cross/`, `record/`,
`cross-record/` and `puff-post/` with their manifests:

```sh
python -B scripts/extract-rollout-witnesses.py "$TRACE_ROOT" | cmp - test_artifacts/rollout_passes.jsonl
```

The [reducer](../../scripts/extract-rollout-witnesses.py) stores one
row per run. `post` spans are `[port, first frame, count, motion,
first raw, step, first public]`. `movement` retains the previous motion
and raw sequence. `collision` spans are `[port, first tick, count, motion,
enabled IDs, ID 0 damage or null]`; `air_geometry` stores the sample count
and min/max radius and relative X/Y. `alignment` stores tick and late
counts then mismatches at −1/0/+1. `comparison` stores packet, changed
and corrected-zero counts. Only `hit` has `contact`: tick, motion, ID,
next motion, pending damage, recorded attacker and victim motions, percent.

[test]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_puff_clocks.py
[count]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/scripts/audit-prediction-coverage.py
[clock]: zelda-clocks.md#clock-and-evidence
[left]: sing-clocks.md
[lookup]: ../../melee/framedata.py#L394-L397
[filter]: ../../scripts/build-hitbox-catalog.py#L58-L69
[init]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPurin/ftPr_Init.c#L114-L387
[aobj]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L91-L136
[pound]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPurin/ftPr_SpecialS.c
[switch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/inlines.h#L72-L90
[sing]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPurin/ftPr_SpecialHi.c
[rest]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPurin/ftPr_SpecialLw.c
[roll]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPurin/ftPr_SpecialN.c
[wait]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L31
[dispatch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1321-L1351
[import]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/41a9a7096ff396a90e399907c3667090ddf6231c
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/41a9a7096ff396a90e399907c3667090ddf6231c/melee/framedata.py#L574-L591
