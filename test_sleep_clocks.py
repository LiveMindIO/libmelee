"""Archived Sleep and grounded Bind counters through the offline Console."""

import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

from frame_witness import CounterStream

FIXTURE = Path(__file__).parent / "test_artifacts" / "sleep_clocks.jsonl"


def recordings() -> list[list[int]]:
    return [json.loads(line) for line in FIXTURE.read_bytes().splitlines()]


class SleepClockTests(unittest.TestCase):
    def test_transitions_and_skipped_wait(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "932c89a10a258d4b0039c8705b1a595c17b7f644b36c2c9f2868686c0d499da0",
        )
        rows = recordings()
        starts = {(g, f, p, c): (prior, motion) for g, f, p, c, prior, motion, *_ in rows}
        self.assertEqual(len(starts), 40)
        self.assertEqual(Counter(row[5] for row in rows), {297: 13, 298: 12, 299: 12, 300: 3})
        for game, frame, port, fighter, prior, motion, after, _, *raw in rows:
            with self.subTest(game=game, frame=frame, fighter=fighter):
                self.assertEqual(raw[0], 0)
                if motion == 297:
                    skip = (game, frame, fighter) == (10, 6399, 18)
                    self.assertEqual((len(raw), after), (24, 299) if skip else (30, 298))
                elif motion == 298:
                    self.assertEqual(prior, 297)
                    self.assertEqual(after, 87 if (game, frame) == (5, 3407) else 299)
                if after in (298, 299):
                    self.assertEqual(starts[game, frame + len(raw), port, fighter], (motion, after))

    def test_recorded_wraps_and_hitlag(self) -> None:
        stream = CounterStream()
        samples: Counter[int] = Counter()
        wraps: list[int] = []
        for game, frame, _, fighter, _, motion, _, hitlag, *raw in recordings():
            with self.subTest(game=game, frame=frame, fighter=fighter):
                samples[motion] += len(raw)
                self.assertEqual(hitlag, 3 if motion == 300 else 0)
                expected = list(range(len(raw)))
                if motion == 298 and fighter in (2, 10, 20) and len(raw) > 110:
                    wraps.append(fighter)
                    expected = [tick % 110 for tick in expected]
                elif motion == 300:
                    expected = [max(0, tick - 2) for tick in expected]
                self.assertEqual(raw, expected)
                public = [
                    stream.step(fighter, motion, value, hitlag=max(0, hitlag - tick)).action_frame
                    for tick, value in enumerate(raw)
                ]
                self.assertEqual(public, [value + 1 for value in expected])
        self.assertEqual(wraps, [10, 2, 20])
        self.assertEqual(samples, {297: 384, 298: 1144, 299: 553, 300: 196})

    def test_synthetic_roster(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in range(297, 301):
                with self.subTest(fighter=fighter, motion=motion):
                    self.assertEqual([stream.step(fighter, motion, n).action_frame for n in (0, 1, 7)], [1, 2, 8])
