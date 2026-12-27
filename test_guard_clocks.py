"""Exercise the public guard clocks against native shield spans on both ports."""

import hashlib
import json
import struct
import unittest
from collections import Counter
from pathlib import Path
from typing import NamedTuple

from frame_witness import CounterStream

FIXTURE = Path(__file__).with_name("test_artifacts") / "guard_clocks.jsonl"


class Span(NamedTuple):
    first: int
    previous: int
    pre: int
    motion: int
    following: int
    animation: int
    tree: int
    rate: float
    raw: list[float]
    hitlag: list[int]


def recordings():
    for fighter, port, trial, spans in map(json.loads, FIXTURE.read_bytes().splitlines()):
        yield fighter, port, trial, [Span(*span) for span in spans]


class GuardClockTests(unittest.TestCase):
    def test_public_shield_counters_and_hitlag(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "33f5cfe26089bf83ae32cc4006c457fd5029d1da53d5055f1a7148a74f272947",
        )
        stream = CounterStream()
        counts = Counter()
        self.assertEqual(
            [r[:3] for r in recordings()],
            [
                (c, p, t)
                for c in (9, 14)
                for p in (1, 2)
                for t in ("hold", "lift", "short", "reflect")
                if (c, t) != (9, "reflect")
            ],
        )
        for fighter, port, trial, spans in recordings():
            for span in spans:
                with self.subTest(fighter=fighter, port=port, trial=trial, first=span.first):
                    motion = span.motion
                    counts[motion] += len(span.raw)
                    for raw, lag in zip(span.raw, span.hitlag, strict=True):
                        player = stream.step(fighter, motion, raw, hitlag=lag)
                        self.assertEqual(player.hitlag_left, lag)
                        self.assertEqual(player.action_frame, int(raw) + (motion in (180, 181, 343)))
                    if motion not in (181, 344):
                        self.assertEqual(span.hitlag, [0] * len(span.raw))
                        self.assertEqual(span.rate, 1)
                    if motion in (180, 343):
                        self.assertEqual(span.animation, 39)
                        self.assertEqual(span.following, 14)
                        self.assertEqual(span.raw, list(range(14 if motion == 180 else 16)))
                    elif motion in (178, 179, 182, 342):
                        self.assertEqual(span.animation, -1)
                        sentinel = -2 if (motion, span.previous) == (182, 178) else -1
                        self.assertEqual(span.raw, [sentinel] * len(span.raw))
                    elif motion in (341, 345):
                        self.assertEqual(span.animation, 37)
                        first = 2 if span.previous == 341 else 1
                        self.assertEqual(span.raw, list(range(first, first + len(span.raw))))
        self.assertEqual(counts.total(), 1822)
        self.assertEqual((counts[180], counts[181], counts[344]), (252, 128, 76))

    def test_common_impact_freezes_before_rate_dependent_skips(self) -> None:
        for fighter, port, trial, spans in recordings():
            if fighter != 9:
                continue
            with self.subTest(port=port, trial=trial):
                self.assertEqual([s.first for s in spans if s.motion == 180], [70, 120, spans[-1].first])
                self.assertEqual(
                    [s.pre for s in spans if s.motion == 180], [179, 179, 180 if trial == "short" else 179]
                )
                self.assertEqual(spans[-1].first, {"hold": 310, "lift": 289, "short": 296}[trial])
                (hit,) = (s for s in spans if s.motion == 181)
                previous = 178 if trial == "short" else 179
                self.assertEqual(hit[:4], (270, previous, previous, 181))
                self.assertEqual(hit.following, 179 if trial == "hold" else 180)
                self.assertEqual((hit.animation, hit.tree), (40, 1))
                self.assertEqual(hit.rate, 1.1709142923355103 if trial == "short" else 1.9052132368087769)
                advances = 17 if trial == "short" else 10
                self.assertEqual(hit.hitlag, [*range(9, 0, -1), *([0] * advances)])
                raw = [0.0] * 9
                for _ in range(advances):
                    raw.append(struct.unpack(">f", struct.pack(">f", raw[-1] + hit.rate))[0])
                self.assertEqual(hit.raw, raw)

    def test_egg_shield_impact_has_no_animation_tree(self) -> None:
        for fighter, port, trial, spans in recordings():
            if fighter != 14:
                continue
            with self.subTest(port=port, trial=trial):
                (hit,) = (s for s in spans if s.motion == 344)
                previous, raw = {"short": (341, 4), "reflect": (345, 6)}.get(trial, (342, 100))
                following = 343 if trial == "short" else 342
                self.assertEqual(hit[:8], (270, previous, previous, 344, following, 40, 0, 1))
                self.assertEqual(hit.hitlag, list(range(9, 0, -1)) + ([0, 0] if trial == "short" else []))
                self.assertEqual(hit.raw, [raw] * 9 + ([5, 6] if trial == "short" else []))
                if following == 342:
                    self.assertEqual(spans[-2][:5], (279, 344, 342, 342, 343))
                release = spans[-1]
                self.assertEqual(release.first, {"hold": 311, "short": 281}.get(trial, 280))
                self.assertEqual([s.first for s in spans if s.motion == 343], [71, 121, release.first])
                self.assertEqual([s.pre for s in spans if s.motion == 343], [343] * 3)
