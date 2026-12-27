# Kirby, DK, Samus and Link collision clocks

`special_passes.jsonl` contains 627 observations, 478 ordered callbacks and
332 enabled slot samples across 101 active observations. Read it offline
with any JSON Lines reader. SHA-256:
`4782805ef26bb39d2da9e237af41e727206b3d3282eb31e51b825efbe609adb6`.

## Reproduce

Only regeneration needs the five archived traces. From the audit checkout,
use Python 3.10+ (standard library only):

```sh
python -B scripts/extract-special-witnesses.py "$EVIDENCE_ROOT/entries" "$EVIDENCE_ROOT/recheck" | cmp - test_artifacts/special_passes.jsonl
```

NTSC-U 1.02 (GALE01 revision 2), Dolphin SHA-256
`bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46`.
Each harness reported comparing 16 bytes at each of 42 probes with the disc
executable. The extractor pins all five trace hashes, verifies the build,
checks both ports from tick 150 through the last complete tick, and requires
the exact `end` and `reaped` records. Status −9 records forced cleanup after
`end`. Tick ranges below are inclusive. Each run used the same fighter on both ports.

| Run | Trace | Kind | Retained port and ticks | End tick / stop / reap |
| --- | --- | ---: | --- | --- |
| `cutter` | `entries/cutter.jsonl` | 4 | P1, P2 150–250 | 251 / 1725 / −9 |
| `punch` | `entries/punch.jsonl` | 3 | P1, P2 150–244 | 245 / 1608 / 0 |
| `screw` | `entries/screw.jsonl` | 13 | P1, P2 150–224 | 225 / 1554 / 0 |
| `punch-delayed` | `recheck/punch.jsonl` | 3 | P2 176–195 | 245 / 1610 / −9 |
| `spin` | `recheck/spin.jsonl` | 6 | P2 160–224 | 225 / 1373 / 0 |

## Format and limits

One object per `run`, `port`, `tick`, grouped in table order, P1 first.
`passes` gives collision, apply and late stop numbers. All three agree on
`motion`, `dat` (animation index), `anim` (raw counter), `script`, `speed`
(animation rate), `timer`, `air`, `xy` (world root, four decimal places),
`input` and `hits`. Subtract adjacent Y values within a window for vertical
movement. `input` is processed `[mask, stick X, stick Y]`; requests appear
one tick later. `hits` lists `[ID, state, base damage, effective damage]`.
`damage` is `[percent, pending damage, hitlag]`, zero throughout both ports.

`events` lists `[stop, callback, motion, raw animation, argument]`. Argument
is the destination for `motion`, wait value for `absolute`/`relative`,
`[ID, base]` for `set_damage`, script counter at entry for `dispatch`, and
null otherwise. `advance` and `dispatch` appear only on ticks with `motion`,
`update_cmd` or an absolute wait at raw zero. Stop numbers can skip. The
fixture covers fighter slots and clocks. It supplies no geometry, contact
priority, projectile, accepted damage or Slippi packet evidence.

## Raw observations

- **Kirby:** P1 Final Cutter 385 runs 1–22; 390 has IDs 0–3 at 8 damage
  on 0–1, then ID 0 at 2 on 24–33. Clear at outgoing 34 precedes grounded
  388 at 0. P2 Stone 396 runs 1–28. Motion 397 freezes at 0 with ID 0 at
  18 for ten ticks, descending 4.5 per tick. Landing 394 disables it at
  tick 221 and stays frozen through 250.
- **DK:** Ground 369 and air 374 run 1–7, then 370 and 375 loop 0–11
  without slots. At tick 221 P2 goes from airborne 375 raw 6 to grounded
  370 raw 7. Delaying B by six ticks preserves the first 374/375 counters
  but changes their entry Y deltas from 1.757/1.057 to 1.157/0.457.
  Neither run shows a released punch.
- **Samus:** IDs 0–3 start at raw 4. Ground-start 353 changes damage
  from 2 to 1 at 6 without clearing; aerial 354 clears and recreates at 6
  with damage 1. Only ID 0 remains on 28–29 and 26–27 respectively.
  Activity overlaps on ticks 164–179. Both enter motion 35 before capture ends.
- **Link:** P2 airborne 357 spans raw 1–64. IDs 0–3 have damage 4/6/6/6
  on 8–13 and 46–50, all 2 on 16–20, 22–27 and 31–37. The last clear is
  at 51. The window ends in 357.

## Compare with the recordings

Run `python -B -m unittest test_special_witnesses` without a disc or
emulator. Tests send the measured raw floats through synthetic Console
packets, not through a second correction applied to parsed data.

For [Cutter and Giant Punch](../hitbox-phases.md#charge-loops-and-cutter)
compare movement on adjacent ticks, not just hitbox occupancy. Cutter's
first grounded-to-air tick has zero rise. Next comes 2.7242, absent from
every CSV row by more than 0.15. The next sixteen positive deltas match
keys 2–17 within 0.00011. In the [pinned extractor][extractor] the first
four create commands at time zero share key 1, but their pose sample
uses animation time **1**. Preserve that sample at public **2**. The
first recorded slot belongs to public **1**. The two sources overlap on
descent at 25–34, including the enabled zero-radius slot on 28–31.

For DK the delayed run matches all seven startup deltas, then the first
loop delta, 0.457. The next delta, 0.357, is absent. The following
0.257, 0.157 and 0.057 match CSV keys 2–4. The stationary ground loop
does not distinguish these alternatives. Neither a wrap nor a repeated
counter is an observation of charge level.

[extractor]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef/melee/disc_framedata.py#L493-L505
