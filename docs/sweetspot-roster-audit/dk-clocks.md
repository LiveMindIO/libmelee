# Donkey Kong: Giant Punch, Headbutt and Spinning Kong

At `813b60f`, **retain the raw counter and CSV keys for all eight**.
The complete fresh-entry catalog windows hold for `3:372,373,377–381`.
**`3:382` lacks two opening poses at public 2.** Its existing 3–5 and
11–66 samples are correctly keyed. A constant shift would break them.

## Fresh attacks

Inclusive keys from native command replay at unit rate. Parentheses give
create damage in ID order from 0. Each spin repeat clears and recreates
three slots on the same tick. CSV rows start at 1 and include the gaps.

| Motion | DAT / animation length | Last CSV | Fighter slots |
| --- | --- | ---: | --- |
| 372 ground / 377 air | 322 / 45, 327 / 45 | 44 / 43 | 17 (12,12); 18–21 (10,10) |
| 373 ground full | 323 / 45 | 44 | 17 (18,18,18); 18–21 (30,30,30) |
| 378 air full | 328 / 45 | 44 | 17 (16,16,16); 18–21 (27,27,27) |
| 379 ground | 329 / 60 | 59 | 20–21 (5,5,5) |
| 380 air | 330 / 60 | 59 | 20–21 (10,10) |
| 381 ground | 331 / 85 | 84 | 3–5 (12,12); 2 × 8 from 19 (8,8,8); 3 × 8 from 35 (3,3,3) |
| 382 air | 332 / 85 | 81 | **2–5** (10,10); 4 × 8 from 11 (5,5,4); 3 × 8 from 43 (2,2,2) |

Paths below are relative to [pinned `src/melee/ft`][native].
`ftdata.c:256,328,364,436,472,508,580` and `chara/ftDonkey/ftDk_Init.c:351–504`
bind these motions. Every fresh attack requests start 0, speed 1 and
calls `ftAnim_8006EBA4` on entry. The initial animation evaluation samples
0; the extra advance reaches raw **1** (`fighter.c:1217–1345`,
`ftanim.c:370–425,552–570`, [AObj][aobj]). The [dispatcher][dispatch]
subtracts 1 **before** processing commands, including at 0. While due,
[relative waits][waits] add to the timer; absolute waits replace it with
`operand − raw`. None of these animations wraps or changes rate.

- [Giant Punch][punch] (52–137, 233–256, 352–403): a B edge in loop
  370/375 starts 372/377 afresh. Reaching ten swings stores charge and
  exits. Using the stored maximum enters 373/378 directly. The first pair
  waits for 2 then 17. The full pair's three relative waits of 4 expire
  at 3, 7 and 11; absolute 17 aligns both paths. Replace at 18, clear at
  22. All six labeled full-charge sourspots remain at 17. Partial punch
  callbacks cache the first enabled damage and add twice the swing count
  (147–195, 266–315; `ftcoll.c:2991–3007`). `PlDk.dat` `ext_attr` at data
  offset `0x3b14` has `(10,2)` at +`0x2c` (`types.h:616–619`,
  `chara/ftDonkey/types.h:65–70`). Script damage alone cannot predict damage dealt.
- [Headbutt][side] (30–64): both scripts wait for 4 then 20; relative 2
  clears at 22. [Spinning Kong][spin] (39–92): ground waits for 3, 6, 19;
  air starts with **relative 3**, then waits for 6, 11. The eight-tick
  groups end with clears at 59 and 67 respectively.

## Aerial Spinning Kong discrepancy

At DAT file offset 17080, relative 3 leaves `−1 + 3 = 2` at raw 0,
then 1 at raw 1. Raw 2 executes creates 17108 and 17128 before absolute
6 at 17168. Clear 17172 therefore remains at 6. The [extractor][timer]
starts with timer 0 and adds 3, dating both creates to 3. The historical
CSV already enables two slots at 2 (`290f7a6:melee/framedata.csv:39125`).

Using the [static pose calculation][pose] at FigaTree time **2** with
those two create records, scale 1 and facing right gives `(x,y,z,radius)`:

- ID 0, bone 29: `(2.43421172, 6.74203971, 12.00090293, 6.24959993)`.
- ID 1, bone 51: `(−0.08991118, 18.44669787, −3.63172330, 6.24959993)`.

