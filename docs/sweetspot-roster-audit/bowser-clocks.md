# Bowser (5): special attack clocks

**Five positive pairs:** 347, 353, 359, 360 and 362. Keep the existing
keys for uninterrupted starts. Landing 363 has one pose at public 1.
No earlier public counter in that motion can predict it.

The [paired and disc reports][setup] agree for all six motions and startup
361 (NTSC-U 1.02, extractor `d255abe`). Extractor offsets and packaged
shifts are zero. The table uses inclusive public keys and base damage in
engine ID order. CSV bounds describe the recording.

| Motion | DAT | CSV | Activity (damage) | Phases / poses |
| --- | ---: | --- | --- | ---: |
| 347, 353 | 301, 306 | 1–59 each | 16–18 (8,8,12,10) | 4 / 12 each |
| 359 | 311 | 1–79 | 5–6 (13,13), 7–26 (5,5), 27–46 (3,3) | 22 / 84 |
| 360 | 312 | 1–49 | 5–6 (10), 7–26 (3), 27–46 (2) | 11 / 42 |
| 362 | 314 | 1–32 | 32 (21); no script clear | 1 / 1 |
| 363 | 315 | 1–59 | 1 (8), grounded targets only | 1 / 1 |

## Entry and switches

Paths refer to [doldecomp `d15c9cffe`][src], `src/melee/ft`.
`chara/ftKoopa/ftKp_Init.c:93–278` binds the callbacks. At start 0,
speed 1, the first dispatch sees raw 0 and timer −1. [Absolute waits][wait]
set `target − raw`; relative waits add to the timer. The five fresh starts
call `ftAnim_8006EBA4` again, reaching raw 1 on entry. Console keeps raw
for these motions. On a positive seek, `UpdateCmd` consumes waits and
skips fighter commands through the requested counter. `SkipHit` preserves
existing slots (`fighter.c:950–957,1217–1345`, `ftanim.c:370–425,552–570`,
`ftaction.c:1321–1350,1393–1424`, `forward.h:177,206`).

- **Side-B** (`ftKp_SpecialS.c:56–182,635–643`): absolute 16 creates
  IDs 0–3 at `PlKp.dat` offsets `0x3994`–`0x39d0`; absolute 19 clears
  at `0x3a10`. ID 0 targets air, ID 1 ground, IDs 2–3 both. Terrain
  switches carry the current counter with `SkipHit | UpdateCmd`
  (`chara/ftCommon/inlines.h:72–90`). Grab callbacks can replace startup
  with 348/349 or 354/355.
- **Up-B** (`ftKp_SpecialHi.c:29–111,155–235`): the extra animation
  callback on 360 increments a separate field. Absolute 5 creates the
  opening slots. Both scripts clear and recreate at 7. Relative waits
  of four give new phases at 11, 15, 19, 23, 27, 31, 35, 39 and 43.
  Ground overwrites; air clears before each replacement. Both clear at 47.
  Switch flags `0x0C4C5292` include `UpdateCmd` and omit `SkipHit`.
  Switching during a pulse can leave no slot until another create.
  The air-to-ground subtraction branch requires `x70 < counter < x70`
  in the pinned source; the ordinary path carries `cur_anim_frame`.
- **Down-B** (`ftKp_SpecialLw.c:51–139`): ground input enters 361
  airborne. Its CSV ends inactive at 39, before DAT 313's create at 41.
  Animation completion seeks 362 to 30 with `0x0C4C5088` (both flags).
  The [original recording][rows] lists 362 keys 30–32 after 361 and
  keys 1–29 later. Fresh air entry starts at 1. Absolute 32 creates
  ID 0 at `0x3fc8`. There is no movement row or pose at 33. Animation
  exhaustion sets `cmd_vars[1]`; it does not clear the slot. Ground
  contact with `cmd_vars[0]` set and nonpositive vertical speed can
  replace 362 before the fighter collision pass (`fighter.c:894–905,
  1681–1692,2480–2483,2540–2556,2609–2627`).

## Landing and prediction limits

`ftKp_SpecialLw.c:163–170` starts 363 at zero without the extra advance.
ID 0 appears immediately at `0x3fe0`. Relative 2 at `0x404c` leaves
timer 1; the next unit advance clears at `0x4050` (raw 1, public 2).
The [original flag][flag] makes Console add one. CSV key 1 has the sole
active slot and sole positive Y delta (1.6997118). The [recorder][old]
promoted the initial zero, then could discard raw 1 as a duplicate.
The inactive, stationary tail cannot independently identify whether key 2
was recorded at raw 1 or 2. No tail correction follows from this check.

`python -B -m unittest test_bowser_clocks` checks synthetic Console
packets, raw and structured queries, phase boundaries and target masks.
All 151 selected next-key probes across 42 phases succeeded. End-of-phase,
distant and incompatible-target controls returned zero. These are static
lookups; live slot survival, collision priority and accepted damage remain
unverified.

**Reach differs despite matching timing.** A [historical edit][zero]
zeroed third-slot X at 16–18 for both side starts. Catalog ID 2 has
X ≈ 10.78056. At public 15 with right-facing Bowser at (0,0) for 347
or (0,1) for 353 and grounded Fox at (−10,0), unfiltered `in_range`
returns 16 while each phase selector returns zero.

[setup]: public-frame-verification.md#reproduce
[src]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[wait]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L31
[rows]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/756f3aadd0d41e448b9ad7bfcdf34def748dc508/melee/framedata.csv#L30020-L30025
[flag]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/756f3aadd0d41e448b9ad7bfcdf34def748dc508/melee/actiondata.csv#L1494
[old]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/756f3aadd0d41e448b9ad7bfcdf34def748dc508/melee/framedata.py#L702-L838
[zero]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9
