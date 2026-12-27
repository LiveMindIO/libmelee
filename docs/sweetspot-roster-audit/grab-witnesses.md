# Ground grab witnesses

All twelve accepted grabs reached pull **before** the later fighter collision pass
on the same tick. That pass showed no enabled slots. The earlier grab scan
recorded 336 misses and twelve positive intersections across the twelve runs.
Use the scan to locate contact and the later pass to read the resulting action.

## Accepted grabs

P1 grabbed a grounded, standing P2 Fox. The run suffix gives P1 kind, dash
flag, P1 approach duration and P2 approach duration. The input log starts at
tick 150. P1 requested Z at 230 and A at 264. All entered grab at 231,
raw 0. Ranges below are inclusive; `slot:hurt` identifies the first positive
P1 catch capsule and P2 hurt capsule. Misses count individual intersection
calls across all scans before that result.

| `catch_…` | Grab → pull | Tick | Scan raw | Misses | Slot:hurt | Pull raw | First public pull | Wait tick |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: |
| `6_0_13_12` Link | 212 → 213 | 241 | 10 | 9 | 1:0 | 10–11 | 11 | 243 |
| `6_0_2_6` Link | 212 → 213 | 244 | 13 | 84 | 0:3 | 13–16 | 14 | 248 |
| `6_1_9_12` Link | 214 → 215 | 242 | 11 | 9 | 1:0 | 11–12 | 12 | 244 |
| `13_0_7_12` Samus | 212 → 213 | 248 | 17 | 0 | 0:0 | 17–18 | 18 | 250 |
| `13_0_2_6` Samus | 212 → 213 | 248 | 17 | 3 | 0:3 | 17–18 | 18 | 250 |
| `13_1_7_12` Samus | 214 → 215 | 248 | 17 | 0 | 0:0 | 17–18 | 18 | 250 |
| `14_0_7_12` Yoshi | 212 → 213 | 248 | 17 | 0 | 1:0 | 44–46 | 45 | 251 |
| `14_0_3_6` Yoshi | 212 → 213 | 250 | 19 | 43 | 1:9 | 40–46 | 41 | 257 |
| `14_0_3_5` Yoshi | 212 → 213 | 251 | 20 | 52 | 1:9 | 38–46 | 39 | 260 |
| `14_0_2_6` Yoshi | 212 → 213 | 252 | 21 | 61 | 1:9 | 36–46 | 37 | 263 |
| `14_0_2_5` Yoshi | 212 → 213 | 253 | 22 | 70 | 1:9 | 34–46 | 35 | 266 |
| `14_1_8_12` Yoshi | 214 → 215 | 241 | 10 | 5 | 1:5 | 10–15 | 11 | 247 |

The [grab scan][scan] filters by element, ground/air mask and grabbability.
For example, Yoshi's enabled slot 0 had mask 2 (air only); the first test
against grounded Fox used slot 1. Each `80007ECC` call paired with its return
at `80078BAC`. A positive return preceded rejection check `80078BC0` returning
zero, candidate `80076808` with the same slot, [acceptance and callbacks][accept]
(`80078754`, `800D9CE8`, `800DAADC`), Fox 14 → 226, then P1's `80078C70` pass.
Fox still had 0% at the late sample.

[Standing and running grabs][entry] start at zero. [Pull][pull] keeps the
same [DAT animation][motions] (242 standing, 243 running). The `motion` stop
reads the outgoing clock; `update_cmd` reads the new pull clock.

- Yoshi standing: raw 17, 19, 20, 21 and 22 advanced at rates 1, 3, 4, 5
  and 6 to 18, 22, 24, 26 and 28 **within** the capture tick. The last
  three crossed the grab clear before changing motion. Pull selected the
  `x12C` entry indexed by the original counter minus 16, not the advanced
  one. The table predicts raw 18 → 42; that contact was not observed.
  Running carried 10 without a seek.
- Link and Samus retracted the article and disabled the grab before changing
  motion. The article completion byte `x14` first read 1 on the last pull
  pass. Link's running pull recreated zero-damage slot 0 at raw 12, tick 243.
  There was no second grab scan.
- Samus spawned the grapple at tick 238, raw 7. Read the high byte of the
  big-endian `mode_counter` word for [fighter `u8 x2240`][counter]. It was
  zero at spawn, below the [alternate-mode threshold of four][mode].
  The grapple's `xDD4 + 0x16` was zero on every pass from spawn through pull
  (238–249). Only Samus has this mode check.

