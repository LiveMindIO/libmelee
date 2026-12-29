"""Recruited Squall Hammer on Final Destination, both port orders."""

import hashlib
import json
import unittest
from pathlib import Path

from frame_witness import CounterStream

FIXTURE = Path(__file__).with_name("test_artifacts") / "squall_clocks.jsonl"

# (transfer trial, port, entry) -> airborne keys, sixth and seventh pulse, carried key
ROUTES = {
    (1, 1, 60): (range(32, 46), 35, 42, 0),
    (1, 1, 260): (range(39, 53), 34, 42, 0),
    (1, 2, 60): (range(34, 48), 34, 42, 34),
    (1, 2, 260): (range(41, 55), 34, 41, 41),
    (0, 1, 60): (range(0), 34, 41, 0),
    (0, 1, 220): (range(1, 44), 35, 42, 0),
    (0, 1, 390): (range(8, 70), 35, 42, 0),
    (0, 2, 60): (range(0), 34, 41, 0),
    (0, 2, 220): (range(1, 44), 35, 42, 0),
    (0, 2, 390): (range(31, 63), 35, 42, 0),
}


def recordings():
    return list(map(json.loads, FIXTURE.read_bytes().splitlines()))


class SquallClockTests(unittest.TestCase):
    def test_recruitment_and_nested_public_counters(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "afaaf86cb0e89dfd5c39e4c0edb43e016bbcd10a96aa9ea86742b7cd022fc85c",
        )
        self.assertEqual([tuple(row[:3]) for row in recordings()], list(ROUTES))
        for transfer, port, start, popo, nana in recordings():
            air = ROUTES[transfer, port, start][0]
            presses = [1]
            if transfer:
                presses.append(air.start)
            elif start == 390:
                presses.extend(range(5, 45, 3) if port == 1 else range(31, 44, 3))
            for follower, (previous, rows) in enumerate((popo, nana)):
                with self.subTest(transfer=transfer, port=port, start=start, follower=follower):
                    self.assertEqual(previous, 25 if start == 220 else 14)
                    self.assertEqual(len(rows), 69)
                    self.assertEqual(
                        [key for key, row in enumerate(rows, 1) if row[4]], [p + 6 * follower for p in presses]
                    )
                    stream = CounterStream()
                    for key, (pre, motion, raw, public, _, _) in enumerate(rows, 1):
                        expected = (359 + int(key in air)) if follower else (346 if key in air else 344)
                        self.assertEqual(pre, expected if follower and key == 1 else previous)
                        self.assertEqual((motion, raw, public), (expected, key, key))
                        player = stream.step(10 + follower, motion, raw, air=key in air)
                        self.assertEqual(player.action_frame, public)
                        previous = motion

    def test_both_slot_updates_and_transfer_controls(self) -> None:
        for transfer, port, start, popo, nana in recordings():
            _, sixth, seventh, carry = ROUTES[transfer, port, start]
            pulses = [10, 14, 18, 23, 28, sixth, seventh, 52]
            for follower, (_, rows) in enumerate((popo, nana)):
                expected = {}
                for index, key in enumerate(pulses):
                    damage = 2 + 2 * ((index + follower) % 2)
                    expected[key] = [[slot, 2, damage, damage] for slot in (0, 1)]
                    if key == carry:
                        expected[key + 1] = [[slot, 3, damage, damage] for slot in (0, 1)]
                with self.subTest(transfer=transfer, port=port, start=start, follower=follower):
                    self.assertEqual([row[5] for row in rows], [expected.get(i, []) for i in range(1, 70)])
