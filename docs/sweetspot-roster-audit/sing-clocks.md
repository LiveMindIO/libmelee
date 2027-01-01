# Jigglypuff: left-facing Sing (15:365/366)

**Keep both clocks unchanged.** Neither motion has an `actiondata.csv` entry.
The [native entries][sing] (42–69) select 365 on ground or 366 in air for
facing −1. Right-facing 367/368 are separate. Both start at 0, rate 1,
then call `ftAnim_8006EBA4` once, reaching raw **1**. Floor loss and
landing (115–165) carry `cur_anim_frame` with `0x0C4C508A` (`SkipHit`,
`UpdateCmd`): preserve slots and seek past due fighter commands without
replaying them. See the [shared clock mechanics][clock] and
`ft/chara/ftPurin/ftPr_Init.c:301–343` at the same pin.

The [paired NTSC-U 1.02 report][report] (`contexts["15:365"]` and
`["15:366"]`, DAT 319/320) gives identical commands and zero offsets.
Absolute waits 18, 28 precede the ID 0 create at `0x3df4`. Then +8,
absolute 69, +8, absolute 113 resize it; +5 and +8 reach the clear at
126 (`0x3e48`). The small radii remain enabled. Bone 5, damage 0,
element 6 and the grounded-only target mask span all five phases.

| Phase | Inclusive keys | Size operand | Ground / air positive probes |
| --- | --- | ---: | ---: |
| `0:5:1` | 28–35 | 2800 | 8 / 8 |
| `0:5:2` | 36–68 | 200 | 33 / 33 |
| `0:5:3` | 69–76 | 2800 | 8 / 8 |
| `0:5:4` | 77–112 | 200 | 36 / 21 |
| `0:5:5` | 113–125 | 3300 | 13 / 0 |

`framedata.csv` has contiguous ground keys 1–179 and air keys 1–97.
Only slot 1 is active, from 28 through 125 or 97 respectively. Across
all **168** recorded active keys, radius agrees with the pose within
`1e-9` and Y within `1e-5`; adjacent pose Y differs by more than `0.0015`.
X differs even after mirroring (ground key 43: CSV −2.639, pose +2.544).
The [native scale][scale] is `0.003906f × operand` (326, 398–404).

Run `python -B -m unittest test_sing_clocks`. [Synthetic packets][tests]
exercise both switches and repeated counters. From each raw key minus one,
phase-selected `in_range` returns the next key for a nearby grounded target
**98 / 70** times. Air keys 98–125 lack movement rows: all 28 lookups
return zero without inserting rows. The recording ends during phase four;
it supplies no clear. Airborne targets fail the phase mask for both motions.
These checks establish offline lookup behavior only. Live sampling, carry
geometry, stage-specific effects (27–40, 71–99) and sleep remain unverified.

[sing]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPurin/ftPr_SpecialHi.c
[clock]: zelda-clocks.md#clock-and-evidence
[report]: public-frame-verification.md#reproduce
[scale]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L324-L405
[tests]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_sing_clocks.py
