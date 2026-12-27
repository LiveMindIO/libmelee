# Ness `8:365` — airborne PK Thunder 2 (#72)

**Keep Console `raw + 1` and the catalog keys. Project only the CSV:**
retain key 1, leave public 2 absent, map source 2–69 to public 3–70.
`CSV_PROMOTED_STARTS` and `CSV_FRAME_OFFSETS` apply the correction once.
Raw queries and labels retain their source keys.

| Body ID 0, bone 0 | Fresh raw | Public / catalog | CSV source | Parsed recording |
| --- | --- | --- | --- | --- |
| `0:0:1` sweet, 25%, radius 5.6637 | 0–8 | 1–9 | 1–8 | 1, 3–9 |
| `0:0:2` sour, 20%, radius 3.906 | 9–35 | 10–36 | 9–35 | 10–36 |
| First clear | 36 | 37 | 36 | 37 |

Both phases hit ground and air, angle 361, element 2, group 0. Replacement
does not prove a second hit. No projectile or IASA flag occurs. Total and
fallback IASA are the last parsed key (70), not an observed interrupt.
`get_raw_framedata_csv` returns 69 rows, slot 1 only through key 35.
`get_framedata` splits the active ranges at the gap.

## Independent clocks

- **Entry.** Paths relative to doldecomp `d15c9cffe939611627b3a7a77a446705d2998f5f`
  `src/melee/ft`. `chara/ftNess/ftNs_Init.c:245–299` binds 361/365.
  `ftNs_SpecialHi.c:522–550,591–640,735–736,904–930` launches at 0,
  speed 1, with no extra animation advance. First evaluation samples 0
  (`fighter.c:1217–1345`, `ftanim.c:370–425,552–570`,
  `../../sysdolphin/baselib/aobj.c:91–135`). `actiondata.csv:2594`
  already flags 365. Synthetic `CounterStream` verifies parsing.
- **Wait replay.** NTSC-U 1.02, extractor `d255abe`, DAT 316, length 70.
  `scripts/audit-disc-frame-origins.py:48–94` with `first_raw=0` reproduced
  both windows. Entry subtracts 1 from timer 0 before create at `0x3a10`.
  Five relative waits of 2 expire at raw 1, 3, 5, 7, 9. Replace at `0x3a64`
  and set `cmd_vars[0]=1` at `0x3a78`. Nine waits of 3 reach raw 36;
  absolute 32 is overdue, so clear `0x3aa0` runs immediately. See
  `ftaction.c:177–192,289–350,444–476,1321–1350`, `../lb/lbcommand.c:19–54`.
  The extractor's event times 0/10/37 are separate from native counters.
  `disc.json` matched; all 36 posed samples and combat fields matched the
  catalog. `paired-source.json` confirms zero catalog shift.
- **Recorder.** `c981b48022796b058cb1ca495f057aa20f33c7f6` introduced
  `8,365,True` and all 69 rows (all 24 retained columns match).
  `melee/framedata.py:705–750,817–820,836–837` promoted zero but checked
  the new row's flag on later ticks. First observation wins at duplicate
  key 1. Air X was suppressed and negative Y clipped. Session inputs are unknown.
- **Movement check.** `ftDataNess + 4` points to data offset `0x3644`;
  `+0x54,+0x5c,+0x50` give speed 3.6, brake 0.072, fall increment 0.017.
  Physics runs on entry and rotates joint 0 (`fighter.c:1681–1692,2163–2165`,
  `ftNs_SpecialHi.c:420–432,1248–1303`). The first rotated center
  `(-3.47081,0.55809784)` gives upward fraction `s=|x|/hypot(x,y)≈0.98731748`.
  Through the first clipped fall, expected rise at raw `t` is
  `max(0,(3.6−0.072(t+1))s−0.017 max(0,t−8))`. All 41 positive deltas
  uniquely match raw 0 and 2–41 (max error <0.000003); key 1→2 drops
  0.1421738 vs 0.0710869 for 2→3. The zero tail cannot identify individual
  ticks independently. Static centers `(0,3.5154)` omit launch rotation.

## Prediction limits

`NessClockTests.test_selected_next_keys_with_recorded_movement` probes 34
keys (3–36) for both target states with ±0.001 edge, opposite phase and
distant controls. Only an artificial predecessor tests key 1. The edge
uses the original CSV rise, independent of the parsed lookup. At `bd02104`
each next key used the following tick's smaller rise, so all 34 outside
probes still returned contact. They now return zero. From public 1,
prediction skips to 3. From 35 both selected and unfiltered queries
return 36 for the centered target; previously only selection did.

Ground 361 (DAT 312) shares the waits and fresh origin but lacks a historical
flag, CSV and catalog. Console adds one for this motion as well.
Ground loss / landing can carry `cur_anim_frame`
and the slot via `SkipHit | UpdateCmd`, skipping already-due commands
(`ftNs_SpecialHi.c:42–46,1367–1413,1573–1610`, `fighter.c:950–957,1338–1345`,
`ftaction.c:1393–1424`). Walls or ledges can interrupt. Neither bundled
replay contains 361/365 for Ness. No live collision, priority, carried
trajectory or post-frame sampling point was verified.
