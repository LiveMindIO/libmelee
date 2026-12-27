"""Compare Slippi jump inputs and archived raw counters with the current Console."""

import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

from frame_witness import CounterStream

FIXTURE = Path(__file__).with_name("test_artifacts") / "jump_passes.jsonl"
MOVEMENT = FIXTURE.with_name("movement_passes.jsonl")
CLIFF = FIXTURE.with_name("cliff_timeouts.jsonl")
SQUAT = {9: 5, 19: 6}


def observations():
    for run in map(json.loads, FIXTURE.read_bytes().splitlines()):
        for port, data in enumerate(run["ports"], 1):
            yield run["fighter"], run["trial"], port, data


class JumpWitnessTests(unittest.TestCase):
    def test_peach_cliff_wait_wraps_without_resetting_timer_or_intangibility(self) -> None:
        data = CLIFF.read_bytes()
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), "f6ecafe68a01ffdad1e7ae8f1077a178e9d24d2f4f246c35068d291603b37869"
        )
        trials = list(map(json.loads, data.splitlines()))
        self.assertEqual([trial["port"] for trial in trials], [1, 2])
        for trial in trials:
            stream = CounterStream()
            frames: list[int] = []
            for start, motion, raw, public, hurt, timer, length in trial["spans"]:
                frames.extend(range(start, start + length))
                with self.subTest(port=trial["port"], start=start):
                    for i in range(length):
                        frame = start + i
                        if frame == 201:
                            expected = 32, 1, 2
                        elif frame < 209:
                            expected = 252, frame - 201, frame - 201
                        elif frame < 849:
                            key = (frame - 209) % 160
                            expected = 253, key, key + 1
                        elif frame < 920:
                            key = (frame - 849) % 30
                            expected = 38, key, key + 1
                        else:
                            expected = 0, -1, -1
                        self.assertEqual((motion, raw + i, public + i), expected)
                        self.assertEqual(None if timer is None else timer - i, 849 - frame if motion == 253 else None)
                        self.assertEqual(hurt, 2 if 202 <= frame < 239 else 0)
                        player = stream.step(9, motion, raw + i, air=True, hurt=hurt)
                        self.assertEqual(player.action_frame, public + i)
                        self.assertEqual(player.invulnerable, bool(hurt))
            self.assertEqual(frames, list(range(201, 921)))

    def test_run_wraps_and_timeout_into_damage_fall(self) -> None:
        self.assertEqual(
            hashlib.sha256(MOVEMENT.read_bytes()).hexdigest(),
            "52426bd7a53a6dc726f834d90bd55c77ca2ae269603f4a08bd17e8a659d7ae00",
        )
        stream = CounterStream()
        counts: Counter[int] = Counter()
        for row in map(json.loads, MOVEMENT.read_bytes().splitlines()):
            fighter, trial, motion = row["fighter"], row["trial"], row["motion"]
            raw = row["raw"]
            counts[motion] += len(raw)
            with self.subTest(fighter=fighter, trial=trial, motion=motion):
                public = [stream.step(fighter, motion, key, air=motion != 21).action_frame for key in raw]
                self.assertEqual(public, [int(key) + 1 for key in raw])
                self.assertEqual(raw[:2], [0, 1])
                if motion == 21:
                    self.assertEqual(
                        (row["port"], row["frame"], row["before"], row["after"]), (1, 744, [20, 15], [29, 0])
                    )
                    self.assertEqual(row["hurt"], [[0, len(raw)]])
                    wraps = [i for i in range(1, len(raw)) if raw[i] < raw[i - 1]]
                    self.assertEqual(len(wraps), 0 if trial == "back" else 1 if fighter == 9 else 2)
                    for i in wraps:
                        self.assertGreater(raw[i], 0)
                        self.assertEqual(public[i - 1 : i + 1], [20, 1])
                        if fighter == 9:
                            self.assertEqual(public[i + 1], 1)
                    continue
                self.assertEqual((fighter, row["port"]), (19, 2))
                ledge = {0: 174, 2: 170}[trial]
                if motion == 253:
                    self.assertEqual((row["frame"], row["before"], row["after"]), (ledge, [252, 7], [38, 0]))
                    self.assertEqual(raw, list(range(160)) * 4)
                    self.assertEqual(row["hurt"], [[2, 30], [0, 610]])
                else:
                    self.assertEqual((row["frame"], row["before"], row["after"]), (ledge + 640, [253, 159], [0, -1]))
                    self.assertEqual(raw, list(range(30)) * 2 + list(range(14)))
                    self.assertEqual(row["hurt"], [[0, 74]])
        self.assertEqual(counts, {21: 249, 253: 1280, 38: 148})

    def test_first_and_last_samples_across_independent_clocks(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "ae8116a4d0367f3eeb5a694898d095f52d6c57821d01b9b4d0d88e2a012335c8",
        )
        stream = CounterStream()
        counts: Counter[int] = Counter()
        for fighter, trial, port, data in observations():
            frame = data["x"][0][0]
            for start, motion, raw in data["spans"]:
                with self.subTest(fighter=fighter, trial=trial, port=port, motion=motion):
                    self.assertEqual(start, frame)
                    self.assertEqual(raw[0], 0)
                    if motion != 32:
                        self.assertEqual(raw, list(range(len(raw))))
                    public = [stream.step(fighter, motion, key, air=motion != 24).action_frame for key in raw]
                    self.assertEqual(public, [key + 1 for key in raw])
                frame += len(raw)
                counts[motion] += len(raw)
        self.assertEqual(counts, {24: 77, 25: 251, 26: 89, 27: 220, 28: 220, 32: 410})

    def test_landing_x_edges_in_both_port_orders(self) -> None:
        stream = CounterStream()
        for fighter, trial, port, data in observations():
            if isinstance(trial, int):
                continue
            with self.subTest(fighter=fighter, trial=trial, port=port):
                jumped = port == (2 if trial == "tap" else 1)
                landing = (564 if fighter == 9 else 584) + (port - 1) * 24
                edge = landing + (4 if jumped else 3)
                duration = 9 if jumped and trial != "tap" else 1
                self.assertEqual(data["x"], [[edge + i, int(trial == "back" and i >= 2)] for i in range(duration)])
                before, after = data["edge"]
                raw = 3 if jumped else 2
                self.assertEqual(before, [42, raw, raw + int(fighter == 9)])
                self.assertEqual(after, [24, 0, 0] if jumped else [42, 3, 3 + int(fighter == 9)])
                public = [stream.step(fighter, motion, key).action_frame for motion, key, _ in data["edge"]]
                self.assertEqual(public, [4, 1] if jumped else [3, 4])
                if not jumped:
                    self.assertEqual(data["spans"], [])
                    continue
                squat, takeoff = data["spans"]
                self.assertEqual(squat, [edge, 24, list(range(SQUAT[fighter]))])
                self.assertEqual(takeoff[:2], [edge + SQUAT[fighter], 26 if trial == "back" else 25])
                lengths = {"tap": (42, 47), "neutral": (50, 50), "back": (44, 45)}
                self.assertEqual(len(takeoff[2]), lengths[trial][int(fighter == 19)])

    def test_second_x_edge_and_fall_after_both_aerial_directions(self) -> None:
        for fighter, trial, port, data in observations():
            if not isinstance(trial, int):
                continue
            with self.subTest(fighter=fighter, trial=trial, port=port):
                squat, takeoff, aerial, fall = data["spans"]
                self.assertEqual(squat, [73, 24, list(range(SQUAT[fighter]))])
                self.assertEqual(takeoff[1], 25)
                release = takeoff[0] + 2
                edge = release + (6, 9, 4)[trial]
                back = port == (1 if trial == 1 else 2)
                stick = (1 if port == 2 else -1) if back else 0
                self.assertEqual(data["x"], [[i, 0] for i in range(73, release)] + [[edge, stick]])
                self.assertEqual(aerial[:2], [edge, 28 if back else 27])
                self.assertEqual(len(aerial[2]), 60 if fighter == 9 else 50)
                self.assertEqual(fall[:2], [edge + len(aerial[2]), 32])
                expected = [0, 1, 3, 5, 7, 1] if fighter == 9 and back else list(range(6))
                self.assertEqual(fall[2][:6], expected)
                self.assertEqual(data["finish"], 258 if fighter == 9 and trial == 1 and port == 1 else None)
