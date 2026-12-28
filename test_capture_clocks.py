"""Capture clocks from paired archived POST runs, plus roster controls."""

import hashlib
import json
import unittest
from collections import Counter
from itertools import pairwise
from pathlib import Path

from frame_witness import CounterStream

FIXTURE = Path(__file__).parent / "test_artifacts" / "capture_clocks.jsonl"
PULLS = (223, 226)
ZERO_ORIGINS = (218, 224, 225, 227, 228, 229, 230)


def recordings() -> list[list[int]]:
    return [json.loads(line) for line in FIXTURE.read_bytes().splitlines()]


class CaptureClockTests(unittest.TestCase):
    def test_order_and_return_paths(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "8a38b33baa9b1977a758ae3e8c290aff6ea73b4ca70df60a74938a3eeb18222c",
        )
        pulls: Counter[tuple[int, int]] = Counter()
        waits: Counter[tuple[int, int, int]] = Counter()
        cuts: dict[tuple[int, int], tuple[int, int]] = {}
        escapes: dict[tuple[int, int], tuple[int, int]] = {}
        for game, frame, port, _, prior, motion, first, *_rest in recordings():
            with self.subTest(game=game, frame=frame, port=port, motion=motion):
                if motion in PULLS:
                    pulls[motion, first] += 1
                    self.assertEqual(first, 2 if prior in PULLS else 1)
                elif motion in (224, 227):
                    waits[prior, motion, port] += 1
                    self.assertEqual(first, port - 1 if prior in PULLS else 0)
                elif motion == 218:
                    cuts[game, frame] = port, prior
                    self.assertEqual(first, port - 1)
                else:
                    self.assertEqual(first, 0)
                    if motion in (229, 230):
                        escapes[game, frame] = 3 - port, prior
        self.assertEqual(pulls, {(223, 1): 11, (223, 2): 2, (226, 1): 127, (226, 2): 4})
        self.assertEqual(
            waits,
            {
                (223, 224, 1): 7,
                (223, 224, 2): 1,
                (223, 227, 2): 1,
                (226, 227, 1): 80,
                (226, 227, 2): 48,
                (225, 224, 1): 5,
                (228, 227, 1): 64,
                (228, 227, 2): 21,
            },
        )
        self.assertEqual(len(cuts), 55)
        self.assertEqual({k: v[0] for k, v in cuts.items()}, {k: v[0] for k, v in escapes.items()})
        self.assertEqual(Counter(cuts.values()), {(1, 213): 1, (1, 216): 15, (2, 216): 7, (2, 217): 32})
        self.assertEqual((cuts[20, 926], escapes[20, 926]), ((1, 213), (1, 226)))

    def test_public_counters_preserve_rate_wrap_and_restarts(self) -> None:
        stream = CounterStream()
        skips: Counter[int] = Counter()
        repeats: Counter[int] = Counter()
        resets: Counter[tuple[int, int, int]] = Counter()
        samples = 0
        for game, frame, port, fighter, _, motion, *raw in recordings():
            with self.subTest(game=game, frame=frame, port=port, fighter=fighter, motion=motion):
                self.assertIn(motion, PULLS + ZERO_ORIGINS)
                public = [stream.step(fighter, motion, value).action_frame for value in raw]
                self.assertEqual(public, [value + int(motion in ZERO_ORIGINS) for value in raw])
                samples += len(raw)
                for a, b in pairwise(public):
                    if b < a:
                        resets[motion, a, b] += 1
                    elif a == b:
                        repeats[motion] += 1
                    elif b > a + 1:
                        self.assertEqual(b - a, 2)
                        skips[motion] += 1
        self.assertEqual(samples, 7752)
        self.assertEqual(skips, {224: 17, 227: 343})
        self.assertEqual(repeats, {225: 12, 228: 255, 229: 3})
        self.assertEqual(
            resets,
            {(227, 130, 1): 1, (228, 9, 1): 4, **{(228, key, 1): 1 for key in (3, 5, 12, 14, 20)}},
        )

    def test_synthetic_roster_and_carried_clocks(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in ZERO_ORIGINS:
                with self.subTest(fighter=fighter, motion=motion):
                    self.assertEqual(stream.step(fighter, motion, 0).action_frame, 1)
                    self.assertEqual(stream.step(fighter, motion, 1).action_frame, 2)
            for high, low in (PULLS, (224, 227), (225, 228)):
                with self.subTest(fighter=fighter, high=high, low=low):
                    origin = int(high in PULLS)
                    for motion, raw in ((high, origin), (high, 7), (low, 8), (high, 9)):
                        self.assertEqual(stream.step(fighter, motion, raw).action_frame, raw + 1 - origin)
