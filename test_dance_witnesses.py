"""Check grounded sword dance clocks and movement through each observed transition."""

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
WINDOWS = {
    # Motion: (first Slippi frame, last inclusive frame, successor motion)
    352: (67, 94, 355),
    353: (67, 94, 356),
    354: (67, 94, 357),
    355: (95, 144, 14),
    356: (95, 144, 14),
    357: (95, 154, 14),
}


class DanceWitnessTests(unittest.TestCase):
    def test_entry_counters_in_both_directions(self) -> None:
        data = FIXTURE.read_bytes()
        self.assertEqual(
            hashlib.sha256(data).hexdigest(),
            "9224bf8fe11dfbdd41d2dae9bb08066a1944d7f16d180f6027067cb83f7911d0",
        )
        entries = list(map(json.loads, data.splitlines()))
        self.assertCountEqual(
            [(r["fighter"], r["motion"], r["facing"]) for r in entries],
            product(FIGHTERS, WINDOWS, (-1, 1)),
        )
        stream = CounterStream()
        for row in entries:
            fighter, motion = row["fighter"], row["motion"]
            with self.subTest(fighter=fighter, motion=motion, facing=row["facing"]):
                first, last, successor = WINDOWS[motion]
                count = last - first + 1
                self.assertEqual(row["frame"], first)
                self.assertEqual(row["before"], [351, 23, 24] if motion < 355 else [motion - 3, 27, 28])
                prior, raw, parsed = row["before"]
                self.assertEqual(stream.step(fighter, prior, raw).action_frame, parsed)
                self.assertEqual(row["raw"], list(range(count)))
                self.assertEqual(row["parsed"], list(range(1, count + 1)))
                current = [stream.step(fighter, motion, n).action_frame for n in row["raw"]]
                self.assertEqual(current, row["parsed"])
                self.assertEqual(row["after"], [successor, 0, 1])
                self.assertEqual(stream.step(fighter, successor, 0).action_frame, 1)

    def test_mirrored_positions_and_branch_handoffs(self) -> None:
        entries = map(json.loads, FIXTURE.read_bytes().splitlines())
        spans = {(r["fighter"], r["motion"], r["facing"]): r for r in entries}
        for fighter, motion in product(FIGHTERS, WINDOWS):
            with self.subTest(fighter=fighter, motion=motion):
                right = spans[fighter, motion, 1]
                left = spans[fighter, motion, -1]
                self.assertEqual(right["x"], [-x for x in left["x"]])
                self.assertEqual(right["after_x"], -left["after_x"])
                if motion < 355:
                    fourth = spans[fighter, motion + 3, 1]
                    self.assertEqual([right["x"][-1], right["after_x"]], fourth["x"][:2])

    def test_facing_relative_displacement_against_csv(self) -> None:
        movement: dict[tuple[int, int], dict[int, float]] = {pair: {} for pair in product(FIGHTERS, WINDOWS)}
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
                first, last, _ = WINDOWS[motion]
                self.assertEqual(len(dx), last - first + 1)
                self.assertEqual(sorted(recorded), list(range(1, 46 if motion < 355 else len(dx))))
                self.assertEqual(dx[0], 0)
                self.assertAlmostEqual(dx[0], recorded[1], delta=4e-6)
                self.assertGreater(min(abs(dx[1] - x) for x in recorded.values()), 0.008)
                for raw in range(2, len(dx)):
                    self.assertAlmostEqual(dx[raw], recorded[raw], delta=4e-6, msg=f"raw {raw}")
                for adjacent in (5, 7):
                    self.assertGreater(abs(dx[6] - recorded[adjacent]), 0.001)

                successor_dx = facing * (row["after_x"] - row["x"][-1])
                expected = {18: -0.048676, 26: -0.053337}[fighter] if motion == 356 else 0
                self.assertAlmostEqual(successor_dx, expected, delta=4e-6)
