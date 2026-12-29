# Landing attacks: current slots and future keys

**No new positive next-key predictions.** Across seven phases, nine poses
and 94 CSV rows, no pose after public 1 has a movement row at the same key.
[`in_range`](../../melee/framedata.py#L343-L446) starts at the following
integer and skips missing rows. A phase selector changes the geometry and
last key but keeps that movement requirement. Public 0 would manufacture
a predecessor for all four entries.

| Motion | IDs × base damage | Ordinary / L-cancel: enabled keys → first clear | From public 1: selected / plain |
| --- | --- | --- | --- |
| Kirby `4:74` | 0,1 × 2 | 1,2 → 4 / 1 → 4 | 0 / 0 |
| Pikachu `12:72` | 0 × 4 | 1 → 2 / 1 → 3 | 0 / 0 |
| Pikachu `12:74` | 0,1 × 4 | 1,1 → 2 / 1 → 2 | 0 / 2 |
| Game & Watch `24:351` | 0,1 × 3 | No capture | 0 / 0 |

`python -m unittest test_landing_clocks` places a grounded Fox at each
last pose's X with the attacker stationary and facing right. Moving Fox
far away removes the sole positive plain result. Queries preserve sparse
keys. Compare the [paired DAT records](public-frame-verification.md#landing-attack-clocks)
with the [six captured paths](../../test_artifacts/counter_passes.jsonl#L601-L643):

- Kirby's two static poses at 2 give positive forward range from 1.
  [Static reach](../../melee/framedata.py#L326-L333) needs no movement.
  Ordinary landing advances to raw 1.505 with both slots enabled; the
  CSV skips 2. The L-cancel path jumps directly to raw 3.01 with neither
  slot enabled. The same public start permits both outcomes.
- Pikachu down-air's plain 2 comes from two recorded slots. At ordinary
  speed the next pass repeats key 1 (raw 0.7525); at reduced lag it
  advances to 2 (raw 1.505). Both paths have cleared at 2. Neither
  supports treating the CSV hit as a future active key. Pikachu back-air
  and Game & Watch have entry-only poses and CSV activity.
- [Game & Watch 348](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGameWatch/ftGw_AttackAir.c#L455-L487)
  calls the [351 initializer](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGameWatch/ftGw_AttackAir.c#L605-L611)
  with the lag flag set. It uses back-air lag directly and separately
  schedules the turtle callback. The fighter script gives no article
  damage or live rate measurement.

The [loader](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_LandingAir.c#L17-L69)
starts at speed 1 before setting landing speed. The [relative wait](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L24)
leaves 2 for Kirby and 1 for Pikachu on entry. [Subsequent dispatches](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1321-L1351)
consume the new rate. All 34 measured passes agree with those thresholds
and with catalog `(ID, base damage)` at the Console key, including all
eight enabled passes. Comparing one key earlier gives ten disagreements;
one later gives six. `CounterStream` feeds measured floats through synthetic
packets. The [captures](collision-witnesses.md#loop-landing-and-tether-runs)
establish slot activity only. Live post-frame sampling, intersection,
accepted damage and Game & Watch's path remain unverified.
