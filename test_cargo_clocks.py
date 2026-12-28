"""Replay DK's frozen counters independently of Fox's shoulder animations."""

import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

from frame_witness import CounterStream

FIXTURE = Path(__file__).with_name("test_artifacts") / "cargo_clocks.jsonl"


def recordings():
    return list(map(json.loads, FIXTURE.read_bytes().splitlines()))


class CargoClockTests(unittest.TestCase):
    def test_carrier_and_victim_public_clocks(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "d15ecbcf69871553086e46819d4e8a36d2a39997a11bf59de1e2fb52efd8878a",
        )
        self.assertEqual([game[0] for game in recordings()], [1, 2])
        changed = Counter()
        for port, carrier, victim in recordings():
            for fighter, spans in ((3, carrier), (1, victim)):
                stream = CounterStream()
                frame = 380
                for span in spans:
                    start, _, motion, air, *_, raw, archived = span
                    self.assertEqual(start, frame)
                    shift = (fighter == 3 and motion in (357, 359)) or (
                        fighter == 1 and motion in (227, 266, 267, 268, 270)
                    )
                    if motion == 227:
                        self.assertEqual((fighter, start, raw), (1, 389, [2 - port, 3 - port]))
                    with self.subTest(port=port, fighter=fighter, motion=motion, start=start):
                        actual = [stream.step(fighter, motion, value, air=bool(air)).action_frame for value in raw]
                        self.assertEqual(actual, [value + shift for value in archived])
                    if shift:
                        changed[motion] += len(raw)
                    frame += len(raw)
                self.assertEqual(frame, 827)
        self.assertEqual(changed, {357: 196, 359: 128, 227: 4, 266: 656, 267: 52, 268: 114, 270: 22})

    def test_walk_and_turn_restart_but_wait_depends_on_order(self) -> None:
        stream = CounterStream()
        for port, _, victim in recordings():
            entries = []
            for span in victim:
                start, _, motion = span[:3]
                if motion < 266:
                    continue
                animation, rates, _, raw, archived = span[9:]
                self.assertEqual(animation, motion + 1)
                self.assertEqual(raw, archived)
                if motion == 266:
                    first = int(port == 1 and start in (405, 668))
                    self.assertEqual(raw, [(first + i) % 50 for i in range(len(raw))])
                    continue
                entries.append((start, motion))
                self.assertEqual(rates, [1] * len(raw))
                expected = [i % 35 + 1 if motion == 268 else i + 1 for i in range(len(raw))]
                self.assertEqual([stream.step(1, motion, t).action_frame for t in raw], expected)
            self.assertEqual(entries, [(592, 267), (605, 268), (657, 270), (707, 267), (720, 268)])

    def test_separate_lag_and_native_coverage(self) -> None:
        frozen = Counter()
        native = Counter()
        waits = []
        for _, carrier, victim in recordings():
            for start, pre, motion, air, _, _, _, _, _, animation, rates, lag, raw, _ in carrier:
                if not 356 <= motion <= 359:
                    continue
                frozen[motion] += len(raw)
                native[motion] += len(rates)
                self.assertEqual(animation, motion - 46)
                self.assertEqual(air, motion in (357, 358))
                self.assertEqual(raw, [0] * len(raw))
                self.assertEqual(rates, [0] * min(len(raw), 785 - start))
                self.assertEqual(lag, list(range({356: 3, 359: 15}.get(motion, -1), -1, -1)))
                if motion == 359:
                    self.assertEqual(pre, 358 if start in (457, 565) else 357)
            waits.append([value for span in victim if span[2] == 266 for value in span[12]])
        self.assertEqual(frozen, {356: 16, 357: 196, 358: 168, 359: 128})
        self.assertEqual(native, {356: 16, 357: 112, 358: 168, 359: 128})
        self.assertEqual(sum(a != b for a, b in zip(*waits, strict=True)), 226)
