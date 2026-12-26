# Frame origins for dance follow-ups, grabs, jabs and Spin Attack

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

## Marth

The same [native code][dance] handles Marth `18:349–366`. The pinned disc
extractor applies no compatibility offset. All 376 pose samples reproduce,
and all 18 CSV and catalog active sets agree. No action uses an animation
timer command. The table above applies except **354/363**: Marth creates at
14 and clears at 18 (source 14–17, public 15–18), not four isolated pulses.
Both openers retain 6–8. Only the 16 chained branches receive `+1`.

An independent [historical capture][capture] uses fighter ID **23** for
Marth, not today's 18. Group active CSV `(x, y, size)` triples by frame,
then minimize maximum absolute component error across slot permutations
against the catalog `(x, y, radius)` triples. All 352 chained samples on 88
active frames agree at source key + 1 (maximum error < 0.000023). None of
the 64 comparisons to an adjacent active pose agrees within 0.001.
Jab 1 and both openers instead agree without shifting. This tests pose
identity without assuming a slot is an engine hitbox ID.

## Grabs and follow-up jabs

The [common grab callback][catch] starts standing and running grab at
zero, rate one, without a further advance. In [common jab code][jab],
compare first jab (lines 114–129, immediate advance) to normal second
and third jabs (185–209, 259–274, no extra advance). The [timer path](timing-conflicts.md#native-timer-branch-check)
and NTSC-U 1.02 DAT commands agree with each **source** window below;
the extractor applies no offset. `actiondata.csv` already shifts the raw
post-frame counter. Only parsed keys and public pose keys need `+1`.

| Internal fighter:action | Source | Public | Independent clock evidence |
| --- | --- | --- | --- |
| Marth `18:212,214` | 6–7, 9–10 | 7–8, 10–11 | `test_game_2.slp` P3 raw zero at 140 and 2808; [old capture][capture] lines 1871 and 1904 already shifted |
| DK `3:212,214` | 7–8, 9–10 | 8–9, 10–11 | P2 raw zero at 1110 and 904; interrupted standing attempt starts at 2980 |
| Fox `1:45`, Falco `22:45` | 2–3 | 3–4 | Old capture lines 2748 and 6734 begin at zero, old IDs 10 and 9 |
| Falcon `2:45` | 4–6 | 5–7 | Old ID 7, line 4523 starts at zero |
| Falcon `2:46` | 5–8, 9–11 | 6–9, 10–12 | Line 4543 starts at zero. Creates at 5, replaces at 9 and clears at 12 |

Falcon's third jab ends at CSV key 11 (public 12). The script clears at
time 12 (public 13); no CSV sample exists there. Match Gentleman labels to
**source** windows. Do not infer a general origin from `70691aa`: only some
actions were normalized then. Marth used ID 23 and DK has no capture in that CSV.

Marth enters 213/215 on replay frames 147/2818 and DK on 1118/914.
[Both carry the grab clock through pull](../hitbox-phases.md#grab-to-pull)
and start a fresh clock in 216. Neither a transition nor subsequent
throw damage directly shows enabled grab capsules. Preserve the historically
edited DK running-grab CSV geometry separately from the catalog.

## Limits of the first row and IASA

All 41 shifted CSV actions first report a parsed sample at **2**, not 1.
Do not synthesize frame 1. The [old recorder][recorder] promoted zero but
tested the new row's flag rather than the remembered origin on later frames.
Raw 0 and 1 could collide at key 1. For Marth 352 the historical horizontal
deltas start `0, 0.365349, 0.912338`; the packaged rows start
`0, 0.912338, 1.183769`. No key shift can recover the missing displacement.
The translated IASA flag is also not proof of interruptibility: Marth jab 2
reports 22, not the [script-derived 27](timing-conflicts.md). Commits
`82bbee5` and `a560b97` edited historical interrupt flags. Neither duration
nor exact movement, hit confirmation or cancel timing follows from the
active-pose comparison.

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
each Marth and Roy phase to the unchanged source samples without an ISO.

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
origin entry. Yoshi GuardHold `14:342` has only an all-inactive frame `-1` and no DAT
animation. Raw output preserves that sentinel; structured timing emits no
interval and retains `-1` as the unknown action length.

[dance]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMars/ftMs_SpecialS.c
[catch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Catch.c#L103-L113
[jab]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Attack1.c#L114-L274
[capture]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/70691aaf9f72db9ed59ddb29358b9af0adaa05d5/melee/framedata.csv#L660
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0/melee/framedata.py#L354
[roy]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftEmblem/ftFe_Init.c
[link]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftLink/ftLk_SpecialHi.c
