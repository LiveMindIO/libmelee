# Capture clocks

Console adds one to the raw animation counter for common actions 218, 224,
225, 227, 228, 229 and 230. Keep 223 and 226 unchanged. The first visible
packet can already be public 2. Keep the same offset through high/low
transfers, freezes, rate changes and wraps. No packaged frame keys change.

## Archived observations

The 22 archived two-port replays contain 586 runs and 7,752 POST samples,
including nested Nana. Counts below group runs by the first observed raw
counter. A run starts when the motion changes between consecutive POSTs.

| Motion | Raw 0 | Raw 1 | Raw 2 |
| --- | ---: | ---: | ---: |
| 218 CatchCut (grabber) | 16 | 39 | 0 |
| 223 CapturePulledHi | 0 | 11 | 2 |
| 224 CaptureWaitHi | 12 | 1 | 0 |
| 225 CaptureDamageHi | 6 | 0 | 0 |
| 226 CapturePulledLw | 0 | 127 | 4 |
| 227 CaptureWaitLw | 165 | 49 | 0 |
| 228 CaptureDamageLw | 99 | 0 | 0 |
| 229 CaptureCut | 19 | 0 | 0 |
| 230 CaptureJump | 36 | 0 | 0 |

- All 138 fresh pulls first showed raw 1. Six high/low switches showed
  raw 2. One 223→227 change crossed orientation while entering wait.
- On pull→wait, P1 victims showed raw 0 in 87 cases; P2 victims showed
  raw 1 in 50. All 90 damage→wait returns showed raw 0, including 21 on P2.
- All 55 releases paired a victim 229/230 with opposite-port 218 on the
  same frame. P1 grabbers showed raw 0; P2 grabbers showed raw 1.
  Replay ordinal 20, frame 926, went directly from 213/226 to 218/229.
- Wait advanced by two 360 times. One 227 wrap went 129→0. Damage repeated
  a counter 267 times; 228 returned to zero nine times within the same
  motion. A 229 run also repeated zero three times.

## Native paths

References use doldecomp `d15c9cf`, relative to `src/melee/ft/chara/ftCommon/`.

- `ftCo_CapturePulled.c:38–70,108–125,218–235,263–275`: fresh pulls request
  zero at rate one and immediately advance. Orientation changes carry time.
- `ftCo_CatchPull.c:104–121` and `ftCo_CatchWait.c:15–31`: the grabber
  changes the victim's wait. `ftCo_CaptureWait.c:51–91,182–189` starts
  wait at zero, rate one. Lines 120–156 and 248–251 handle mash speed and
  escape. Lines 216–226, 258–267 and 292–300 transfer current time.
- `ftCo_Damage.c:696–705,756–763,795–804` permits another damage entry
  during damage. `ftCo_0DC2.c:13–28,51–75,79–90,115–121` starts damage
  at zero, rate one, carries orientation changes and restarts wait on expiry.
- `ftCo_CatchCut.c:9–22`, `ftCo_CaptureCut.c:27–39` and
  `ftCo_CaptureJump.c:16–27` start release at zero, rate one. 230 is the
  victim's jump escape despite the legacy `GRAB_JUMP` description.
  `ftCo_CatchPull.c:173–194` permits early separation;
  `ftCo_Thrown.c:80–88` also invokes victim release.

`src/melee/ft/fighter.c:1681–1692` advances animation before calling the
fighter's animation callback. A callback can change another fighter before
that fighter advances. This explains the observed order split. Port number
alone cannot determine the offset. The archive does not establish scheduling
for every mode, distinguish every cause of a same-motion reset, or exercise
every fighter. Tests use synthetic controls for all 27 IDs and both directions
of the wait and damage transfers. `CounterStream` replays individual counters
on a synthetic port; the paired order checks use the archived port fields.

## Reproduction

Use the same local directory of `.slp` and `.sha256` pairs as
`scripts/reduce_platform_drop.py`. `scripts/reduce_capture_clocks.py`
checks each replay against its sidecar and pins the SHA-256 of the sorted,
concatenated hexadecimal sidecars to
`050d6cfb06d102fbea34fe1644f4e55724472eea8b8a26187cb2e59f69270503`.
Each JSONL line contains `[digest-order ordinal, start frame, port, fighter,
previous motion, motion, raw counter, ...]`. Ordinals start at zero; ports
start at one. Fighter 11 identifies the follower. The reducer checks integer
POST counters at byte offset `0x22` before conversion.

```sh
python scripts/reduce_capture_clocks.py "$RAW_DIR" | cmp - test_artifacts/capture_clocks.jsonl
python -m unittest test_capture_clocks
```
