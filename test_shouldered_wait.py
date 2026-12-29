"""Check victim 266 against archived DK motion and separate mirrored Fox controls."""

import hashlib
import json
import unittest
from collections import Counter
from itertools import pairwise
from pathlib import Path

from frame_witness import CounterStream
from scripts.reduce_shouldered_wait import Wait
from test_cargo_clocks import recordings as cargo_recordings

FIXTURE = Path(__file__).parent / "test_artifacts" / "shouldered_wait.jsonl"


def recordings() -> list[Wait]:
    return [Wait(*json.loads(line)) for line in FIXTURE.read_bytes().splitlines()]


class ShoulderedWaitTests(unittest.TestCase):
    def test_archived_rate_changes_and_preserved_time(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "0576fa55950aa919a71f0bd5254e76ffe54df5d348782b9628bb8106abc6ef9e",
        )
        runs = recordings()
        self.assertEqual(Counter(r.fighter for r in runs), {2: 2, 10: 6, 11: 2, 16: 4, 22: 7})
        self.assertEqual(Counter(len(r.raw) for r in runs), {7: 20, 83: 1})
        self.assertEqual(Counter(b - a for r in runs for a, b in pairwise(r.raw)), {1: 141, 2: 60, -49: 1})
        jump = [351] + [356] * 4 + [358] * 2
        for run in runs:
            self.assertEqual((run.victim_port, run.carrier_port), (1, 2))
            self.assertEqual((run.victim_before, run.carrier_before), (239, 219))
            self.assertEqual((run.victim_after, run.carrier_after), (273, 367))
            if len(run.raw) == 7:
                self.assertEqual(run.motions, jump)
                self.assertIn(run.raw, (list(range(7)), [0, 1, 3, 5, 7, 9, 11]))
            else:
                self.assertEqual((run.fighter, run.start), (22, 1459))
                self.assertEqual(run.motions, jump + [358] * 53 + [359] * 16 + jump)
                self.assertEqual(run.raw, list(range(50)) + list(range(33)))
                self.assertEqual((run.raw[60], run.raw[76]), (10, 26))

    def test_mirrored_fox_fresh_and_advanced_entries(self) -> None:
        entries: dict[tuple[int, int], int] = {}
        for dk_port, carrier, victim in cargo_recordings():
            motions = {span[0]: span[2] for span in carrier}
            for previous, span in pairwise(victim):
                start, _, motion = span[:3]
                if motion != 266:
                    continue
                raw = span[12]
                entries[dk_port, start] = raw[0]
                self.assertEqual(
                    (previous[2], motions[start]),
                    {405: (239, 351), 612: (268, 357), 668: (270, 351), 770: (268, 357)}[start],
                )
                self.assertEqual(raw, [(raw[0] + i) % 50 for i in range(len(raw))])
        self.assertEqual(
            entries,
            {
                (port, start): int(port == 1 and start in (405, 668))
                for port in (1, 2)
                for start in (405, 612, 668, 770)
            },
        )

    def test_public_wait_counters(self) -> None:
        stream = CounterStream()
        samples = [(r.fighter, r.raw) for r in recordings()]
        samples.extend((1, span[12]) for _, _, victim in cargo_recordings() for span in victim if span[2] == 266)
        self.assertEqual(sum(len(raw) for _, raw in samples), 879)
        for index, (fighter, raw) in enumerate(samples):
            with self.subTest(run=index, fighter=fighter):
                actual = [stream.step(fighter, 266, value).action_frame for value in raw]
                self.assertEqual(actual, [int(value) + 1 for value in raw])
