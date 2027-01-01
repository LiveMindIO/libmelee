# Captain Falcon and Ganondorf: special clocks

**Keep the existing keys** for fighters 2 and 25, actions 347, 348, 349,
351, 353, 354, 357 and 359. All 16 fresh starts reach raw 1 on entry.
The [offline test](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_falcon_clocks.py) checks 276 next-pose
predictions across the 12 punch, catch and kick pairs. For the four side-B
searches it checks only the 222 poses where the detection callback can
activate. A search result gives no attack damage.

## Native clock and disc check

Paths refer to [`d15c9cffe`][native] under `src/melee/ft` unless specified.
`ftdata.c:324–602`, `chara/ftCaptain/ftCa_Init.c:88–229` and
`chara/ftGanon/ftGn_Init.c:88–229` select the same Captain callbacks.
All eight entries pass start 0, speed 1, then call `ftAnim_8006EBA4`.
`fighter.c:1217–1345`, `ftanim.c:370–425,552–570` and
`src/sysdolphin/baselib/aobj.c:91–135` give a first evaluation at 0,
then the extra step to 1. The initial command dispatch subtracts one
from timer 0. Replay the ordered commands while the timer is nonpositive:
absolute waits set `operand − raw`, relative waits add the operand.
Advancing one frame subtracts one (`ftaction.c:1321–1350`,
`../lb/lbcommand.c:19–51`). Every first wait here is absolute.

