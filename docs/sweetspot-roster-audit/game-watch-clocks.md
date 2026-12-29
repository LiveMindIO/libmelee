# Game & Watch special clocks · 24:353–374

**Keep the existing keys for fresh entries.** All 22 motions first expose
raw 1. Console, parsed CSV and public phases each need zero adjustment.
**Chef can rewind with the pan still enabled.** At the same motion and
counter, a fresh use and an early repeat can have different fighter slots.
No constant shift fixes that distinction. Aerial Chef also lacks 22 tail rows.

## Fresh entries

Inclusive fighter-slot windows at unit rate, without interruption, hitlag
or a Chef repeat. Each row applies independently to both ground and air.
“Empty” gives adjacent inactive counters, excluding missing samples.

| Motion IDs | DAT indices | IDs | Raw = public = CSV = catalog | Empty | Last CSV key | Animation end |
| --- | --- | --- | --- | --- | --- | --- |
| Chef 353 / 354 | 295 / 296 | 0 | 18–21 | 17, 22 | 49 / **27** | 50 |
| Judge 1–4, 6–9: 355–358, 360–363 / 364–367, 369–372 | 297–300, 302–305 / 306–309, 311–314 | 0, 1 | 16–29 | 15, 30 | 49 | 50 |
| Judge 5: 359 / 368 | 301 / 310 | 0, 1 | 16–18, 19–21, 22–24, 25–27 | 15, 28–30 | 49 | 50 |
| Fire 373 / 374 | 315 / 316 | 0 | 1–37 | 38, 39 | 39 | 40 |

Native references below use [doldecomp `d15c9cffe`][native], relative to
`src/melee/ft/` unless specified. Offsets in `PlGw.dat` include its 32-byte
header unless marked data-relative.

- Ground dispatch: `chara/ftCommon/ftCo_Attack100.c:47–57,93–103` and
  `ftCo_SpecialS.c:26–50`. Air: `ftCo_SpecialAir.c:12–57` (also see
  `ftCo_Attack100.c:106–117` for airborne up-B). Follow kind 24 through
  `ftdata.c:277,349,385,457,493,529,601` and [the motion table][init].
  Disc DOL rows `0x803D2568 + 0x20 × (motion − 353)` give DAT index
  `motion − 58` and the corresponding animation, input, physics and map
  callbacks. Shared `Action` names do not identify these moves.
- [Chef][chef] lines 107–126, [Judge][judge] 179–215 and [Fire][fire]
  128–157 all change motion at start 0, speed 1 and call `ftAnim_8006EBA4`
  immediately. `fighter.c:1217–1295,1338–1345` requests animation zero,
  then samples it and dispatches at zero. The first AObj interpretation
  holds the requested time; the additional advance reads 1 and dispatches
  again (`src/sysdolphin/baselib/aobj.c:91–104,121–136`,
  `ftanim.c:370–425,552–570`). Raw zero here is internal to entry.
- For each dispatch, subtract one from the script timer, starting at zero.
  While nonpositive, execute in order. Absolute waits set `target − raw`;
  relative waits **add** their operand. Follow calls, returns, jumps and
  counted loops. Opcode 11 creates, 16 clears all and 19 writes a command
  variable. Read slots after all due commands. See `../lb/lbcommand.c:13–97`
  and `ftaction.c:177–213,289–365,444–476,1321–1351`. None of these
  scripts uses the animation timer or an interrupt command.
- Normal advance precedes animation callback, input, map and accessory
  processing (`fighter.c:894–904,1657–1693,2123–2125,2480–2483,2548–2554`).
  The nonlooping animation stops at its endpoint; the animation callback
  can leave the state on that tick (`aobj.c:162–167`, `ftanim.c:515–537`,
  `../lb/lb_00B0.c:29–38`). This gives nominal samples 1–49 or 1–39.
  The CSV has no IASA flags here. `FrameData.iasa()` falls back to the
  last recorded key. In particular, **354:28–49 are missing**, including
  the hold decision at 35. Neither 27 nor the endpoint establishes a cancel.

## Chef: same key, different slot history

`354` jumps from `0x3894` to `353` at `0x382C`. After waits to 1 and 18,
the script sets variable 0, creates ID 0 on bone 0 at `0x383C` (damage 5),
sets variable 1 at 20, clears at 22 (`0x3880`), then clears variable 1
and sets variable 2 at 35. The marked projectile row at 18 is separate
from the fighter slot.

- [Chef][chef] lines 23–102 consume variable 0 in the accessory callback.
  Under the cap, increment the counter **before** requesting an item.
  Choose among indices 0–4 excluding the two remembered indices, then shift
  history. After `ftGw_Init_OnDeath` seeds `(1,3)`, candidates are `0,2,4`.
  The item roll leaves the motion and pan timing unchanged.
- `ftDataGamewatch + 4` points to special attributes (data offset `0x3778`).
  Floats `+0x18/+0x1C` are **3/5**. With fewer than five attempts, a B
  press (`x668`, `fighter.c:1760–1770`) while variable 1 is set can repeat
  at 20–34. Releasing B disables the automatic repeat; uninterrupted
  holding takes the variable-2 branch at 35 before input. Both loop
  handlers seek to `3 − 1`, immediately advance to **3**, reset the gates
  and rearm item creation without resetting the count ([Chef][chef]
  lines 128–222,255–336). With normal accessory callbacks this permits
  four rewinds. A trigger at `t` adds `t − 3` advancing ticks; five attempts
  span 117–177 nominal ticks through the last 49, excluding freezes and exits.