Both XY/radius triples match the recording within 0.00001. The [ordinary
phase query](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/melee/bot/hitbox_phases.py#L122-L165) cannot supply
these samples. On Final Destination, right-facing airborne DK at `(0,20)`
on 382:1, zero velocity, airborne Fox at `(18,22)`: `in_range` returns
**2** unfiltered and **0** separately for phases `0:29:1` and `1:51:1`.
With recorded lift 0.6609993, ID 0's center is 16.5415 units from the
modeled target center, inside the 17.2496 radius sum. The tests check
the recorded result and both transforms. Centering Fox separately on each
time-2 pose returns **2** unfiltered and **3** selected. Both opening
catalog samples are missing. Live collision at 2 remains unobserved.

## Transfers

Map collision follows animation and precedes fighter collision
(`fighter.c:894–905,1681–1692,2480–2483,2540–2556,2609–2627`).
Both directions pass the current positive counter `n` at rate 1
(`chara/ftCommon/inlines.h:72–90`). The motion change samples `n−1` then
`n`. `Ft_MF_UpdateCmd` [seeks][seek] from timer `−n`, subtracts one,
processes waits and skips fighter commands through `n` by word length.
Normal dispatch resumes at `n+1`.

- 372↔377, 373↔378 and 379↔380 retain source slots (`Ft_MF_SkipHit`;
  [punch][punch] 491–509, 541–559; `chara/ftDonkey/forward.h:31–36`;
  `chara/ftCommon/forward.h:9–12`; [side][side] 25–28, 93–130).
  Partial punch shares script IDs and damage. Full punch carries source
  damage until replacement or clear. Landing during 380:20–21 can retain
  two 10s in 379, whose fresh script has three 5s.
- 381↔382 **clears** enabled slots ([spin][spin] 26–29, 124–163;
  `fighter.c:950–957`, `ftcoll.c:3121–3129`, `../lb/lbcollision.c:1952–1955`).
  Landing at 382:20 skips 381's create at 19; the next create is 27.
  Conversely leaving ground at 381:12 skips 382's create at 11 until 19.

Model one transfer at every positive integer below the animation length,
then compare through length − 1 with fresh destination IDs and create
damage. Of 462 hypothetical switches, 10 full punches, four Headbutts
and 103 spins differ for at least one key. This does not establish
physical reachability, collision geometry, rehit or accepted damage.
The static API has no transfer history.

## Offline controls

Run `python -B -m unittest test_dk_clocks`. In `test_game_2.slp`, P2
enters 380:1 at 2756 and lands from 380:38 to 379:39 at 2794, after
the clear. Six 382 entries start at 1; the run at 1192 repeats counters
and reaches 84 at 1293. Raw floats and Console agree. The replay has no
punch, grounded spin or active switch witness. Synthetic packets check
parsing in both directions. No script or CSV IASA flag establishes an exit.

The [ground][ground] and [air][air] punch additions supplied 175 rows
without `actiondata.csv` entries. The [other four][other] supplied 283
rows and four `False` flags. The recorder checked the current row for
zero and deduplicated by key; a missing flag cannot establish the origin.
The [third-X cleanup][cleanup] affected 2, 40 and 56 active rows of 379,
381 and 382. Excluding just those coordinates, all 126 shared active
keys match the catalog within 0.00009 in XY/radius after slot permutation.
All 228 directed adjacent-key comparisons for punches and spins exceed
0.074; Headbutt repeats the same pose.

Using [the pinned disc procedure][setup], all eight `describe` records
matched both reports. `posed_frame` reproduced all 360 poses and combat
records in 65 phases. Replaying `normal_slots(record, 1, key)` on ordered
commands independently yielded 362 `(key, ID, damage)` samples, differing
only at 382:2. SHA-256 of concatenated binary digests of `PlDk.dat` then
`PlDkAJ.dat`: `cbe787db5ba00a76e1b9b82ea5c29ce01d8d76b99282aa3acf9fbbf02f218a4d`.
The tests check all 458 rows, each retained pose one key ahead and each
phase after expiry. These predictions assume uninterrupted playback.

[native]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[punch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftDonkey/ftDk_SpecialN.c
[side]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftDonkey/ftDk_SpecialS.c
[spin]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftDonkey/ftDk_SpecialHi.c
[aobj]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L91-L136
[dispatch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1321-L1351
[waits]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L54
[seek]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1393-L1424
[timer]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef/melee/_subaction.py#L427-L491
[pose]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef/melee/disc_framedata.py#L493-L545
[ground]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/2d18ad3ba116b08d599e15ffa1ff998042c474c9
[air]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/ef679270ff95f0d42339dcdf1608282a35023349
[other]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/290f7a6d2758c8529a829b834ed6102b98f608d5/melee/framedata.py#L702-L837
[cleanup]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9
[setup]: public-frame-verification.md#reproduce
