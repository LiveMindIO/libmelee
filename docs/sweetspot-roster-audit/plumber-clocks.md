# Mario and Dr. Mario: cape, Super Jump Punch and tornado

**Keep the existing keys for 0 and 21, motions 345–350.** Both down-B
inputs start in **350**. Motion **349** continues the same clock on
ground contact. Its first CSV key is 10 for both fighters. The earlier
catalog pulse has no corresponding CSV rows. A second limitation affects
Dr. Mario's cape: the historical third X coordinate was zeroed.

## Native clock

Paths below refer to [doldecomp `d15c9cffe`][src], relative to `src/melee/ft`.
`ftdata.c:324–598` dispatches both fighters to Mario's specials.
`chara/ftMario/ftMr_Init.c:68–132` and `chara/ftDrMario/ftDr_Init.c:74–138`
bind the six states to the same callback families.

- [Cape][side] enters 345 or 346. Losing ground or landing can switch
  between them (`252–305`, `chara/ftCommon/inlines.h:72–90`). The cape
  item and the reflector controlled by `cmd_vars[1]` are separate from
  the fighter attack slots. The variable is set at 6 and reset at 34.
- [Super Jump Punch][up] enters 347 or 348. Opcode 25, operand 2, changes
  air status at Mario 7 or Doc 4 (`ftaction.c:522–537`,
  `ftcommon.c:533–545`). It keeps the motion ID. Neither collision
  callback switches 347↔348. Landing, cliff capture, falling or
  interruption can end the path.
- [Tornado][down] enters `ftMr_MS_SpecialAirLw` from **both** callbacks
  (`77–115`). `ftMr_SpecialAirLw_Coll` can switch 350→349 through
  `doAirCollIfUnk` (`280–310`). Ground loss or an eligible B tap can
  switch 349→350 through `doPhys` (`158–205,255–278`). Both directions
  clear `cmd_vars[2]`, which the B-tap branch requires. The script sets
  it only before the first wait, a command skipped on transfer. The
  branch alone cannot establish that tapping B after landing works.
  The first CSV key does not establish the earliest possible landing.

Five motions per fighter (345–348 and 350) have fresh starts.
Their entry callbacks request start 0, speed 1 and call `ftAnim_8006EBA4`
immediately after the motion change. The first dispatch sees raw 0,
timer −1 after subtraction; the extra update reaches **raw 1** on the
same tick. See `fighter.c:1217–1345`, `ftanim.c:370–425,552–570` and
`ftaction.c:1321–1350`. Replay commands in execution order, adding
relative waits and replacing the timer with `operand − raw` for absolute
waits ([lbcommand.c][waits]). All twelve streams start their waits with
an absolute target. Mario 345 repeats absolute 12; the second wait expires
immediately. Expand finite counts and follow jumps, including 348 to the
347 script for both fighters and Doc 346 to 345. No animation loop,
animation timer, frame guard or callback rate change appeared here.

Thus **public = raw** for uninterrupted unit-rate playback and the
carried integer counters below. The twelve `False` flags, zero generator
adjustments and zero package offsets agree with that derivation.
Neither attack duration nor actionable timing follows from the CSV end:
there are no script IASA commands or recorded IASA flags in these rows.

## Fighter slots

Inclusive static keys. A damage tuple lists base values in ID order
starting at 0. The CSV spans all listed keys within its bounds, including
each intervening inactive sample. No projectile markers occur.

| Motion | DAT / animation length | CSV bounds | Mario (0) | Dr. Mario (21) |
| --- | --- | --- | --- | --- |
| 345 | 297 / 36 | 1–35 | 12–14 (10,8) | 12–14 (12,10,10) |
| 346 | 298 / 36 | 1–35 | 12–14 (9,7) | 12–14 (12,10,10) |
| 347, 348 | 299, 300 / 38 | 1–37 | 3–6 (5,5), 7–22 (1,1), 23–24 (3,3) | 3 (5,5), 4–19 (2,2), 20–21 (3,3) |
| 349 | 301 / 80 | **10–79** | 8–9 (2,2), M (1,1), 38–39 (5) | 8 (3,3), 14 and 21 (2), 28–29 (3), 38–39 (4) |
| 350 | 302 / 80 | 1–79 | 8–9 (2,2), M (1,1,1,1), 38–39 (3) | 8 (3,3), 14 and 21 (2), 28–29 (1), 38–39 (4) |

M = 12–13, 15–16, 18–19, 21–22, 24–25, 27–28. The 349 CSV first
reports activity at Mario 12 and Doc 14. Both have an empty key 10.
For up-B the initial replacement changes ID 1 from bone 32 to 4.
Subsequent clears and creates share a dispatch: Mario 9,11,…,23;
Doc 8,12,16,20. No inactive key separates those phases. Final clears
are 25 and 22 respectively. Actual hit counts depend on collision.

## Switching during a pulse

The [scheduler][order] runs fighter processes in ascending priority
(`fighter.c:894–908`): animation/commands 1, input 3, physics 4, map
collision 6, position update 9, fighter collision 13, hit processing 14.
See `fighter.c:1657–1692,2124,2164,2464–2483,2540–2556,2609–2627`
and `ftcoll.c:3032–3079`. Map collision can change motion **after**
source commands and **before** the fighter collision check.

