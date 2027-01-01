# Pikachu and Pichu collision clocks

**Count eight pairs for offline prediction checks:** Pikachu
`12:353,354,356,357` (Quick Attack) and `12:361,365`, Pichu `23:361,365`
(Thunder). All eight have native whiffs. Separate finalized Slippi recordings
cover both fighters' Thunder and Skull Bash. Exclude six static release tails
and three CSV-only flights from same-motion phase predictions. The whiffs
show fighter slot timing; they cannot establish intersection, accepted damage
or second-hit behavior.

## Capture and reproduction

Five NTSC-U 1.02 runs (GALE01 revision 2, Pikachu on both ports) yield
**314 records**, one per port per retained tick. Ranges are inclusive. The
private Dolphin DAP harness compared 16 bytes at each probe with the disc
executable. Spectator output and replay saving were off.

| Private trace under `TRACE_ROOT` | P1 ticks | P2 ticks | Records |
| --- | --- | --- | ---: |
| `pika/quick.jsonl` | 151–182 | 160–191 | 64 |
| `pika-ground/ground2.jsonl` | 191–222 | — | 32 |
| `pika/skull2.jsonl` | 164–204 | 173–213 | 82 |
| `pika/thunder.jsonl` | 188–221 | 204–237 | 68 |
| `pika-air/sky.jsonl` | 220–253 | 227–260 | 68 |

From the audit checkout, set `PHASE_ROOT` to the #50 checkout containing
`melee/` with the Thunder and launch projections, or `.` after integration.
For regeneration only, set `TRACE_ROOT` to the private archive directory
containing `pika/`, `pika-ground/` and `pika-air/`.

```sh
PYTHONPATH="$PHASE_ROOT:." python -B -P -m unittest test_pikachu_witnesses
python -B scripts/extract-pikachu-witnesses.py "$TRACE_ROOT" | cmp - test_artifacts/pikachu_passes.jsonl
```

The [extractor](../../scripts/extract-pikachu-witnesses.py) pins each trace
and Dolphin by SHA-256. It checks build, fighters, stop order and `end` then
`reaped` (`sky` had status −9 after `end`). It runs no harness. The
[fixture](../../test_artifacts/pikachu_passes.jsonl) SHA-256 is
`09ca05fddc649dea83429bcaa99f7dea81b6af5f015f790348ac7a004b7615c4`.

`passes` lists collision, apply and late stop numbers. All three agree on
motion, DAT index, animation, script, rate, timer, air flag, position and
slots. Collision against the other port shows zero percent, pending damage
and hitlag. `events` stores `[stop, callback, motion, raw animation, argument]`
for motion changes, creates, damage writes, waits and clears.
`hits` stores `[ID, state, integer damage, effective damage]`; `geom` stores
`[ID, x4, radius, world X, Y, Z]` ([capsule fields][capsule]).

## Paired recordings

