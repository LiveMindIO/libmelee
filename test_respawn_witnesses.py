"""Check fresh entries, animation restarts and counter skips from finalized Slippi recordings."""

import hashlib
import json
import unittest
from collections import Counter
from itertools import accumulate, pairwise
from pathlib import Path

from frame_witness import CounterStream

FIXTURE = Path(__file__).with_name("test_artifacts") / "respawn_passes.jsonl"
DESCENT = {7: 198, 9: 214, 17: 227, 19: 230}


def observations():
    for line in FIXTURE.read_bytes().splitlines():
        run = json.loads(line)
        for port, spans in enumerate(run["ports"], 1):
            yield run["fighter"], run["delay"], port, spans


def counters(runs: list[list[int]]) -> list[int]:
    return list(accumulate((step for step, count in runs for _ in range(count)), initial=0))


class RespawnWitnessTests(unittest.TestCase):
    def test_fresh_entries_and_variable_wait_restarts(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "d7eb78f90176d71d91c2e86ee5bec33d3e8420dbf6a1db74b4ed3a333db497c6",
        )
        expected = {(f, d, p) for f in DESCENT for d in (24, 67) for p in (1, 2)}
        wraps: Counter[tuple[int, int]] = Counter()
        for fighter, delay, port, spans in observations():
            expected.remove((fighter, delay, port))
            start = DESCENT[fighter] + (delay if port == 2 else 0)
            descent, wait = [s for s in spans if s[2] in (12, 13)]
            self.assertEqual(descent[:3], [start, 0, 12])
            self.assertEqual(counters(descent[4]), list(range(60)))
            self.assertEqual(wait[:3], [start + 60, 12, 13])
            raw = counters(wait[4])
            self.assertEqual(len(raw), 240)
            self.assertIn([start + 300, 13, 29], [s[:3] for s in spans])
            for previous, current in pairwise(raw):
                if current == 0:
                    wraps[fighter, previous] += 1
                else:
                    self.assertEqual(current, previous + 1)
            if fighter == 17 and delay == 67 and port == 2:
                self.assertEqual(raw[523 - wait[0] : 526 - wait[0]], [49, 0, 1])
        self.assertFalse(expected)
        self.assertEqual(wraps, {(7, 73): 9, (7, 89): 3, (17, 59): 12, (17, 49): 1, (19, 129): 4})

    def test_console_against_archived_counters(self) -> None:
        stream = CounterStream()
        changed: Counter[tuple[int, int]] = Counter()
        zeros = total = 0
        for fighter, delay, port, spans in observations():
            for start, _, motion, archived, runs in spans:
                with self.subTest(fighter=fighter, delay=delay, port=port, start=start, motion=motion):
                    for raw in counters(runs):
                        current = stream.step(fighter, motion, raw).action_frame
                        self.assertEqual(current, raw + 1)
                        total += 1
                        if archived + raw != current:
                            self.assertEqual(archived, 0)
                            changed[fighter, motion] += 1
                            zeros += int(raw == 0)
        self.assertEqual((total, sum(changed.values()), zeros), (11304, 5690, 213))
        self.assertEqual(
            changed,
            {
                (7, 13): 960,
                (9, 12): 240,
                (9, 13): 960,
                (9, 29): 704,
                (17, 13): 960,
                (19, 12): 240,
                (19, 14): 506,
                (19, 29): 748,
                (19, 42): 256,
                (19, 323): 116,
            },
        )

    def test_independent_entry_freeze_fall_skips_and_landing(self) -> None:
        for fighter, _, _, spans in observations():
            if fighter not in (9, 19):
                continue
            (entry,) = [s for s in spans if s[2] == 323]
            self.assertEqual(entry[1], 322)
            self.assertEqual(counters(entry[4]), [*range(10), *([10] * 19)])
            falls = {s[1]: counters(s[4]) for s in spans if s[2] == 29}
            self.assertEqual(falls[13][:10], [*range(8), 0, 1])
            if fighter == 9:
                self.assertEqual(falls[20][:6], [0, 1, 3, 5, 7, 1])
                self.assertEqual(falls[42][:6], [0, 1, 3, 5, 7, 1])
            else:
                self.assertEqual([len(counters(s[4])) for s in spans if s[2] == 42], [30, 4, 30])
                self.assertEqual([s[1] for s in spans if s[2] == 14], [42, 42])
