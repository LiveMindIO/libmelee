"""Verify all observed action 244 entries, including immediate aerial exits."""

import json
import unittest
from collections import Counter
from pathlib import Path

from frame_witness import CounterStream
from melee import Action

FIXTURE = Path(__file__).parent / "test_artifacts" / "platform_drop_clocks.jsonl"


class PlatformDropClocks(unittest.TestCase):
    def test_observed_entries(self) -> None:
        outcomes: Counter[tuple[int, int]] = Counter()
        stream = CounterStream()
        for line in FIXTURE.read_text().splitlines():
            count, fighter, prior, entry, following = json.loads(line)
            with self.subTest(fighter=fighter, following=following):
                self.assertEqual(prior, [39, 39, 3.0, 0])
                self.assertEqual(entry, [39, Action.PLATFORM_DROP.value, 0.0, 1])
                next_motion = following[1]
                self.assertEqual(following, [244, next_motion, 1.0, 1])
                self.assertIn(next_motion, (Action.PLATFORM_DROP.value, Action.DAIR.value))
                self.assertIs(type(count), int)
                self.assertGreater(count, 0)
                outcomes[fighter, next_motion] += count
                for _ in range(count):
                    expected_next = 2 if next_motion == Action.PLATFORM_DROP.value else 1
                    for observation, expected in ((prior, 3), (entry, 1), (following, expected_next)):
                        _, motion, raw, air = observation
                        player = stream.step(fighter, motion, raw, air=bool(air))
                        self.assertEqual(player.action_frame, expected)
        self.assertEqual(outcomes, {(2, 69): 6, (2, 244): 4, (3, 244): 3, (9, 69): 1, (20, 244): 20})