Re-read the [pinned GALE01 revision 2 disc][setup] with extractor `d255abe`.
All 16 `describe` records matched `disc.json` and `paired-source.json`
([#72](https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/72), `813b60f`). No animation
loop, timer reset, frame guard or extractor offset applied. Replaying
`timeline.commands` from that entry through animation length minus one
matched engine IDs and damage on 424 static keys. Filtering for fighter
interaction and comparing `posed_frame` by ID reproduced all 1,038 combat
and XYZR samples in 48 phases. The 1,129 CSV rows start at 1 and are
contiguous within each recording; 325 show activity. The CSV has no projectile
or IASA flags. The script reports IASA at `2:347` frame 65 and `25:347,348`
frame 117. CSV ends are sample limits.

| Action | DAT | Inclusive static keys: damage by ID from 0 unless specified | Last CSV key (2 / 25) |
| --- | --- | --- | --- |
| 347 / 348 | 301 / 302 | Falcon 52–56: 27,25,23; Ganondorf 70–72: 30,32,34 | 347: 99 / 119; 348: 99 / 113 |
| 349 | 303 | 15–79: 0,0,0; activation 15–34 | 79 / 79 |
| 351 | 305 | 18–79: 0,0,0; activation 18–34 | 74 / 75 |
| 353 / 354 | 307 / 308 | ID 0 at 13–33, grounded-only ID 1 at 13; both 1, element Catch | 64 / 64 |
| 357 | 311 | Falcon 14–16: 15,15; 17–24: 12,12; 25–32: 9,9. Ganondorf 14–34: 15,15 | 39 / 39 |
| 359 | 313 | Falcon IDs 1/2 at 15–17: 15,15; 18–25: 13,13; 26–29: 11,11. Ganondorf 15–29: 14,14 | 29 / 29 |

## Branches and limits

- **Neutral-B** (`ftCa_SpecialN.c:88–110,209–234`): Falcon waits five
  after 52; Ganondorf clears at absolute 73. A 347↔348 switch passes
  `cur_anim_frame = n` (`chara/ftCommon/inlines.h:72–90`). Two evaluations
  from `n−1` reach `n`. `Ft_MF_UpdateCmd` seeks past fighter commands
  through `n`, and the flags omit `Ft_MF_SkipHit`, so the switch clears
  slots before collision (`fighter.c:950–957,1338–1345,2480–2483`,
  `ftaction.c:1393–1424`, `ftcoll.c:3121–3129`). Model one switch at each
  positive key below 100/120 in both directions, starting empty with
  timer `−n−1`. Of 436 hypothetical switches, 16 occur during activity:
  the destination skips its creates and loses the rest of that pulse
  (42 differing keys across trials). Earlier switches still reach the
  creates. Reachability and live carried poses remain unverified.
  Ganondorf 348 lacks CSV keys 114–119, all after the clear.
- **Side-B** (`ftCa_SpecialS.c:61–210`): element 11 (`Inert`) can set
  `unk_gobj`; `OnDetect` requires nonzero `cmd_vars[0]` and an eligible
  fighter or item (`ftcoll.c:1840–1850,1956–1960`, `fighter.c:2939–2943`).
  The reports omit command-variable writes. On disc the opcode 19
  words `0x4c000001` and `0x4c000000` set and reset that variable
  at the hexadecimal DAT byte offsets below
  (`../lb/types.h:667–671`, `ftaction.c:457–476`). The ground script
  waits nine times for two ticks after 15, then to 35; air waits to 30
  and 35. Both turn detection off at 35 without clearing the slots.

  | Search | Falcon set / reset | Ganondorf set / reset |
  | --- | --- | --- |
  | 349 | `3b9c / 3bc8` | `3bc8 / 3bf4` |
  | 351 | `3cf4 / 3d08` | `3d4c / 3d60` |

  In [#72's `boost2.jsonl`][boost], tick 223 dispatches Falcon 349 at
  0 then 1. Collision ticks 223–256 show raw 1–34: empty through 14,
  IDs 0–2 from 15 through 34. Detection on tick 256 replaces startup
  before the late sample. This is the only trace of these 16 pairs.
  It does not witness a whiff at 35. [Commit `4c7620a`][edit] removed
  recorded 349 activity at 35–79 for both and Ganondorf's third slot at
  15–34. Air recordings retain all three through 74/75 and lack the
  last five/four movement rows.
- **Up-B** (`ftCa_SpecialHi.c:50–58,116–218`): at 14 remove ID 1 and
  select air with opcode 25 operand 2, keeping the action. Four relative
  waits of five reach 34; absolute 30 has expired, so clear at 34.
  The grab scan can replace either motion with 355 before ordinary
  collision (`fighter.c:894–905,2577–2618`, `ftcoll.c:1595–1625`).
  The create value 1 does not establish damage.
- **Down-B** (`ftCa_SpecialLw.c:88–193,309–383`): on 357 opcode 14
  (`0x38000008`) disables fighter interaction for ID 2 at 14
  (`ftaction.c:412–425`, `ftcoll.c:1738–1745`). CSV keeps a third slot
  for 19/21 keys. Ground loss keeps 357; wall rebound can replace it
  with 363. On 359 the clear at 34/35 lies beyond animation length 30;
  the end branches to 361 and landing can select 360. No key 30 follows
  from the script in 359.

## Prediction limits

Run `python -B -m unittest test_falcon_clocks`. Synthetic Console packets
check counters only. For punches and kicks, the best assignment of CSV
`(x,y,size)` triples to poses has maximum component error below 0.00003
on all 86 active keys; all 156 adjacent comparisons exceed 0.0006.
Allow an extra kick slot and omit only [Ganondorf's zeroed third X][zero].
Search and catch centers repeat. Ganondorf 354 records reversed X and
`facing_changed` during activity.

The test centers Fox on each selected next pose with recorded displacement
and a stationary grounded attacker. It rejects aerial targets for catch ID 1
and checks that missing 351 rows stay absent. **Separate limitation:**
`in_range` does not model the search gate. From 34, targeting ID 0 at 35
returns 35 with phase selection for all four searches; unfiltered it returns
0 for 349 and 35 for 351. No prediction after 34 is verified as activation.
Likewise a fresh neutral-B pose cannot establish carried slot history.
Neither discrepancy supports shifting the clock.

[native]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[setup]: public-frame-verification.md#reproduce
[boost]: branch-frame-origins.md#grounded-side-b-activation
[edit]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/4c7620a5a0f28ecdefd559536e1821071e115eeb
[zero]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9
