# Peach: Bomber and Parasol clocks

**Add one to the Console counter and catalog keys for `9:360` only.**
Keep all four CSV timelines. The Bomber recording has a distinct opening
sample at public 1. Leave that key absent from the static phase.

| Motion | DAT | First raw | CSV keys (enabled slots) | Catalog → public poses | Max error below |
| --- | ---: | ---: | --- | --- | ---: |
| 360 jump | 304 | 0 | 1–25 (1–10) | 1–9 → 2–10 | 0.0000011 |
| 361 ground rise | 308 | 1 | 1–40 (6–29) | 6–29 unchanged | 0.0000063 |
| 363 air rise | 310 | 1 | 1–40 (6–29) | 6–29 unchanged | 0.000011 |
| 369 open | 316 | 1 | 1–15 (10–15) | 10–15 unchanged | 0.000076 |

## Entry and script evidence

Paths refer to [NTSC 1.02 `src/melee/ft`][native]. `chara/ftPeach/ftPe_Init.c:177–284,342–362`
selects the callbacks. Start 0, rate 1 evaluates at 0; an extra
`ftAnim_8006EBA4` advances to 1 (`fighter.c:1217–1345,1681–1692`,
`ftanim.c:376–425,552–570`, `src/sysdolphin/baselib/aobj.c:91–135`).
At each dispatch subtract the rate, then process due commands in order.
Absolute waits set target minus raw; relative waits add (`ftaction.c:1321–1352`,
`../lb/lbcommand.c:19–31`). All four DAT records have zero extractor
offset and no animation loop, timer, frame guard or script loop flags. The
[extractor][extract] samples integer animation time starting at 1.

- **360:** `ftPe_SpecialS.c:54–141,162–279` allows 354↔357 startup
  changes at current time (`ftCommon/inlines.h:72–90`). Either startup can
  skip the jump. Both jump paths enter 360 fresh without the extra advance.
  DAT byte 15336 creates ID 0 on bone 4 immediately; absolute waits 4, 10,
  25, with clear at 10 (15380). Raw 0–9 gives public 1–10. Element 11
  detects contact for zero damage (`ftcoll.c:1840–1850,1882–1963`,
  `fighter.c:2939–2942`). Landing, wall, detection or expiry can end the
  jump; `it_802BD158` creates the separate explosion on eligible exits
  (`ftPe_SpecialS.c:336–397`).
- **361/363:** `ftPe_SpecialHi.c:175–310` advances both entries.
  Ground rise can become airborne within 361; these callbacks do not carry
  the counter into 363. Absolute waits 3, 4, 6, 10: IDs 0/1 on bones
  87/109 deal base 5 at 6–9. At 10 clear and recreate on 4/109 for 1.
  Two sets of five relative waits of 2 give simultaneous clear/recreate
  through 28 and final clear at 30 (15692). The 363 projectile marker
  makes `first_hitbox_frame` 2; both fighter slots first appear at 6.
  The recorder flagged a projectile count increase from zero without
  identifying the object.
- **369:** On rise expiry Peach stores `FallSpecial` as the previous
  motion. Direct open and eligible reopen both start fresh and advance,
  with blend arguments 10 and 0 respectively. Peach needs `parasol_gobj_0`
  for 369 (`ftCommon/ftCo_ItemParasolOpen.c:27–134`, `inlines.h:56–65`).
  Absolute waits 6, 10; ID 0 on bone 109 deals base 3 from 10 (30992).
  No script clear at 15. With that parasol and previous `FallSpecial`,
  expiry starts 370 at raw 0 with `SkipHit`, bypassing the usual slot
  reset (`ftCo_ItemParasolFallSpecial.c:21–55`, `fighter.c:950–957`).
  DAT 317 loops without a create; 370 has CSV slots and no catalog phase.
  Closing into special fall and reopening resets the open clock
  (`ftCo_FallSpecial.c:24–41,79–81`). Other previous motions take the
  common fall branch. Do not extend 369 predictions into fall.

## Recorded movement and precision

Peach was fighter 4. The [earlier recording][early] flagged 360 `True`
and had 24 rows. The [later recording][later] flagged it `False`, kept
the opener and captured the missing second sample. Earlier 2–24 match
later 3–25 in shared fields except the key and one X difference below
0.000001. The [reader][reader]
adjusted known zero starts before the [recorder][recorder] checked for
zero and discarded duplicate keys. All 120 later rows match today's
fields apart from fighter ID. No additional CSV shift or gap applies.

Ground entry adds 3.5 × scale to Y. Recorded 360 rises are 3.92, 0.34,
0.26, 0.18, 0.10, 0.02 within 0.0000003, then zero. Both Up-B rises
are positive at 8–33; air matches 0.95 × ground within 0.000002
(`ftPe_SpecialHi.c:265–279` scales aerial velocity). All X and opening
parasol Y deltas are zero. The recorder omits ordinary airborne X and
clips negative Y. These rows cannot reconstruct drift or descent.

`python -m unittest test_peach_clocks` compares unordered X/Y/radius
sets by smallest maximum component error. All 63 overlapping keys meet
the bounds above. Each of 118 directed neighbor comparisons exceeds
0.063; CSV 360 key 1 differs from every static pose by over 0.058.
The test probes 111 selected next poses across 46 phases, plus plain
lookup and boundary controls. Synthetic packets and fixed targets check
parsing and prediction only. Neither paired replay witnesses these
transitions. Live sampling, blending, movement, slot persistence, collision
and accepted damage remain unverified.

[native]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[extract]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef/melee/disc_framedata.py#L623-L648
[early]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0/melee/framedata.csv#L11409-L11472
[later]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/5ac03ac1384d45bcde2b8ca977585be28a2defdc/melee/framedata.csv#L13658-L14023
[reader]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/5ac03ac1384d45bcde2b8ca977585be28a2defdc/melee/gamestate.py#L43-L154
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/5ac03ac1384d45bcde2b8ca977585be28a2defdc/melee/framedata.py#L430-L559
