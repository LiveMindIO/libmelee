"""Check grounded sword dance entry clocks and movement against the original CSV."""

import csv
import hashlib
import json
import unittest
from importlib.resources import files
from itertools import pairwise, product
from pathlib import Path

from frame_witness import CounterStream

FIXTURE = Path(__file__).with_name("test_artifacts") / "dance_entries.jsonl"
FIGHTERS = (18, 26)
MOTIONS = range(352, 358)


class DanceWitnessTests(unittest.TestCase):
    def test_entry_counters_in_both_directions(self) -> None:
        data = FIXTURE.read_bytes()
        self.assertEqual(
            hashlib.sha256(data).hexdigest(),
            "93369aa400ab4ccea4a06752584daea186643e54c70e53100e92db6e0f1f3ad5",
        )
        entries = list(map(json.loads, data.splitlines()))
        self.assertCountEqual(
            [(r["fighter"], r["motion"], r["facing"]) for r in entries],
            product(FIGHTERS, MOTIONS, (-1, 1)),
        )
        stream = CounterStream()
        for row in entries:
            fighter, motion = row["fighter"], row["motion"]
            with self.subTest(fighter=fighter, motion=motion, facing=row["facing"]):
                self.assertEqual(row["frame"], 67 if motion < 355 else 95)
                self.assertEqual(row["before"], [351, 23, 24] if motion < 355 else [motion - 3, 27, 28])
                prior, raw, parsed = row["before"]
                self.assertEqual(stream.step(fighter, prior, raw).action_frame, parsed)
                self.assertEqual(row["raw"], list(range(6)))
                self.assertEqual(row["parsed"], list(range(1, 7)))
                current = [stream.step(fighter, motion, n).action_frame for n in row["raw"]]
                self.assertEqual(current, row["parsed"])

    def test_facing_relative_displacement_against_csv(self) -> None:
        movement: dict[tuple[int, int], dict[int, float]] = {pair: {} for pair in product(FIGHTERS, MOTIONS)}
        with files("melee").joinpath("framedata.csv").open(encoding="utf-8") as source:
            for sample in csv.DictReader(source):
                pair = int(sample["character"]), int(sample["action"])
                if pair in movement:
                    key = int(sample["frame"])
                    self.assertNotIn(key, movement[pair])
                    movement[pair][key] = float(sample["locomotion_x"])
        for row in map(json.loads, FIXTURE.read_bytes().splitlines()):
            fighter, motion, facing = row["fighter"], row["motion"], row["facing"]
            with self.subTest(fighter=fighter, motion=motion, facing=facing):
                recorded = movement[fighter, motion]
                dx = [facing * (b - a) for a, b in pairwise(row["x"])]
                self.assertEqual(len(dx), 6)
                self.assertAlmostEqual(dx[0], recorded[1], delta=4e-6)
                self.assertGreater(min(abs(dx[1] - x) for x in recorded.values()), 0.001)
                for raw in range(2, 6):
                    self.assertAlmostEqual(dx[raw], recorded[raw], delta=4e-6)
