# Roy Double-Edge Dance and Link Spin Attack frame origins

The pinned [`d255abe` extractor](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef)
and NTSC-U 1.02 disc reproduce all 376 Roy and 136 Link stored pose samples,
matching ID, bone, damage, angle and XYZR. Historical CSV and catalog active
keys agree for all 19 actions. This supports source-key alignment, not
equivalence of CSV and catalog geometry or independent live timing.

## Roy

Openers (`26:349`, `26:358`) advance animation immediately after entering at
start 0/rate 1. The sixteen chained branches enter at start 0/rate 1 without
that extra advance. The `actiondata.csv` `zeroindex` flags are `False` and
`True`, respectively. The generator applies no compatibility offset to these
states. Script create and clear keys agree with the catalog, and the records
contain no animation-timer command. See the [shared entry callbacks][dance]
and [Roy's MotionState table][roy].

| Ground/air IDs | Source active frames | Public active frames |
| --- | --- | --- |
| 349/358 | 6–8 | 6–8 |
| 350/359 | 11–14 | 12–15 |
| 351/360 | 13–15 | 14–16 |
| 352/361 | 12–13, 14–16 | 13–14, 15–17 |
| 353/362 | 10–13 | 11–14 |
| 354/363 | 15, 17, 19, 21 | 16, 18, 20, 22 |
| 355/364 | 19–24 | 20–25 |
| 356/365 | 22–25 | 23–26 |
| 357/366 | 12–14, 18–20, 24–26, 30–32, 36–37 | 13–15, 19–21, 25–27, 31–33, 37–38 |

Re-key parsed CSV data and public phases for the follow-ups; preserve every
original pose, combat value and label. The 13–14 public third-up clean window
agrees with the pinned move table, but the ground/air trajectory difference
remains and no label is implied. Air/ground transitions that carry animation
time, hitlag and actual collision evaluation were not tested live.

## Link

Grounded Spin Attack `6:356` creates IDs 0–3 at script time 8, recreates only
IDs 0–2 at 14, and clears all at 42. The disc, catalog and CSV active windows
agree; ID3 retains the continuous source phase 8–41. The [ground entry][link]
advances animation immediately, `zeroindex` is `False`, and the generator
does not offset the key. Do not apply Roy's chained-state offset here. The
external accounts' transition at 15 or 16 still needs a runtime command and
timer trace; this comparison does not justify shifting keys or truncating ID3.

## Reproduce

Read `ActionTimeline.hitbox_events` from the pinned `DiscFrameData.action_for_state`
for the stated raw IDs. Compare `record.frame(key)` and `posed_frame` to each
stored combat and geometry sample at its original key. Compare active CSV
slots and catalog phases as sets of active keys, never by assigning slot IDs.
The offline phase regression then verifies the public keys and round-trips
each Roy phase to the unchanged source samples without an ISO.

[#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61) remains open
for full public timing agreement. Source equality and `zeroindex` alone
cannot establish an offset.

### Roster triage

Across the 790 catalog actions, 134 are marked zero-indexed by `actiondata.csv`,
643 are marked otherwise, and 13 have no entry. Of those groups, respectively
115, 622 and 11 have identical CSV/catalog active-key sets. Agreement is useful
for prioritizing evidence, but both resources can have the same raw origin.
Independently audit identity mappings and already-offset sources before
changing additional cases. Of 1,592 historical CSV pairs, 21 lack a Console
origin entry. Yoshi `14:342` has only an all-inactive frame `-1` and no DAT
animation. Raw output preserves that sentinel; structured timing emits no
interval and retains `-1` as the unknown action length.

[dance]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMars/ftMs_SpecialS.c
[roy]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftEmblem/ftFe_Init.c
[link]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftLink/ftLk_SpecialHi.c