Both [wait entries][wait] (216, DAT 244) and [pummel][pummel] (217, DAT 245)
restart at raw 0, rate 1. In `14_0_2_5`, the input preceded wait entry.
No pummel occurred. Wait wrapped from 29 to 0 on tick 296 without a motion
change. The other eleven pummels began at tick 265. At 274, raw 9
(public 10), slot 0 produced one successful `80076ED8` result. Fox's pending
damage went 0 → 3; the late sample showed 227 → 228 and 3%. The same active
raw 9 repeated through tick 277 as P1's late hitlag fell 4, 3, 2, 1. Tick 278
showed raw 10 with no slot. Wait restarted at 293 for Link and 292 for
Samus and Yoshi. Observation ended after tick 303.

## Separate ground whiff

`ground/whiff_0.jsonl` recorded P1 Link and P2 Samus at ticks 151–197
(standing, raw 0–46) and 260–305 (running, raw 0–45). These are sampled
windows. The older capture lacks grab scans, DAT IDs and mode telemetry.
Neither fighter transitioned to pull during the windows.
For these four recordings, [recorder evidence](branch-frame-origins.md#limits-of-the-first-row-and-iasa)
places the first sample at public 1 except for Link standing, provisionally
at 2. Compare enabled slots only where a sample exists.

| Fighter:motion | Enabled slots at the later pass, raw counters | Extra `FrameData` activity, raw → public |
| --- | --- | --- |
| Link:212 | 0–2 at 10–12; 0 at 13–16 | none |
| Link:214 | 0–1 at 11; 0 at 12–16 | none |
| Samus:212 | 0–1 at 17–19; 0 at 20–35 | slot 0 at 36 → 37 |
| Samus:214 | 0–1 at 17–19; 0 at 20–26 and 29–32 | slot 0 at 27 → 28 |

[Link's article][hook] disabled slot 0 at raw 17 on both paths, before the
script clear at 18. [Samus's article][grapple] did so at standing raw 36,
before the clear at 41. The running gap at 27–28 has no corresponding
all-slot disable stop at 27. Its cause remains unresolved. Preserve both
recording differences when comparing `FrameData` with these passes.

## Reproduce

Run from the libmelee root. The unit tests need only the reduced fixture
and library. Regeneration also requires the private capture directories
and their `SHA256SUMS` files.

```sh
python -m unittest test_grab_witnesses
python scripts/extract-grab-witnesses.py /private/frame-origins-325 | cmp - test_artifacts/grab_passes.jsonl
```

The extractor reads the three additional Yoshi contacts at 19, 20 and 22
from `seeks/`, the other nine from `scan/` and the separate ground whiff
from `ground/`. It checks input digests, GALE01 revision 2, retail
site checks (16 bytes per site), tick continuity, and terminal `end` followed
by `reaped`. The whiff reached `end` at 306 before cleanup reported `-9`.
The accepted logs reached `end` at 304. Capture provenance (SHA-256):

```text
bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46  Dolphin
23aa9b0cc582996be36bc1962087c279849cbf2aa0bd6ed50aa46d310ff1629c  scan/SHA256SUMS
75fd172ab1525363ea9047184a6d8f47ca5c6db29da5fe6a9cb6f35bab189bae  seeks/SHA256SUMS
65066dcc32dbf05f1d89f80896cac7ec8c6c522daba57c7ed491a94774d71934  ground/SHA256SUMS
```

Each JSONL record represents one run. `seq` orders stops within that run.
`passes` group consecutive ticks by motion and DAT; each frame is
`[raw, ...enabled_slots]`. Collision and late clocks and slots must agree.
`scans` retains active scans, `[slot, element, mask]` capsules, ordered
`[return_seq, slot, hurt, result]` tests and the later pass sequence.
`contact.events` records `[event, seq, ...values]` on the acceptance tick.
`changes` records `[seq, tick, outgoing_motion, raw, rate, next_motion, caller]`.

The tests feed native counters through synthetic, in-memory Slippi events
and `Console.step()` to check `int(raw) + 1`. These are native breakpoint
samples; actual Slippi packet timing remains unverified. Packaged grab
activity agrees at the observed active scans, including Yoshi's reviewed
phase IDs. Link and Samus lack verified grab poses. No sampled fighter has
packaged pull, wait or pummel rows. These runs establish neither general
collision geometry nor a fixed pull duration. They do not cover Young Link,
alternate Samus modes, airborne targets, other Yoshi seeks or the full roster.

[scan]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftcoll.c#L1569-L1639
[accept]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L2577-L2617
[entry]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Catch.c#L103-L113
[motions]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftmotionstates.c#L2469-L2534
[pull]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_CatchPull.c#L15-L123
[counter]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftSamus/types.h#L21
[mode]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/it/items/itsamusgrapple.c#L483-L494
[wait]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_CatchWait.c#L15-L42
[pummel]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_CatchAttack.c#L12-L28
[hook]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/it/items/itlinkhookshot.c#L2117-L2154
[grapple]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/it/items/itsamusgrapple.c#L1627-L1660
