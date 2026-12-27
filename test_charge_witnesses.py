"""GALE01r2 Shadow Ball whiffs. Console packets, including frozen controls, are synthetic."""

import csv
import hashlib
import json
import unittest
from importlib.resources import files
from itertools import groupby, pairwise
from math import hypot
from pathlib import Path

import melee
from frame_witness import CounterStream
from melee._frame_origins import csv_public_frame

FIXTURE = Path(__file__).with_name("test_artifacts") / "charge_passes.jsonl"
PULSE = ((3, 2), (2, 3), (1, 3), (2, 0), (1, 0))  # Remaining timer, collision slot state.


def windows():
    rows = map(json.loads, FIXTURE.read_bytes().splitlines())
    for port, group in groupby(rows, lambda r: r["port"]):
        yield port, list(group)


def events(row):
    return [(name, *sample[1:]) for event in row["events"] for name, sample in event.items()]


class ChargeWitnessTests(unittest.TestCase):
    def test_complete_passes_and_advancing_counters(self):
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "503ca38f1a9a41ca72ff21f48219a60045781a318b6e6d3617d6866521f5bed8",
        )
        captures = dict(windows())
        self.assertEqual(list(captures), [1, 2])
        motions = {r["motion"] for rows in captures.values() for r in rows}
        self.assertEqual(motions, {14, 24, 25, 341, 342, 343, 346, 347})
        for port, rows in captures.items():
            self.assertEqual([r["tick"] for r in rows], list(range(150, 314)))
            self.assertEqual(sum(bool(r["hits"]) for r in rows), 86 if port == 1 else 79)
            stream = CounterStream()
            stops = []
            for r in rows:
                stops.extend(sample[0] for event in r["events"] for sample in event.values())
                self.assertEqual(len(r["passes"]), 3)
                stops.extend(r["passes"])
                motion, raw = r["motion"], r["anim"]
                actor = stream.step(16, motion, raw, air=bool(r["air"]))
                if motion >= 341:
                    self.assertEqual(actor.action_frame, raw + (motion in (342, 347, 343)))
                    self.assertEqual(actor.on_ground, motion in (341, 342, 343))
            self.assertTrue(all(a < b for a, b in pairwise(stops)))

    def test_synthetic_frozen_counter_does_not_advance(self):
        for motion in (342, 347, 343):
            stream = CounterStream()
            for raw in (6, 7, 7, 0, 0, 1):
                actor = stream.step(16, motion, raw, air=motion == 347)
                self.assertEqual(actor.action_frame, raw + 1)

    def test_startup_entry_and_five_tick_pulse_on_eight_frame_clock(self):
        for port, rows in windows():
            entry, startup = (168, 341) if port == 1 else (178, 346)
            loop = startup + 1
            first = rows[entry - 150]
            self.assertEqual(
                events(first),
                [
                    ("advance", startup, 17, 0, 0, 17),
                    ("dispatch", startup, 18, 0, 0, 17),
                    ("motion", startup, 18, 0, 0, loop),
                    ("dispatch", loop, 0, 0, 0, 18),
                    ("create", loop, 0, -1, 0),
                    ("set_damage", loop, 0, -1, 1, 0, 2),
                    ("relative", loop, 0, -1, 1, 3),
                ],
            )
            for r in rows:
                tick = r["tick"]
                elapsed = tick - entry
                if elapsed < 0:
                    self.assertFalse(r["hits"])
                    if elapsed >= -17:
                        self.assertEqual((r["motion"], r["dat"], r["anim"]), (startup, startup - 46, elapsed + 18))
                    continue
                air = port == 2 and tick < 192
                raw = elapsed % 8
                motion = 347 if air else 342
                timer, state = PULSE[(elapsed + 1) % 5]
                if elapsed == 0:
                    state = 2
                elif elapsed >= 119:
                    motion = 343
                    timer, state = PULSE[(elapsed - 119 - 2) % 5]
                elif port == 2 and tick >= 192:
                    timer, state = (1, 0) if tick == 192 else PULSE[(tick - 195) % 5]
                with self.subTest(port=port, tick=tick):
                    observed = r["motion"], r["dat"], r["air"], r["anim"], r["timer"]
                    self.assertEqual(observed, (motion, motion - 46, air, raw, timer))
                    hits = [[0, state, 2, 6.2495999]] if state else []
                    self.assertEqual([h[:4] for h in r["hits"]], hits)
                    if raw == 0 and elapsed:
                        self.assertEqual(
                            [e[:3] for e in events(r)[:2]], [("advance", motion, 7), ("dispatch", motion, 0)]
                        )
                    if elapsed and (port, tick) not in ((2, 192), (1, 287), (2, 297)):
                        tags = [e[0] for e in events(r) if e[0] not in ("advance", "dispatch")]
                        expected = ["create", "set_damage", "relative"] if state == 2 else []
                        if not state and timer == 2:
                            expected = ["clear", "disable", "relative"]
                        self.assertEqual(tags, expected)
        ground = dict(windows())[1][168 - 150 : 168 - 150 + 40]
        for raw in range(8):
            self.assertEqual({bool(r["hits"]) for r in ground if r["anim"] == raw}, {True, False})

    def test_landing_and_promotion_disable_before_collision(self):
        captures = dict(windows())
        for port, tick, source, target, raw, timer, state in (
            (2, 192, 347, 342, 6, 3, 1),
            (1, 287, 342, 343, 7, 3, 1),
            (2, 297, 342, 343, 7, 1, 3),
        ):
            rows = captures[port]
            r = rows[tick - 150]
            self.assertFalse(r["hits"])
            advance, dispatch, *commands = events(r)
            self.assertEqual(advance[:3], ("advance", source, raw - 1))
            self.assertEqual(dispatch[:3], ("dispatch", source, raw))
            if state == 1:
                self.assertEqual([e[0] for e in commands[:3]], ["create", "set_damage", "relative"])
                commands = commands[3:]
            else:
                self.assertEqual(rows[tick - 151]["hits"][0][1], 3)
            self.assertEqual(
                commands[:3],
                [
                    ("motion", source, raw, timer, state, target),
                    ("disable", target, raw, timer, state),
                    ("update_cmd", target, raw, -raw, 0),
                ],
            )
            waits = [(-7, 3), (-4, 2), (-2, 3)] if raw == 6 else [(-8, 3), (-5, 2), (-3, 3), (0, 2)]
            self.assertEqual(commands[3:], [("relative", target, raw, t, 0, w) for t, w in waits])
        self.assertEqual(events(captures[2][193 - 150])[0], ("clear", 342, 7, 0, 0))

    def test_active_csv_offsets_match_collision_centers(self):
        captures = dict(windows())
        with files("melee").joinpath("framedata.csv").open(encoding="utf-8") as source:
            recorded = [r for r in csv.DictReader(source) if r["character"] == "16" and r["hitbox_1_status"] == "True"]
        for motion, port in ((342, 1), (347, 2), (343, 1)):
            samples = [(r["anim"], r["hits"][0]) for r in captures[port] if r["motion"] == motion and r["hits"]]
            active = [row for row in recorded if int(row["action"]) == motion]
            self.assertEqual(len(active), 3 if motion == 343 else 4)
            for row in active:
                key = int(row["frame"])
                x, y = float(row["hitbox_1_x"]), float(row["hitbox_1_y"])
                public = csv_public_frame(melee.Character.MEWTWO, melee.Action(motion), key)
                errors = [(raw + 1, hypot(hit[4] - x, hit[5] - y)) for raw, hit in samples]
                self.assertEqual({frame for frame, error in errors if error < 0.00001}, {public})
                self.assertGreater(min(error for frame, error in errors if frame != public), 0.02)