The [launch fixture](../../test_artifacts/launch_passes.jsonl) adds six pairs
of independent GALE01 revision 2 runs and one [native-only double
misfire](luigi-clocks.md#green-missile-captures). Each recording repeats
the native run's input schedule. Both ports use the same fighter. P1
starts grounded. P2 jumps before side-B and double jumps for aerial
Thunder. Ticks below are inclusive.

| Native `side-probes/` | Recording `side-post/` | Ticks | Matched | Target | Active |
| --- | --- | --- | ---: | ---: | ---: |
| `skull` (Pichu) | `skull` | 150–218 | 138 | 80 | 72 |
| `pikaskull` | `pikaskull` | 150–218 | 138 | 80 | 72 |
| `thunder` (Pichu) | `thunder` | 150–269 | 240 | 66 | 18 |
| `pikathunder` | `pikathunder` | 150–269 | 240 | 66 | 18 |
| `missile` | `missile` | 150–218 | 138 | 86 | 78 |
| `missilefull2` | `missilefull` | 150–228 | 158 | 88 | 80 |

Each finalized replay supplied 1,048 `POST_FRAME` packets (−123 through 400,
two ports). All **1,052** native late samples matched the recording at
`frame = tick − 123` on fighter, motion, float32 animation bits and percent.
Both adjacent frames missed every time. Collision, apply and late agreed;
the next pre-tick snapshot retained motion, animation, position, air flag,
percent and hitlag. These comparisons align separate runs. Slippi does not
report the native slot state.

The [tests](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_launch_witnesses.py) compare synthetic `Console.step()`
results to the archived parser values throughout those windows. All **466**
target samples (release and flight, or Thunder attack) parsed as raw + 1;
**338** had an active slot. `alignment` lists pre-tick count, late count
and misses at offsets −1, 0, +1. Each port's `spans` holds
`[tick, length, motion, raw, script, parsed, air, slot 0 state, damage, percent]`.
Clocks advance by one within a span. State 0 means no slot. `create` gives
tick, motion, raw and ordered damage writes; `disable` retains tick, motion
and the animation counter at the callback. `dx` is the first flight X delta;
`dy` lists the first ten Thunder Y deltas. `halo` holds [later replay
observations](luigi-clocks.md#halo-wait) outside the paired windows.

Run from the libmelee root. Only regeneration needs `TRACE_ROOT` pointing
to the private archive containing `side-probes/` and `side-post/`.

```sh
python -B -m unittest test_launch_witnesses
python -B scripts/extract-launch-witnesses.py "$TRACE_ROOT" | cmp - test_artifacts/launch_passes.jsonl
```

SHA-256: `800c33d7729d3bd7f676db1dbf4d3ee0704ce58fce8f3af17f96ba8461ac658d`.
The [reducer](../../scripts/extract-launch-witnesses.py) uses the [shared
checks](../../scripts/recording_witness.py) for each directory's `SHA256SUMS`,
capture and runner scripts, profile, build, 42 probe sites and completion.
Native `pikathunder`, `missilefull` and `missilefull2` reached `end` before
teardown status −9. All other runs exited zero.

## Quick Attack

[Startup][quick] advances immediately. P1 went 353→357 and P2 went
356→357 in `quick`; `ground2` took 353→354. Raw and public counters agree
for all four motions.

- **353/356 (DAT 306/309):** empty at 1–12. Absolute wait 13 creates
  ID 0 with damage 3 at 13.
- **354/357 (DAT 307/310):** [both segments][travel] freeze animation and
  script at **14**, speed zero, for five collision passes each. The first
  retains damage 3 without a create. The second seeks to 12, creates at 13
  with damage 2, then advances to 14 before collision. The [extractor][disc]
  already maps local 13 to 14. Keep the single CSV and catalog key 14.
  Catalog damage 2 describes only segment two. Radius matched, but relative
  Y differed from the static pose by over 0.01 on all 30 travel passes.
  [Travel callbacks][transform] rotate and scale bones.
- **355/358:** empty, raw 0–7 → public 1–8. The transition at outgoing
  raw 8 precedes the next collision check. After segment two the end
  motion restarts at public 1.

## Thunder

Each original Pikachu window starts with one empty pass in 360/364. [Bolt activation][bolt]
enters 361/365 (DAT 314/318) at raw 0, public 1. ID 0 has damage 17. The [dispatcher]
subtracts one before the [relative wait][wait] adds 10. The timer starts
at 9; clear precedes collision at raw 9. Across all four windows, the first
nine passes (public **1–9**) matched catalog radius and root-relative XYZ
within 0.00011. Script time advances through 32 while animation wraps
modulo 10. All passes from script 9 onward are empty, including three
returns to public 1. These are fighter slots; bolt reach is separate.

The [recorder] promoted raw 0 to key 1 and [dropped the duplicate][duplicate]
at raw 1. Aerial Y deltas were 0.644, **0.628**, 0.612, 0.596; both
fighters' aerial CSVs omit 0.628. Grounded deltas are zero. Keep CSV key
1, map 2–9 to 3–10 and leave public 2 missing. Historical CSV activity is
**1, 3–9**, inactive at 10; `hitbox_count` reports one pulse. Keep the
catalog at 1–9.

The paired runs include the full wait. Both enter 360 at tick 168 and
364 at 200. [Pichu] waits 22/29 ticks and Pikachu waits 21/28. Each
attack lasts 33 ticks. Script time runs 0–32; animation wraps at 10, 20
and 30 without reactivating. Both aerial traces show the missing 0.628
step at public 2 while the slot is active.

| Fighter | Motion | Create | Clear | End motion starts | Slot damage | Self-damage |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Pichu | 361 | 190 | 199 | 223 | 13 | 3 |
| Pichu | 365 | 229 | 238 | 262 | 13 | 3 |
| Pikachu | 361 | 189 | 198 | 222 | 17 | 0 |
| Pikachu | 365 | 228 | 237 | 261 | 17 | 0 |

## Launch and prediction limits

In `skull2`, [Skull Bash][skull] 347/352 (DAT 299/304) was empty at raw
0–3, public **1–4**. At raw 4 the script created ID 0 with damage 4,
the callback wrote 9, then transferred the slot to 350 (DAT 300) before
collision. Flight stayed active at raw 4–39, public **5–40**. Motion 351
then started empty at public 1. Pikachu has no packaged release rows or phases.

`skull` and `pikaskull` confirm the same transfer for both fighters at
charge 20. At ticks 168/177 (P1/P2) the slot passes from 347/352 to 350
at raw 4 before collision. The writes are 4→7 for Pichu and 4→9 for
Pikachu. Only Pichu gains 1 percent. At ticks 204/213 the disable callback
sees raw 40; collision and the corresponding replay show 351 at raw 0.

Pichu and [Luigi Green Missile](luigi-clocks.md#green-missile-captures)
share launch time across release catalog tails and flight CSV keys:
public **5–40 for Pichu**, **5–44 for Luigi**. Each of these six releases
retains three inactive CSV rows; each flight lacks a local create and
catalog phase. Keep poses with their source motion. Other charge levels
remain unverified.

The [tests](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_pikachu_witnesses.py) feed synthetic counters through
`Console.step()`. With a stationary Fox at the selected pose plus recorded
movement, `in_range` predicts startup 13, travel 14 and Thunder 3–9.
Travel from 13 is a synthetic lookup: no travel collision pass showed 13.
From 14 the query returns zero even while 14 repeats. Thunder from 1 skips
the missing movement and returns 3. Phase-end and distant controls return
zero, as do queries from public 1–4 for all six releases. The predictor stays
in the current motion and cannot determine a segment or wrap from its key.

[capsule]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/types.h#L30-L85
[quick]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPikachu/ftPk_SpecialHi.c#L51-L111
[travel]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPikachu/ftPk_SpecialHi.c#L508-L617
[disc]: public-frame-verification.md#reproduce
[transform]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPikachu/ftPk_SpecialHi.c#L258-L359
[bolt]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPikachu/ftPk_SpecialLw.c#L250-L310
[dispatcher]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1321-L1351
[wait]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L31
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0/melee/framedata.py#L354-L372
[duplicate]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0/melee/framedata.py#L458-L474
[Pichu]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPichu/ftPc_Init.c#L89-L297
[skull]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPikachu/ftPk_SpecialS.c#L257-L438
