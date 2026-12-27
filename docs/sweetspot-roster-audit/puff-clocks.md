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
| 350 Rollout release | 304 | 0 → 0, frozen | 1 only (1) | 1–59 static | 0 |
| 358 air release | 312 | 0 → 0, frozen | 2 only (2) | 1–59 static | 0 |

Read `contexts["15:<motion>"]` in the [paired report](public-frame-verification.md#reproduce).
All seven `actiondata.csv` flags are `False`. None has a Console supplement,
extractor offset or package shift. Neither replay supplies these transitions.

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
row establishes the original raw sequence. From raw 0, the candidate
returns 1/2 respectively for an overlapping target. A hypothetical air
counter 1 also returns 2, but no reviewed release path reaches raw 1.
Exclude all three lookups. Missing rows supply no clear.

## Runtime correction candidates (separate review)

Only 350/358 show a raw-zero conflict here. Verify repeated post-frame
zeros on release and transitions before adopting a Console-only 0 → 1
mapping. Keep both resource timelines unchanged. Even a normalized 1 → 2
lookup on 358 would still describe a frozen animation. The exclusion test
checks repetition without assuming which public key is correct.

Run `python -m unittest test_puff_clocks` from the repository root.
The test sets facing right after parsing and places a nearby Fox at each
pose's X. It checks distant targets, phase ends and Sing's aerial exclusion.
No live sampling, collision, sleep, damage or carried geometry was measured.

[test]: ../../test_puff_clocks.py
[count]: ../../scripts/audit-prediction-coverage.py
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
