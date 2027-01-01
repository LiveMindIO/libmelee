# Yoshi (14): Egg Lay, Egg Roll and Yoshi Bomb

**Keep all six Console origins and packaged keys.** Four motions support
24 phase-selected next-key checks on advancing clocks. Both Egg Rolls also
return 2 from public 1, but their callbacks keep the counter at 1. Treat
these as separate synthetic lookups. No live Yoshi capture was used.

| Motion | DAT | First raw → public on reviewed path | CSV active | Catalog ID → keys |
| --- | ---: | --- | --- | --- |
| 346 / 351 | 295 / 298 | 1 → 1 | 17–21 | 0, 1 → 17–21; 2 → 17 |
| 357 / 362 | 302 / 307 | 0 → 1, repeats | 1, 2 | 0 → 1–59 static |
| 366 | 311 | 1 → 1 | 27 | 0 → 27 |
| 368 | 313 | direct 1 → 1; from 366 at 20 → 20 | 19, 20 | 0 → 19 |

## Clock and recorder evidence

Paths below are relative to [doldecomp `d15c9cffe`][ft]. `chara/ftYoshi/ftyoshi.c:93–346`
binds the callbacks. At start 0, rate 1, first dispatch sees raw 0;
an extra `ftAnim_8006EBA4` reaches 1. A seek to 20 at rate 1 samples 19
then advances to 20. `SkipHit` preserves enabled slots; `UpdateCmd` runs
waits while skipping destination fighter commands through the seek.
See `fighter.c:950–957,1217–1345,1681–1692`, `ftanim.c:370–425,552–570`,
`ftaction.c:1321–1351,1393–1424` and [animation playback][aobj].

The [original import][import] adds all six flags and 129 rows. Its parent
has no flags for these pairs. The [recorder] sets the flag on the first
sample only. It promotes the first raw 0 to key 1. For an already seen
motion it checks the **current** sample's flag and increments a zero
again: raw `0,0,0` yields keys `1,2,2`, while `0,1,2` yields `1,1,2`.
[Duplicate keys][dedup] retain the first row. Key 2 alone cannot identify
the raw counter. The original key order and all six flags survive. Of the
129 rows, only the two third-slot X values at 17 changed.

### Egg Lay

[Entry and switches][neutral] give 346 and 351 the extra advance. Both
recordings start at 1 with `False` and run through 39. In the [paired
report][paired], both scripts wait until 17, create IDs 0–2 on bone 68,
wait until 18, remove ID 2, then [wait four more][wait] and clear at 22.
The ground/air switch preserves time and slots (`chara/ftYoshi/forward.h:48–52`,
`chara/ftCommon/forward.h:9–12`, `chara/ftCommon/inlines.h:72–90`).
Fighter and item acceptance can instead change 346 to 347/348 or 351 to
352/353 at the current time. The checks assume an uninterrupted whiff.

IDs 0 and 1 match recorded XY and radius within 0.00001 on all 20 poses;
all 32 adjacent comparisons within those phases differ in X by over 0.48.
A [historical edit][zero] replaced corrupt third-slot X with zero. Static
X is 6.99437 / 8.09824. From 16, a Fox centered at relative (−10, 5)
gives 17 unfiltered and zero for every selected phase. A timing shift
cannot fix that reach difference.

### Egg Roll

Both [starts][roll] enter 360. On exhaustion 361 sets raw time and rate
to zero. On floor contact 361 selects 357 (ground) or 362 (bounce) at
that same time and rate. Ground/air changes can preserve slots; reversal
clears them for 358 before returning to 357 (`ftYs_SpecialS.c:607–620,
759–776,954–999,1108–1174,1220–1356`). The `True` flags for 357 and 362
already map every raw 0 to public 1.

At time zero both scripts create IDs 0 and 1 with base damage 4, then
write interaction value 0 for ID 1. The [catalog filter][filter] retains
only ID 0; the paired event summary omits the interaction type. The
relative wait of 10 cannot expire at rate zero. The extractor's loop
replay gives 59 identical poses per motion. Live callbacks separately
rotate, scale, count down, change ID 0's group and recompute damage from
speed (`ftYs_SpecialS.c:425–475,647–714`).

Both recordings have two enabled slots at keys 1 and 2. The second row
matches the first [scale step][scale]: Y 5.74182 × 0.65 ≈ 3.73218,
second-slot X 6.15195 × 1.1 ≈ 6.76714. Contact resets the scale index
to zero. Together with the frozen rate, this supports a **second raw
zero** at CSV key 2. The CSV lacks raw packets. Preserve both historical
samples; neither shifting key 2 to 3 nor treating it as evidence of a
public advance is justified.

### Yoshi Bomb

[Direct entries][bomb] both advance immediately and use `False`. Even
the ground input makes 366 airborne (`ftcommon.c:521–531`). Absolute
waits 8 then 27 create ID 0 at 27 (base 16); direct air waits 14 then
19 create it at 19 (base 14). Both recorded poses match their respective
catalog XY and radius within 0.00001. Neither script clears the slot.

On exhaustion 366 seeks 368 to **20** with `SkipHit | UpdateCmd` among
its flags. This path can carry the 16-base slot past the air script's
14-base create. The original `framedata.csv:36939–36941` has 366:27,
368:20, 367:1 in order; 368:1–19 appear later at 37264–37282. Thus the
first retained 368 row fits a carried descent; a later direct start cannot
replace it. File order supplies no tick IDs or damage. Air exhaustion sets
the descent flag; landing resets 367 to raw 0, public 1 and schedules two
star articles. The missing static pose at 20 supplies no clear or second
create. Keep the CSV tail separate from the direct phase.

## Offline checks

Run `python -B -m unittest test_yoshi_clocks` in libmelee. The [tests]
use synthetic `Console.step()` packets, real movement rows and a fixed
Fox target. `YoshiClockTests.test_selected_next_keys` covers 346/351
(11 poses each), 366 (26→27) and 368 (18→19). All eight phases also
return zero at phase end and for a distant target. From 368:19 the CSV
predicts 20 while selected `0:4:1` returns zero.

`test_frozen_roll_lookup_is_synthetic` isolates two 1→2 results. A
second raw 0 still parses as public 1. From hypothetical public 2,
`in_range` skips all 57 missing movement rows per motion and returns
zero. These checks establish package behavior only. Live sampling,
carried slot damage, collision and accepted grabs remain unverified.

[ft]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[aobj]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L121-L167
[import]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/756f3aadd0d41e448b9ad7bfcdf34def748dc508
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/756f3aadd0d41e448b9ad7bfcdf34def748dc508/melee/framedata.py#L702-L722
[dedup]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/756f3aadd0d41e448b9ad7bfcdf34def748dc508/melee/framedata.py#L817-L848
[neutral]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftYoshi/ftYs_SpecialN.c#L148-L237
[paired]: public-frame-verification.md#reproduce
[wait]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L31
[zero]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9
[roll]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftYoshi/ftYs_SpecialS.c#L362-L422
[filter]: ../../scripts/build-hitbox-catalog.py#L58-L69
[scale]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftYoshi/ftYs_SpecialS.c#L47-L169
[bomb]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftYoshi/ftYs_SpecialLw.c#L32-L190
[tests]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_yoshi_clocks.py
