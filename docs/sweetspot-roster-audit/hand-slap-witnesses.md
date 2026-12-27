# DK Hand Slap witnesses

Both loops enabled physical IDs 0–3 on **public loop frames 6–7 and 17–18**.
The GALE01 revision 2 capture is a whiff. P1 DK faced right at
`(-40, 25.0001)`; P2 Fox stood at `(40, 25.0001)`. Neither fighter took
damage or entered hitlag. DK requested down+B at tick 150, released at
153, pressed B again at 175 and released at 177.

| Motion / DAT | Ticks | Raw collision counter | Active ticks |
| --- | --- | --- | --- |
| 383 / 333 startup | 151–163 | 1–13 | None |
| 384 / 334 first loop | 164–190 | 0–26 | 169–170, 180–181 |
| 384 / 334 repeat | 191–217 | 0–26 | 196–197, 207–208 |
| 385 / 335 observed end | 218–223 | 0–5 | None |

[Startup][motion] advances immediately. Each loop enters at zero and waits
until raw 5. Four creates assign 11 damage each. Two one-tick waits lead
to clear and disable at 7. A nine-tick wait starts the second pulse at 16;
clear and disable follow at 18. All four clears preceded empty collision
passes. The outgoing counter reached 27 before both repeat and exit.

Console already adds one to 384 and 385. Synthetic `Console.step()` packets
check that conversion and the unshifted 383 counter. Actual Slippi sampling
time remains unverified. Counting startup as frame 1 puts the first loop's
pulses at 19–20 and 30–31. Use the fresh local counter after every restart.
CSV keys 1–26 map to public 2–27. The first mapping is provisional:
[the recorder](branch-frame-origins.md#limits-of-the-first-row-and-iasa)
could have retained raw 0 instead of raw 1. Public 5, 8,
16 and 19 are inactive. `attack_state` still reports `ATTACKING` across
8–16. The trace establishes neither an interrupt window nor full end timing.

## Placement and target mask

[Floor placement][floor] ran on all 54 loop ticks. On eight active ticks,
the four world-space writes agreed with collision centers to the capture's
five decimal places. Relative X in ID order was approximately −11.8, 0.2,
12.2 and 0; Y was about 2 and Z was 0. Observed radii were 8.99942 and
9.99936. The catalog agrees on radii but puts all bone-0 centers at zero.
The [CSV cleanup][cleanup] replaced a corrupt third-slot X with zero.
Neither source predicts exact live placement on other floors.

The catalog gives angle 84, base knockback 20 then 30, and grounded-only
targets for both pulses. With a synthetic stationary Fox at DK's origin,
`in_range` from public 5 predicts 6 for a grounded target. Changing only
Fox to airborne still gives 6 via the unfiltered CSV; selecting any physical
ID gives 0. These checks cover prediction semantics. The whiff provides
no live target-mask, intersection or accepted-hit evidence.

## Reproduce

Run from the libmelee root with the reviewed packaged offsets. Only
regeneration needs `SLAP_DIR`, the directory containing the original
`slap.jsonl`, `capture.py`, `run.py` and `SHA256SUMS`.

```sh
python -m unittest test_hand_slap_witnesses.HandSlapWitnessTests
python scripts/extract-hand-slap-witnesses.py "$SLAP_DIR" | cmp - test_artifacts/hand_slap_passes.jsonl
```

The extractor verifies the pinned manifest and all three files without
running the harness. It checks the build, 16-byte retail site comparisons,
ordered stops, continuous ticks and `end` at 224 before `reaped` (−9).
Each JSONL row retains one tick. `passes` lists collision, apply and late
stop numbers; all three must agree on motion, DAT, time, position, slots
and geometry. `events` holds `[stop, callback, ...arguments]`, retaining
advances on transition ticks. `place` carries ID and world XYZ. `hits`
holds `[ID, state, damage, radius, X, Y, Z]`; `xy` is DK's position.

SHA-256:

```text
bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46  Dolphin
4fa1da2b45b6c3257a5a3bcbbabd3f61fa33a40a06b4b9f4d1da24b4d4dd120f  SHA256SUMS
06ad9717f223d8f863e1c8db505c3400922dfb36a63e03c72ce05542c7326acc  slap.jsonl
52f0e73b10226836dec81d2c3493d92c9158b0d4dee04024ffad8056877e1725  hand_slap_passes.jsonl
```

[motion]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftDonkey/ftDk_SpecialLw.c#L26-L145
[floor]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftDonkey/ftDk_Init.c#L656-L681
[cleanup]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9