- At **20 or 21**, the old slot survived the command pass. The loop skips
  motion-change clearing, seeks through the wait at 1 to the wait at 18,
  then advances to 3. There is no intervening disable. Compare a press at
  **22**: the clear has already executed. Thus the command model predicts
  ID 0 at repeated 3–17 only on the early path, assuming no external disable.
  Fresh and late paths have an empty 3–17. At 18 the same group can update
  an existing slot without resetting its hit history (`ftaction.c:306–315`).
  Do not infer another accepted hit, or add 3–17 to the static phase.

## Judge: roll once, preserve the number

[Judge][judge] lines 123–215 exclude the previous two zero-based indices,
accumulate the nine `+0x34` weights (all signed integers **1**), and take
the first cumulative bound greater than `HSD_Randi(7)`. Shift history and
enter `355 + index` or `364 + index`. After the [reset][init] at lines
505–510, `(1,0)` excludes displayed 2 and 1; the first draw can be 3–9.
All 72 distinct ordered histories are reachable in the selection model
(20 for Chef). `src/sysdolphin/baselib/random.c:6–20` scales a 16-bit
draw by integer division. Equal weights do not imply exact uniformity.

Air scripts at `0x3B40 + 8 × index` jump to their ground counterparts.
The common subroutine at `0x389C` sets variable 0 at 1 and variable 1 at
16. The latter requests the sign, plus food for displayed 7. Both fighter
IDs use bone 17. Script damage by number is **2, 4, 6, 8, 3, 12, 14, 4, 32**.
Number 1 separately requests 12 self-damage at `0x3928`. The CSV projectile
marker at 16 cannot distinguish any of these effects.

Number 5 (`0x39F8–0x3A2C`) executes four iterations: create both IDs, wait
three relative frames, clear, then loop. At 19, 22 and 25 the clear and next
creates occur in one dispatch. The fourth clear at 28 leaves no slots.
The common clear at 30 (`0x38F0`) is redundant only here. CSV activity is
continuous through 27; the catalog keeps four phases per ID. A contiguous
range alone loses the recreation boundaries.

## Carry and exit

Chef and Judge map callbacks switch on ground loss or landing with the
current positive counter, rate one, `SkipHit | UpdateCmd` among the flags,
and no additional advance. Judge uses the saved index in both directions;
landing resets the vertical boost latch. See [Chef][chef] lines 238–285,
`chara/ftCommon/inlines.h:72–90` and [Judge][judge] lines 249–365.
At carried `t`, sample `t − 1` then `t`. `fighter.c:950–957,1263–1295`
preserves the slots and seeds timer `−t`. `ftAction_8007349C` executes
control flow and waits while skipping fighter commands by size. Seeking
to a creation cannot manufacture a missing slot. At Judge 5 counter 19
the next relative wait expires at 22. I checked both directions at every
counter 1–49 for each pair (980 seeks), carrying fresh-path slots and
comparing the remaining slot sets, ordered events and variable writes.
All matched. These are conditional seeks, independent of terrain feasibility.

[Fire][fire] sets airborne state on **both** entries (`ftcommon.c:533–545`).
374 jumps from `0x3BB0` to `0x3B88`: ID 0, bone 0, damage 6 is created
at **script time 0** before any wait. It survives to public 1. Variable 0
closes the steering gate at 8; the clear at 38 leaves 38–39 empty.
There is no 373 ↔ 374 carry. After raw 4 the shared map callback can
exit to special landing or, on descent, cliff catch. At animation end
`+0x60 = 40.0` selects special fall. Rescue item behavior is separate.

## Verification

Compared `paired-source.json` with read-only NTSC-U 1.02 extraction
([`d255abe`][extractor]) and an independent timer replay over DAT words.
Read the action table pointer at root `+0x0C`, then the script pointer
at `index × 24 + 12` within it. For all **1,058** positive snapshots
compare slot IDs to `record.frame` and `posed_frame`, including empty
neighbors. All **330** active keys, **52** phases and **578** catalog
samples agree; combat fields and static XYZR reproduce exactly. For CSV,
minimize the maximum absolute X/Y/radius error over slot permutations
at each active key: below `0.000009`. Poses repeat, so geometry alone
cannot discriminate adjacent keys.

Run `python -m unittest test_game_watch_clocks test_hitbox_phases.HitboxPhaseTests.test_game_watch_fresh_special_boundary_predictions`.
This checks synthetic raw counters through `Console.step()`, all 1,036
source rows and parsed keys, source and public phases, predictions at
each fresh phase boundary, and both Chef
rewind outcomes. Neither bundled replay supplies these motions. This is
static and callback evidence; collision acceptance, actual item creation
and live repeat packets remain unverified.

[native]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src
[init]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGameWatch/ftGw_Init.c
[chef]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGameWatch/ftGw_SpecialN.c
[judge]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGameWatch/ftGw_SpecialS.c
[fire]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGameWatch/ftGw_SpecialHi.c
[extractor]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef
