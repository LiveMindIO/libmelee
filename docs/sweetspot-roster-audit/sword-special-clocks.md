# Marth and Roy: neutral-B releases and up-B

**Keep the existing keys for all ten contexts.** On fresh entry at unit
speed, the raw animation counter, public `action_frame` and catalog key
agree. Recorded CSV keys use that same clock where present. Roy `26:343`
has no rows for keys 1–8. Its script enables four hitboxes at 5 and clears
them at 11. Shifting the two recorded active rows by four would put both
on the wrong poses.

## Entry and charge

Native references below are relative to `src/melee/` at
[`d15c9cffe`](https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee).
`ft/ftdata.c:379,387,487,495,523,531,595,603` dispatches both fighters to
the Mars callbacks. `ft/chara/ftMars/ftMs_Init.c:45–108,309–328` and
`ft/chara/ftEmblem/ftFe_Init.c:41–104,305–324` map states
343/344/347/348/367/368 to DAT actions 297/298/301/302/321/322.

- [Neutral-B][neutral] (36–86, 144–195, 242–254, 362–386): startup 341/345
  enters at 0, rate 1, then advances once. Loop 342/346 enters at 0 without
  that advance. Releasing B in loop IASA sets `cmd_vars[0] = 0`, selecting
  End0 (343 ground, 347 air), including partial charge. The animation
  callback runs before IASA. If `++cur_frame > x0 * 30`, it selects End1
  (344 ground, 348 air) automatically. **Both** release paths request
  start 1, rate 1, with no extra advance. Charge duration never becomes
  the release's starting frame.
- `ftMs_Init.c:538–543` resets the charge counter. Reading `ext_attr` at
  fighter data root +4 gives `(x0, x4, x8)` = `(4, 7, 5)` at `PlMs.dat`
  data offset `0x38a8` and `(7, 6, 5)` at `PlFe.dat` offset `0x3a00`
  (`ft/types.h:616–619`, `ft/chara/ftMars/types.h:33–37,68–70`).
  Auto-release therefore takes 121 or 211 loop increments respectively.
  End0 recalculates enabled slots using `x4 + (cur_frame / 30) * x8`
  with integer division (256–294; scaling in `ft/ftcoll.c:2991–3007`).
  Script damage below is the create value; actual damage can differ.
- [Up-B][up] (23–56, 92–264): 367 ground and 368 air request 0, rate 1,
  then call `ftAnim_8006EBA4` once. At Marth 6 or Roy 10, opcodes 20, 19
  and 25 set the throw flag, set command variable 0 to 1 and select
  airborne state 2 (`ft/ftaction.c:457–490,522–537`, `ft/ftcommon.c:533–545`).
  Ground-start 367 can become airborne while staying in 367. Steering,
  facing changes, landing, ledge capture or a fall can change the trajectory
  or end the action; takeoff does not start a fresh 368.

### Why both fresh paths show 1

`ft/fighter.c:1217–1295,1338–1345` requests `start − speed` for a nonzero
start. The first animation evaluation samples that request; the second
advances one rate step to 1 (`src/sysdolphin/baselib/aobj.c:91–135`,
`ft/ftanim.c:370–425,552–570`). The release timer starts at −1 and
`ftAction_80073354` decrements it to −2. The first absolute wait sets it
to `2 − 1 = 1`. Up-B instead initializes at raw 0 with timer 0;
`ftAction_80073240` subtracts 1, absolute wait 2 leaves 2, and the extra
animation/command step reaches raw 1 with 1 remaining.

On subsequent advancing ticks, execute due commands in order until the
timer is positive. Absolute waits set `operand − current frame`; relative
waits add their operand (`ft/ftaction.c:1321–1391`, `lb/lbcommand.c:19–51,70–75`).
These scripts have no loop or animation timer reset. Animation precedes
input and map collision (`ft/fighter.c:894–900,1681–1692,2123–2125,2480–2483`).

### Ground/air carry

Neutral-B end collision chooses 343 ↔ 347 or 344 ↔ 348 using the same
command variable ([310–360][carry]). The helpers in
`ft/chara/ftCommon/inlines.h:72–90` pass the current animation frame.
`Ft_MF_SkipHit` and `Ft_MF_UpdateCmd` preserve hit state and seek through
the destination script, skipping past fighter commands without spawning
their hitboxes again (`ft/forward.h:177,206`, `ft/fighter.c:950–956,1338–1345`,
`ft/ftaction.c:1393–1424`). Air release scripts jump to the ground command
stream via opcode 7. Their animation tracks are separate. A state change
can first appear midway through the release; retain the observed counter.
The exact live geometry across an active switch remains unverified.
On disc, aerial End1 348 follows 344's command windows for both fighters;
neither has packaged 348 CSV or catalog coverage.

## Ordered disc checks

Re-read GALE01 revision 2 with the [pinned extractor][extractor] and
compared `scripts/audit-disc-frame-origins.py`'s `describe` output against
the ten `contexts` in `paired-source.json`. Replaying ordered waits and
hitbox commands from the entry clocks above reproduced the active keys,
engine IDs and base damage, including inactive neighbors. Re-posing with
`posed_frame` reproduced all 263 catalog poses and their combat records
across 91 phases. The extractor and package apply zero offset throughout.
This checks reproducibility; the separate CSV comparison below tests pose
alignment against recorded samples.

| Fighter:state | Inclusive script/public keys and damage by engine ID from 0 | Clear | CSV bounds | CSV active |
| --- | --- | --- | --- | --- |
| Marth `18:343,347` | 5–10 (7,7,7,7) | 11 | 1–33 | 5–10 |
| Marth `18:344` | 5–10 (28,28,28,28) | 11 | 1–33 | 5–10 |
| Marth `18:367,368` | 5 (13,10,10); 6–10 (7,7,6) | 11 | 1–39 | 5–10 |
| Roy `26:343` | 5–10 (6,6,6,6) | 11 | **9–33** | **9–10** |
| Roy `26:347` | 5–10 (6,6,6,6) | 11 | 1–29 | 5–10 |
| Roy `26:344` | 9 (50,50,50) | 10 | 1–33 | 9 |
| Roy `26:367,368` | 9 (5,5,5,3); 10–15 (2,2,2,1); 16–21 (1,1,1,1) | 22 | 1–48 | 9–21 |

Roy 343 waits for 2, 5, 9, 11 and 28. Creates at DAT offsets
15208/15228/15248/15268 precede the wait for 9; clear at 15372 follows
the wait for 11. Roy 344 waits through 5 before creating at 9. Marth
up-B replaces IDs at 6. Roy up-B clears and recreates all four at
10, 12, 14, 16, 18 and 20. After the last two-tick wait, the clear at
22 precedes an already expired absolute wait for 20. It cannot move the
clear earlier. None of the ten has a recorded IASA flag or script IASA.

## Independent observations and prediction limits

- In `test_game_2.slp`, P3 Marth's raw post-frame float at `0x22` and
  `Console` agree. Frame 809 shows 345:11, 810 shows 347:1, 814–819 show
  347:5–10 and 820 shows 347:11. Frame 833 shows airborne 347:24;
  834 shows grounded 343:25. This landing is **after** the clear.
  Air up-B enters 368:1 at 2613, reaches 5 at 2617, repeats 8 at
  2620–2624 and reaches 11 at 2627. Count animation time, not packets.
  The reviewed replays supply no Roy entry or full-charge witness.
- Roy 343 already spans only 9–33 in `7d4899f:melee/framedata.csv`
  (lines 27041–27046, 27057–27069 and 27072–27077). The reason for
  the missing prefix is unknown. At 9 and 10 the third slot's X was
  `−3.318753e12` and `3.649125e24`; `062ed4f` zeroed it. Exclude only
  Roy's CSV slot 3 X across these actions. Keep its Y and radius.
- For each recorded active key, minimize maximum absolute component error
  over permutations of CSV `(x,y,size)` against catalog `(x,y,radius)`.
  All 30 Marth keys agree within 0.000015 and 35 Roy keys within 0.001.
  All 111 directed comparisons with adjacent active catalog poses exceed
  0.638. Roy 343 keys 9 and 10 give errors 0.0000110 and 0.0000144;
  every other active key exceeds 0.638. Key 11 is recorded inactive.
  Key 8 has no CSV sample. Keep keys 1–8 absent; never substitute 347.
- `get_framedata(26, 343)` exposes a CSV summary of 9–10 and catalog phases
  of 5–10. `FrameData.in_range` scans future keys and skips missing
  movement rows even for a selected phase (`melee/framedata.py:394–397`).
  For ID 0, targeting the key-5 center from 4 returns 0; targeting the
  key-9 center from 8 returns 9. Other early targets can overlap a later
  retained pose. A zero result cannot establish a miss on an absent key.

Run `python -B -m unittest test_sword_special_clocks` offline. The tests
compare raw and parsed replay counters, check each script window against
public phases and CSV neighbors, and target each recorded pose one step
ahead with a stationary grounded attacker and a synthetic defender.
They verify lookup and prediction behavior only. Live contact, rehit,
damage, blended poses and interruptibility remain outside this evidence.

[neutral]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMars/ftMs_SpecialN.c
[carry]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMars/ftMs_SpecialN.c#L310-L360
[up]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMars/ftMs_SpecialHi.c
[extractor]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef
