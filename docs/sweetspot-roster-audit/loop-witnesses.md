# Inhale and Chain: repeated counters in native whiffs

`test_artifacts/loop_passes.jsonl` retains 318 fighter observations, 198
callbacks and 338 enabled slot samples across 163 active observations.
SHA-256: `cb19a376f878e6e39c07b53fa44b7f375cc587d9514fcb585147ba16dbac56dd`.
Run `python -B -m unittest test_loop_witnesses` offline. `CounterStream`
feeds measured animation counters through synthetic Console packets. The
captures do not establish Slippi sampling time, article damage or contact.

## Reproduce

Only regeneration needs the archived `loops/` directory. From the audit
checkout, with Python 3.10+:

```sh
python -B scripts/extract-loop-witnesses.py "$EVIDENCE_ROOT/loops" | cmp - test_artifacts/loop_passes.jsonl
```

The reducer pins `SHA256SUMS`, verifies both harness files and all three
traces, and never executes the harness. Each trace reports read-only GALE01
revision 2, 42 disc checks of 16 bytes each and Dolphin SHA-256
`bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46`.
All runs recorded `end` before forced cleanup (`reaped` −9).

| Trace | P1 / P2 kind | Retained ticks (inclusive) | End tick / stop |
| --- | --- | --- | --- |
| `inhale.jsonl` | 4 / 4 | P1 then P2, 150–260 | 261 / 3333 |
| `chain.jsonl` | 4 / 7 | P2, 150–192 | 193 / 1067 |
| `airchain.jsonl` | 4 / 7 | P2, 150–202 | 203 / 1258 |

The reducer checks both ports on every complete tick, including processed
inputs one tick after requests, opposing snapshots and the next tick's
opening state. `passes` lists collision, apply and late stop numbers.
All agree on motion, animation index (`dat`), raw counter (`anim`), script
counter, speed, timer, airborne flag, position, inputs, slots and geometry.
`damage` is `[percent, pending, hitlag]`, zero throughout. Each `hits` entry
is `[ID, state, base damage, radius, world Y minus root Y]`; effective damage
equals base. Radius and relative Y round to seven decimals after subtraction.
Each ID in `misses` accounts for five negative grab tests against hurt IDs
0–4. All 650 tests came from Inhale. Enabled slots can go untested.

`events` entries are `[stop, callback, motion, raw counter, argument]`.
Arguments give the next motion, wait length, `[index, base]` for `set_damage`,
or null. Kirby's `[5,5]` writes fall outside fighter slots 0–3. On motion
changes, absolute waits and raw 0 or 25, advance/dispatch also retain their
incoming script counter. At raw 25, position and grab processing list the
enabled IDs at callback entry. Stop numbers can skip.

## Kirby Inhale

353 and 371 reach collision at raw 1–19, with ID 0 on 17–19. P1 enters
354 at tick 170 with IDs 0 and 1. P2 enters 372 at 191 with ID 1 alone.
Animation and script wrap 17→0 every 18 ticks, independently of the 12-tick
relative wait. Wraps at 188/206/224 and 209/227/245 leave slots in state 3.
At 230 P2 lands in 354 at raw 3. The command update retains ID 1 and its
air radius 5.4684 through tick 246, including the wrap. Fresh ground ID 1
has radius 4.2966. Both release into empty 355 at raw 0 (234 and 247).

Compare all 184 loop slot heights with the original `framedata.csv` and
`hitbox_catalog.json` keys. CSV key 1 matches raw 0; keys 2–17 match raw
2–17. Static keys 1–17 match raw 1–17. Each source matches 172 samples
within 0.00001. Every other key for that motion and ID differs by more than
0.00005, including every CSV key at raw 1 and every static key at raw 0.
The shared height alone cannot identify which slots survived landing.

## Sheik Chain

349 and 352 start at raw 1 and enable IDs 0–3 at 22 (base 3/3/3/5).
Both spend nine ticks at raw 25 with speed 1. Ground retains slots on
175–182, then disables at 183; air retains them on 185–191, then disables
at 192 and stays empty at 193. Disable falls between position and grab
processing. ID 3 has one ground height and seven distinct air heights at 25.

Ground 350 has all four slots on raw 0–1 and 4–8, empty on 2–3. Air 353
has all four on 0–4, then 354 on 0–1. Landing at tick 201 carries the
counter into 351 at 2, still active at 3. Both captures end with slots
enabled. These windows cannot determine the final active tick.
