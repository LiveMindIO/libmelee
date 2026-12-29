# Movement clocks and walk controls

Console exposes `int(raw) + 1` throughout 19, 23, 40, 245 and 251,
including brake reversals, freezes and wraps. Keep `int(raw)` for 16 and
17. Preserve the animation's progress even when the first observed key
exceeds one. These rules leave packaged frame keys unchanged.

## Archived observations

The [capture archive](capture-clocks.md#reproduction) supplies 1,950
contiguous runs, 29,576 POST counters and 51 fighter/motion pairs. A fresh
walk here means entry from outside 15–17. A fresh turn excludes brake
reversals. The last column counts samples missing an increment under
`actiondata.csv` alone.

| Motion | Runs | Samples | Fresh raw 0 | Fresh raw 1 | Missing increment |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 WalkMiddle | 827 | 7,193 | 0 | 149 | 0 |
| 17 WalkFast | 381 | 6,235 | 0 | 85 | 0 |
| 19 TurnRun | 121 | 2,857 | 30 | 0 | 2,856 |
| 23 RunBrake | 165 | 1,890 | 165 | 0 | 1 |
| 40 SquatWait | 63 | 10,855 | 63 | 0 | 10,663 |
| 245 Ottotto | 385 | 440 | 385 | 0 | 1 |
| 251 MissFoot | 8 | 106 | 8 | 0 | 106 |

- Of 651 fresh raw zeros, 603 already incremented. The other 48 were
  TurnRun (DK 18, Nana 5, Samus 2, Mewtwo 4), Peach RunBrake (1), Zelda
  SquatWait (9) and Ottotto (1), and MissFoot (Popo 4, Nana 3, Puff 1).
  Across complete runs, 13,627 samples need the supplement.
- All 91 brake reversals carried time. Relative to the last brake POST,
  75 advanced by one (including 44 from 0 to 1); 16 held at 11.
  Public 12 therefore stays 12 through the latter transition. Within runs,
  TurnRun repeated a raw counter 701 times and RunBrake 416 times.
  SquatWait returned to zero 129 times without a motion change.
- Of 974 walk speed changes, 970 entered at raw 2 or higher, two at 1
  and two at 0. DK went from fast 28.4627 to middle 0; Mewtwo went from
  middle 46.4614 to fast 0. Within walks, 192 positive fractions below
  one also truncate to zero. A blanket increment would shift all 234
  ordinary entries to public 2.

## Native paths

References use doldecomp `d15c9cf`, relative to `src/melee/ft/`.
`ftCo_*.c` below are under `chara/ftCommon/` unless otherwise specified.
`ftmotionstates.c:315–330,348–353,392–397,579–584,2834–2839,2900–2905`
binds the common animations. `fighter.c:1263–1295,1681–1692` and
`ftanim.c:370–386` distinguish initialization from an additional advance.

- `ftCo_TurnRun.c:22–53` takes the current animation time from the brake
  path (`ftCo_RunBrake.c:83–89`) and zero from the fresh path.
  `ftCo_RunBrake.c:36–69` starts at zero and can pause the clock;
  `ftCo_TurnRun.c:60–77` can pause it again.
- `ftCo_SquatWait.c:61–74`, `ftCo_Ottotto.c:51–58` and
  `ftCo_MissFoot.c:17–27` each request zero at rate one.
  `ft_081B.c:1147–1157,1215–1225` selects MissFoot on ledge slip.
- `ftCo_Walk.c:33–52,74–77,106` and `ftwalkcommon.c:86–93,104–132,135–174`
  advance ordinary entry, adjust the rate and rescale the wrapped phase
  when speed changes. POSTs alone lack the animation lengths needed to
  reconstruct each seek. The separate Kirby path in
  `src/melee/ft/ftCo_800C7220.c:50–59` has no archive witness here.

## Reproduction

The [reducer](../../scripts/reduce_pass_movement.py) imports the capture
reducer's corpus digest, checks all 22 sorted sidecars and verifies every
replay against its sidecar. Each [numeric row](../../test_artifacts/pass_movement.jsonl)
is `[fighter, previous motion, previous raw, motion, raw, ...]`. Runs
follow digest order and first POST order. The reducer checks continuity
per port and follower, preserves fractional counters from offset `0x22`
and omits replay and player identifiers.

```sh
python scripts/reduce_pass_movement.py "$RAW_DIR" | cmp - test_artifacts/pass_movement.jsonl
python -m unittest test_pass_movement
```

[PassMovementTests](../../test_pass_movement.py) feeds each predecessor
and run through `CounterStream`, including nested Nana. Synthetic checks
cover all 189 fighter/motion pairs. They test parser behavior; the archive
does not establish reachability for every pair.
