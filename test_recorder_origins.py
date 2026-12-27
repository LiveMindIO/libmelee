"""Independent checks for the historical recorder's raw 0 / raw 1 collision at CSV key 1."""

import csv
import json
import math
import struct
import unittest
from importlib.resources import files
from pathlib import Path

from melee.slippstream import EventType
from melee.slpfilestreamer import SLPFileStreamer

ARTIFACTS = Path(__file__).with_name("test_artifacts")
RUNNING_GRABS = (1, 2, 5, 6, 7, 10, 11, 13, 16, 18, 20, 22, 24, 25, 26)


class RecorderOriginTests(unittest.TestCase):
    rows: dict[tuple[int, int], dict[int, dict[str, str]]]

    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = {}
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                pair = int(row["character"]), int(row["action"])
                if pair[1] != 214 and pair not in {(2, 349), (25, 349), (2, 350), (25, 350), (4, 48)}:
                    continue
                samples = cls.rows.setdefault(pair, {})
                key = int(row["frame"])
                if key in samples:
                    raise AssertionError(f"Ambiguous source row {pair} at key {key}")
                samples[key] = row

    def movement(self, fighter: int, motion: int) -> dict[int, float]:
        samples = self.rows[fighter, motion]
        self.assertEqual(min(samples), 1)
        return {key: float(row["locomotion_x"]) for key, row in samples.items()}

    def test_running_grab_friction_gap_and_already_adjusted_controls(self) -> None:
        with files("melee").joinpath("characterdata.csv").open("r", encoding="utf-8") as source:
            friction = {int(row["CharacterIndex"]): float(row["Friction"]) for row in csv.DictReader(source)}

        # Nana's rows copy Popo's. Peach and Zelda retained consecutive samples.
        for fighter in (*RUNNING_GRABS, 9, 19):
            with self.subTest(fighter=fighter):
                x = self.movement(fighter, 214)
                ticks = 1 if fighter in (9, 19) else 2
                self.assertGreater(friction[fighter], 0)
                self.assertAlmostEqual(x[1] - x[2], ticks * friction[fighter], delta=3e-6)
                self.assertAlmostEqual(x[2] - x[3], friction[fighter], delta=3e-6)

    def test_marth_running_grab_retains_raw_zero_and_skips_raw_one(self) -> None:
        stream = SLPFileStreamer(str(ARTIFACTS / "test_game_2.slp"))
        self.assertTrue(stream.connect())
        self.addCleanup(stream.shutdown)
        positions: dict[int, float] = {}
        while event := stream.dispatch():
            packet = event["payload"]
            if not packet or packet[0] != EventType.POST_FRAME.value:
                continue
            frame, port, follower, fighter, motion, x = struct.unpack_from(">iBBBHf", packet, 1)
            if (port, follower) != (2, 0) or not 2807 <= frame <= 2817:
                continue
            (raw,) = struct.unpack_from(">f", packet, 0x22)
            self.assertEqual(fighter, 18)
            self.assertEqual((motion, raw), (20, 15) if frame == 2807 else (214, frame - 2808))
            self.assertNotIn(frame, positions)
            positions[frame] = x

        self.assertEqual(list(positions), list(range(2807, 2818)))
        recorded = self.movement(18, 214)
        for frame in range(2808, 2818):
            with self.subTest(frame=frame):
                dx = positions[frame] - positions[frame - 1]
                matches = [key for key, x in recorded.items() if math.isclose(x, dx, abs_tol=1e-6)]
                raw = frame - 2808
                self.assertEqual(matches, {0: [1], 1: []}.get(raw, [raw]))

    def test_grounded_side_b_entry_uniquely_matches_startup_key_25(self) -> None:
        for fighter in (2, 25):
            with self.subTest(fighter=fighter):
                startup = self.movement(fighter, 349)
                activation = self.movement(fighter, 350)
                matches = [key for key, x in startup.items() if math.isclose(x, activation[1], abs_tol=1e-6)]
                self.assertEqual(matches, [25])
                self.assertGreater(activation[1], activation[2])
                self.assertAlmostEqual(activation[2], activation[3], delta=1e-6)

    def test_dk_running_grab_after_removing_the_opposing_ground_nudge(self) -> None:
        stream = SLPFileStreamer(str(ARTIFACTS / "test_game_2.slp"))
        self.assertTrue(stream.connect())
        self.addCleanup(stream.shutdown)
        dk: dict[int, float] = {}
        marth: dict[int, float] = {}
        while event := stream.dispatch():
            packet = event["payload"]
            if not packet or packet[0] != EventType.POST_FRAME.value:
                continue
            frame, port, follower, fighter, motion, x, _, face = struct.unpack_from(">iBBBHfff", packet, 1)
            if follower or not 898 <= frame <= 913:
                continue
            if port == 2:
                self.assertEqual((fighter, motion), (18, 72 if frame < 910 else 14))
                marth[frame] = x
            if port == 1 and frame >= 903:
                self.assertEqual((fighter, motion, face), (3, 20 if frame == 903 else 214, -1))
                if frame >= 904:
                    self.assertEqual(struct.unpack_from(">f", packet, 0x22)[0], frame - 904)
                dk[frame] = x

        # Infer push independently from Marth's landing friction, then idle displacement.
        speed = marth[899] - marth[898]
        for frame in range(900, 914):
            speed = max(0, speed - 0.06)
            push = speed - (marth[frame] - marth[frame - 1])
            self.assertAlmostEqual(push, 0 if frame < 903 else 0.3, delta=5e-6)
        recorded = self.movement(3, 214)
        for frame in range(904, 914):
            dx = dk[frame - 1] + 0.3 - dk[frame]
            matches = [k for k, x in recorded.items() if math.isclose(dx, x, abs_tol=2e-6)]
            raw = frame - 904
            self.assertEqual(matches, {0: [1], 1: []}.get(raw, [raw]))

    def test_falcon_detection_tick_still_moves_with_startup(self) -> None:
        """The separate boost2 capture detects at 34. The CSV match at 25 is recording-specific."""
        with (ARTIFACTS / "entry_passes.jsonl").open(encoding="utf-8") as source:
            events = [
                row
                for row in map(json.loads, source)
                if row["run"] == "boost2" and row["kind"] == 2 and 255 <= row["tick"] <= 258
            ]
        passes = [row for row in events if row["event"] == "collision"]
        self.assertEqual(
            [(r["tick"], r["motion"], r["anim"]) for r in passes],
            [(255, 349, 33), (256, 349, 34), (257, 350, 1), (258, 350, 2)],
        )
        (entry,) = [row for row in events if row["tick"] == 256 and row["event"] == "late"]
        self.assertEqual((entry["motion"], entry["anim"]), (350, 0))
        self.assertLess(passes[1]["seq"], entry["seq"])
        x = [row["xy"][0] for row in passes]
        self.assertAlmostEqual(x[1] - x[0], self.movement(2, 349)[34], delta=1e-4)
        activation = self.movement(2, 350)
        self.assertNotAlmostEqual(x[2] - x[1], activation[1], delta=1e-4)
        self.assertAlmostEqual(x[2] - x[1], activation[2], delta=1e-4)
        self.assertAlmostEqual(x[3] - x[2], activation[2], delta=1e-4)

    def test_kirby_rapid_jab_key_one_retains_the_inactive_entry(self) -> None:
        with (ARTIFACTS / "counter_passes.jsonl").open(encoding="utf-8") as source:
            loop = [
                row
                for row in map(json.loads, source)
                if row["run"] == "sheik3"
                and row["event"] == "collision"
                and (row["kind"], row["motion"]) == (4, 48)
                and 170 <= row["tick"] < 190
            ]
        self.assertEqual([(r["tick"], r["anim"]) for r in loop], [(170 + n, n) for n in range(20)])
        counts = [len(row["hits"]) for row in loop]
        self.assertEqual(counts[:3], [0, 2, 2])
        recorded = {
            key: sum(row[f"hitbox_{slot}_status"] == "True" for slot in range(1, 5))
            for key, row in self.rows[4, 48].items()
        }
        self.assertEqual(recorded, {1: counts[0], **dict(enumerate(counts[2:], start=2))})
