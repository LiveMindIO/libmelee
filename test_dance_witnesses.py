"""Check sword dance clocks, input gates and grounded movement."""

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
INPUTS = FIXTURE.with_name("dance_windows.jsonl")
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
    def test_public_counters_at_every_recorded_input_landing_and_freeze(self) -> None:
        data = INPUTS.read_bytes()
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), "9d378f6b08e5b24dda1061a12118fc36039a01aea9ced498977128aa276ed054"
        )
        rows = list(map(json.loads, data.splitlines()))
        ground = [f"{motion}-{side}" for motion, side in product(range(349, 355), ("early", "late"))]
        self.assertCountEqual(
            [(r["fighter"], r["trial"], r["port"]) for r in rows],
            chain(
                product(FIGHTERS, [*ground, "air", "carry"], (1, 2)),
                product(FIGHTERS, ("contact", "delay", "resume"), (1,)),
            ),
        )
        stream = CounterStream()
        for row in rows:
            with self.subTest(fighter=row["fighter"], trial=row["trial"], port=row["port"]):
                pairs = row["requests"] + row["landings"]
                for before, after in pairs:
                    self.assertEqual(after[0], before[0] + 1)
                for _, motion, raw, public, _, _, _ in chain([row["entry"]], row["freezes"], *pairs):
                    player = stream.step(row["fighter"], motion, raw, air=motion >= 358)
                    self.assertEqual(player.action_frame, public)

    def test_ground_gate_endpoints_and_latched_misses(self) -> None:
        for row in map(json.loads, INPUTS.read_bytes().splitlines()):
            if "-" not in row["trial"]:
                continue
            name, side = row["trial"].split("-")
            motion = int(name)
            down = 18 if row["fighter"] == 18 else 22
            windows = ((7, 25), (16, 31), (16, 32), (17, 37), (15, 36), (down, 34))
            first, last = windows[motion - 349]
            successor = 351 if motion == 349 else 353 if motion <= 351 else 356
            with self.subTest(fighter=row["fighter"], trial=row["trial"], port=row["port"]):
                self.assertEqual(row["landings"], [])
                self.assertEqual(row["freezes"], [])
                probes = [(a, b) for a, b in row["requests"] if a[1] == motion]
                if row["port"] == 1:
                    ((before, after),) = probes
                    self.assertEqual(before[3:], [first, 0, 0, 0] if side == "early" else [last, 1, 0, 0])
                    self.assertEqual(after[1:], [successor, 0, 1, 0, 0, 0])
                elif side == "early":
                    (before, miss), (retry, blocked) = probes
                    self.assertEqual(before[3:], [first - 1, 0, 0, 0])
                    self.assertEqual(miss[1], motion)
                    self.assertEqual(miss[3:], [first, 0, 1, 0])
                    self.assertEqual(retry[3:], [first + 2, 1, 1, 0])
                    self.assertEqual(blocked[1], motion)
                    self.assertEqual(blocked[3:], [first + 3, 1, 1, 0])
                else:
                    ((before, miss),) = probes
                    self.assertEqual(before[3:], [last + 1, 1, 0, 0])
                    self.assertEqual(miss[1], motion)
                    self.assertEqual(miss[3:], [last + 2, 0, 1, 0])

    def test_airborne_openers_and_landing_carry(self) -> None:
        for row in map(json.loads, INPUTS.read_bytes().splitlines()):
            if row["trial"] not in ("air", "carry"):
                continue
            first = row["port"] == 1
            with self.subTest(fighter=row["fighter"], trial=row["trial"], port=row["port"]):
                self.assertEqual(row["entry"][1:], [358, 1, 1, 0, 0, 0])
                self.assertEqual(row["freezes"], [])
                ((air, ground),) = row["landings"]
                self.assertEqual(ground[1:], [air[1] - 9, air[2] + 1, air[3] + 1, *air[4:]])
                gate_open = air[1] == 360 and 16 <= air[2] <= 32
                self.assertEqual(air[4:], [int(gate_open), 0, 0])
                early_landing = first and row["fighter"] == 26 and row["trial"] == "carry"
                self.assertEqual(air[1], 362 if early_landing else 364 if first else 360)
                if early_landing:
                    self.assertEqual(ground, row["requests"][-1][0])
                self.assertEqual([a[3] for a, _ in row["requests"]], [7, 16, 15] if first else [25, 32, 15])
                successors = [360, 362, 355 if early_landing else 364] if first else [360, 353, 355]
                for (_, after), motion in zip(row["requests"], successors, strict=True):
                    self.assertEqual(after[1:], [motion, 0, 1, 0, 0, 0])

    def test_frozen_edge_does_not_latch_and_resumed_edges_advance(self) -> None:
        for row in map(json.loads, INPUTS.read_bytes().splitlines()):
            if row["trial"] not in ("contact", "delay", "resume"):
                continue
            with self.subTest(fighter=row["fighter"], trial=row["trial"]):
                self.assertEqual(row["landings"], [])
                self.assertEqual(row["freezes"][0][1:], [349, 6, 6, 0, 0, 4])
                before, after = row["requests"][0]
                if row["trial"] == "contact":
                    self.assertEqual(len(row["requests"]), 1)
                    self.assertEqual(before[1:], [349, 6, 6, 0, 0, 3])
                    self.assertEqual(after[1:], [349, 6, 6, 0, 0, 2])
                    continue
                self.assertEqual(after[1:], [351, 0, 1, 0, 0, 0])
                self.assertEqual(row["freezes"][1][1:], [351, 13, 14, 0, 0, 4])
                if row["trial"] == "delay":
                    self.assertEqual(len(row["requests"]), 1)
                    self.assertEqual(before[1:], [349, 8, 8, 1, 0, 0])
                else:
                    self.assertEqual(before[1:], [349, 7, 7, 0, 0, 0])
                    self.assertEqual(row["requests"][1][0][1:], [351, 15, 16, 0, 0, 0])
                    self.assertEqual(row["requests"][1][1][1:], [353, 0, 1, 0, 0, 0])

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
