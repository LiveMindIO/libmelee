"""Check grounded sword dance clocks and movement through each observed transition."""

import csv
import hashlib
import json
import unittest
from importlib.resources import files
from itertools import chain, pairwise, product
from pathlib import Path

import melee
from frame_witness import CounterStream

FIXTURE = Path(__file__).with_name("test_artifacts") / "dance_entries.jsonl"
THIRDS = FIXTURE.with_name("dance_thirds.jsonl")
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
UNINTERRUPTED = {motion: (67, 112, 14) for motion in (352, 353, 354)}
STANDING_DX = {(18, 354): 0.030624, (26, 352): -0.138206, (18, 356): -0.048676, (26, 356): -0.053337}


class DanceWitnessTests(unittest.TestCase):
    def test_third_moves_without_the_fourth_input(self) -> None:
        self.check_counters(
            THIRDS,
            "7a78797d600b73a1ed4c7d2aa50d10497268a3eb51ff26199ff7378a4adaec06",
            UNINTERRUPTED,
        )

    def test_entry_counters_in_both_directions(self) -> None:
        self.check_counters(
            FIXTURE,
            "9224bf8fe11dfbdd41d2dae9bb08066a1944d7f16d180f6027067cb83f7911d0",
            WINDOWS,
        )

    def check_counters(self, fixture: Path, digest: str, windows: dict[int, tuple[int, int, int]]) -> None:
        data = fixture.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
        entries = list(map(json.loads, data.splitlines()))
        self.assertCountEqual(
            [(r["fighter"], r["motion"], r["facing"]) for r in entries],
            product(FIGHTERS, windows, (-1, 1)),
        )
        stream = CounterStream()
        for row in entries:
            fighter, motion = row["fighter"], row["motion"]
            with self.subTest(fighter=fighter, motion=motion, facing=row["facing"]):
                first, last, successor = windows[motion]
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
        interrupted = {}
        for fixture in (FIXTURE, THIRDS):
            entries = map(json.loads, fixture.read_bytes().splitlines())
            spans = {(r["fighter"], r["motion"], r["facing"]): r for r in entries}
            for (fighter, motion, facing), right in spans.items():
                if facing != 1:
                    continue
                with self.subTest(fixture=fixture.name, fighter=fighter, motion=motion):
                    left = spans[fighter, motion, -1]
                    self.assertEqual(right["x"], [-x for x in left["x"]])
                    self.assertEqual(right["after_x"], -left["after_x"])
                    if fixture == FIXTURE and motion < 355:
                        interrupted[fighter, motion] = right["x"]
                        fourth = spans[fighter, motion + 3, 1]
                        self.assertEqual([right["x"][-1], right["after_x"]], fourth["x"][:2])
                    if fixture == THIRDS:
                        self.assertEqual(right["x"][:29], interrupted[fighter, motion])

    def test_facing_relative_displacement_against_csv(self) -> None:
        movement: dict[tuple[int, int], dict[int, float]] = {pair: {} for pair in product(FIGHTERS, WINDOWS)}
        with files("melee").joinpath("framedata.csv").open(encoding="utf-8") as source:
            for sample in csv.DictReader(source):
                pair = int(sample["character"]), int(sample["action"])
                if pair in movement:
                    key = int(sample["frame"])
                    self.assertNotIn(key, movement[pair])
                    movement[pair][key] = float(sample["locomotion_x"])
        frame_data = melee.FrameData()
        for row in map(json.loads, chain(FIXTURE.read_bytes().splitlines(), THIRDS.read_bytes().splitlines())):
            fighter, motion, facing = row["fighter"], row["motion"], row["facing"]
            completes = row["after"][0] == 14
            with self.subTest(fighter=fighter, motion=motion, facing=facing, completes=completes):
                recorded = movement[fighter, motion]
                public = frame_data.framedata[melee.Character(fighter)][melee.Action(motion)]
                self.assertEqual(
                    {key: frame["locomotion_x"] for key, frame in public.items()},
                    {1 if key == 1 else key + 1: delta for key, delta in recorded.items()},
                )
                dx = [facing * (b - a) for a, b in pairwise(row["x"])]
                first, last, _ = (UNINTERRUPTED if completes and motion < 355 else WINDOWS)[motion]
                self.assertEqual(len(dx), last - first + 1)
                self.assertEqual(sorted(recorded), list(range(1, 46 if motion < 355 else len(dx))))
                self.assertEqual(dx[0], 0)
                self.assertAlmostEqual(dx[0], recorded[1], delta=4e-6)
                self.assertGreater(min(abs(dx[1] - x) for x in recorded.values()), 0.008)
                for raw in range(2, len(dx)):
                    self.assertAlmostEqual(dx[raw], recorded[raw], delta=4e-6, msg=f"raw {raw}")
                for adjacent in (5, 7):
                    self.assertGreater(abs(dx[6] - recorded[adjacent]), 0.001)
                if completes and motion < 355:
                    for adjacent in (27, 29):
                        self.assertGreater(abs(dx[28] - recorded[adjacent]), 0.00006)

                successor_dx = facing * (row["after_x"] - row["x"][-1])
                expected = STANDING_DX.get((fighter, motion), 0) if completes else 0
                self.assertAlmostEqual(successor_dx, expected, delta=4e-6)
