"""Movement origins, brake transfers and walk controls from archived POSTs."""

import hashlib
import json
import unittest
from collections import Counter
from collections.abc import Iterator
from itertools import pairwise
from pathlib import Path

from frame_witness import CounterStream

FIXTURE = Path(__file__).parent / "test_artifacts" / "pass_movement.jsonl"
WALKS = (16, 17)
ZERO_ORIGINS = (19, 23, 40, 245, 251)


def recordings() -> Iterator[tuple[int, int, float, int, list[float]]]:
    for line in FIXTURE.read_bytes().splitlines():
        fighter, prior, clock, motion, *raw = json.loads(line)
        yield fighter, prior, clock, motion, raw


class PassMovementTests(unittest.TestCase):
    def test_archived_entries_and_advances(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "f4f612c3c11aeb509312e0f8d8283d14a4bd02ac090c3dbfef5fc075010cb281",
        )
        fresh: Counter[int] = Counter()
        switches: Counter[tuple[int, float]] = Counter()
        transfers: Counter[float] = Counter()
        freezes: Counter[int] = Counter()
        wraps: Counter[int] = Counter()
        for _, prior, clock, motion, raw in recordings():
            first = raw[0]
            if motion in WALKS and prior in (15, *WALKS):
                switches[motion, min(first, 2)] += 1
            elif motion == 19 and prior == 23:
                transfers[first - clock] += 1
                if first == clock:
                    self.assertEqual(first, 11)
            else:
                fresh[motion] += 1
                self.assertEqual(first, int(motion in WALKS))
            for a, b in pairwise(raw):
                if a == b:
                    freezes[motion] += 1
                elif b < a:
                    wraps[motion] += 1
        self.assertEqual(fresh, {16: 149, 17: 85, 19: 30, 23: 165, 40: 63, 245: 385, 251: 8})
        self.assertEqual(switches, {(16, 0): 1, (16, 1): 1, (16, 2): 676, (17, 0): 1, (17, 1): 1, (17, 2): 294})
        self.assertEqual(transfers, {1: 75, 0: 16})
        self.assertEqual(freezes, {19: 701, 23: 416})
        self.assertEqual(wraps, {16: 70, 17: 200, 40: 129})

    def test_recorded_public_keys(self) -> None:
        stream = CounterStream()
        samples: Counter[int] = Counter()
        mismatches: Counter[tuple[int, int]] = Counter()
        for fighter, prior, clock, motion, raw in recordings():
            stream.step(fighter, prior, clock)
            samples[motion] += len(raw)
            for value in raw:
                public = stream.step(fighter, motion, value).action_frame
                if public != int(value) + int(motion in ZERO_ORIGINS):
                    mismatches[fighter, motion] += 1
        self.assertEqual(samples, {16: 7193, 17: 6235, 19: 2857, 23: 1890, 40: 10855, 245: 440, 251: 106})
        self.assertEqual(mismatches, {})

    def test_synthetic_roster(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in ZERO_ORIGINS + WALKS:
                with self.subTest(fighter=fighter, motion=motion):
                    if motion == 19:
                        stream.step(fighter, 23, 11)
                    raw = (11, 12, 12, 0, 0.75, 1, 3)
                    public = [stream.step(fighter, motion, value).action_frame for value in raw]
                    self.assertEqual(public, [int(value) + int(motion in ZERO_ORIGINS) for value in raw])