Both cape and tornado switches pass `cur_anim_frame = n`, speed 1,
without an extra advance. For positive `n`, the motion change requests
`n − 1` and updates twice to reach `n`. `Ft_MF_SkipHit` bypasses the
ordinary slot reset (`fighter.c:950–957`). `Ft_MF_UpdateCmd` selects
the [seek dispatcher][seek]: it subtracts one from `−n`, processes
waits and control flow, and steps past fighter commands by length
(`ftaction.c:209–213`). In particular, it skips target creates and
clears through `n`. The next ordinary dispatch resumes with the pending
wait. The slot active on the switch can still belong to the source.

As a control, model one switch in each direction at **every** positive
integer below the animation length. Seed the slots with the source
after dispatch at `n`; seek the target as above, then resume normal
commands at `n + 1`. Compare through length − 1 against the target
script replayed from zero. Across 456 hypothetical switches and 15,160
counter comparisons, the presence of any slot always agreed. **38
switches** differed in IDs or base damage until the next clear:

- Mario cape at 12–14 retains the source damage pair.
- Mario tornado during M retains two or four slots; at 38–39 it retains
  base 5 or 3. For example, landing after 350 creates at 12 predicts
  four slots through 13, clear at 14, then two at 15 if still in 349.
- Doc tornado at 28–29 retains base 3 or 1. Equal damage elsewhere
  need not imply equal radii: at 38, ID 0 has radius 9.3744 in 349
  and 8.2026 in 350.

This checks the command paths conditional on a switch. It makes no
claim that every switch is physically reachable. Live alignment would
require raw counters, script timer and pointer, slot state before and
after the switch, and collision-pass positions. Blending, slope rotation,
hitlag, reflection, intersection, priority and accepted damage remain
unverified.

## Reproduction and controls

Use the [pinned extractor and local GALE01 revision 2 disc][setup].
The SHA-256 of concatenated binary SHA-256 digests of `PlMr.dat`,
`PlMrAJ.dat`, `PlDr.dat`, `PlDrAJ.dat` in that order was
`4208e2390a0304b0d9ec2cb0399d7832a4a216848ec59ead269ecc0e0dcb88ab`.
The twelve `describe` results matched the corresponding `disc` entries
in `paired-source.json` (`contexts["<fighter>:<motion>"]`). For each
`DiscFrameData.action_for_state` record, run
[`normal_slots(record, 1, key)`][audit] on its expanded commands.
For 349 this uses the shared coordinate to check the static script
only. Every `(key, ID, damage)` matched. Comparing `posed_frame` at
each original key reproduced all **294** combat and XYZR samples in
**128** phases. There are 140 active action keys versus 137 in 586
CSV rows. The three absent keys account for six poses.

Minimize maximum absolute error over permutations of active `(x,y,r)`
triples per recorded key, facing right. Repeat at each adjacent active
catalog key in the same motion. At tolerance 0.001:

| Group | Same key matches | Adjacent matches | Interpretation |
| --- | ---: | ---: | --- |
| Mario cape and both up-B pairs | 88/88 | 0/164 | Same-key error < 0.000012; adjacent error > 0.0059 |
| Both tornado pairs | 43/43 | 38/38 | Repeated geometry cannot distinguish adjoining keys |
| Doc cape | 0/6 | 0/8 | CSV `hitbox_3_x` is zero at all six keys |

The [old Doc rows][old] include implausible third X values at 13.
[Commit `062ed4f`][zero] zeroed that column. Catalog ID 2 X at 12–14
is 8.9536, 6.1823, 3.6507 grounded and 10.1915, 6.4173, 0.9950 aerial.
The remaining coordinates and radii in storage order agree within
0.000006. Do not shift keys or infer runtime geometry from that edit.

Run `python -B -m unittest test_plumber_clocks` offline. The [tests][test]
check all CSV keys, phase boundaries, Console offsets and selected
`in_range` predictions. Center a stationary target on each next pose
including recorded displacement: 288 predictions return the requested
key; six early 349 poses return 0 because the predictor skips absent
movement rows. Every phase returns 0 when already at its end or when
the target is at X = 1000. With Doc at the origin
facing right at 11 and airborne Fox at (20,14) on Final Destination,
both cape variants return 12 for ID 2, 0 for IDs 0/1 and 0 unfiltered.
That difference is internal to the single-sphere prediction model.

[src]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[side]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMario/ftMr_SpecialS.c#L116-L305
[up]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMario/ftMr_SpecialHi.c#L24-L155
[down]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMario/ftMr_SpecialLw.c#L77-L310
[waits]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L82
[seek]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1393-L1424
[order]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/gobj.c#L88-L141
[setup]: public-frame-verification.md#reproduce
[audit]: ../../scripts/audit-disc-frame-origins.py#L48-L94
[old]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/912e34b155cf3f03c7109299fc83c4b29e4b1bef/melee/framedata.csv#L27827-L27864
[zero]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9
[test]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_plumber_clocks.py
