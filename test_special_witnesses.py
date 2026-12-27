"""Native whiffs, not Slippi packets. See docs/sweetspot-roster-audit/special-witnesses.md."""

import hashlib
import json
import unittest
from itertools import groupby, pairwise
from pathlib import Path

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata

FIXTURE = Path(__file__).with_name("test_artifacts") / "special_passes.jsonl"


def windows():
    rows = map(json.loads, FIXTURE.read_bytes().splitlines())
    for key, group in groupby(rows, lambda r: (r["run"], r["port"])):
        yield key, list(group)


def rise(previous, current) -> float:
    return current["xy"][1] - previous["xy"][1]


class SpecialWitnessTests(unittest.TestCase):
    def test_ordered_collision_passes(self):
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "4782805ef26bb39d2da9e237af41e727206b3d3282eb31e51b825efbe609adb6",
        )
        expected = {
            **{("cutter", p): (4, 150, 251) for p in (1, 2)},
            **{("punch", p): (3, 150, 245) for p in (1, 2)},
            **{("screw", p): (13, 150, 225) for p in (1, 2)},
            ("punch-delayed", 2): (3, 176, 196),
            ("spin", 2): (6, 160, 225),
        }
        for key, rows in windows():
            fighter, start, end = expected.pop(key)
            self.assertEqual([r["tick"] for r in rows], list(range(start, end)))
            seq = []
            for row in rows:
                self.assertEqual(row["kind"], fighter)
                self.assertEqual(row["damage"], [0, 0, 0])
                self.assertEqual(len(row["passes"]), 3)
                seq.extend(e[0] for e in row["events"])
                seq.extend(row["passes"])
            self.assertTrue(all(a < b for a, b in pairwise(seq)))
        self.assertFalse(expected)

    def test_cutter_opening_gap_and_landing(self):
        stream = CounterStream()
        rows = dict(windows())["cutter", 1]
        samples = get_framedata(4, 390).segments
        movement = {k: s.locomotion_y for s in samples for k in range(s.start_frame, s.end_frame + 1)}
        self.assertEqual(sorted(movement), [1, *range(3, 35)])
        for prev, row in pairwise(rows):
            tick = row["tick"]
            if tick > 240:
                break
            motion, origin = (385, 151) if tick < 173 else (390, 173) if tick < 207 else (388, 207)
            key = tick - origin + 1
            self.assertEqual((row["motion"], row["anim"]), (motion, key - (motion != 385)))
            actor = stream.step(4, motion, row["anim"], air=bool(row["air"]))
            self.assertEqual(actor.action_frame, key)
            hits = [(h[0], h[2]) for h in row["hits"]]
            if motion != 390:
                self.assertFalse(hits)
                continue
            self.assertEqual(hits, list(enumerate([8] * 4)) if key <= 2 else [(0, 2)] if key >= 25 else [])
            if key == 2:
                self.assertAlmostEqual(rise(prev, row), 2.7242, delta=0.00011)
                self.assertGreater(min(abs(rise(prev, row) - dy) for dy in movement.values()), 0.15)
            else:
                self.assertAlmostEqual(max(0, rise(prev, row)), movement[key], delta=0.00011)
        landing = rows[207 - 150]
        self.assertEqual(
            [e[1:] for e in landing["events"] if e[1] in ("clear", "motion")],
            [["clear", 390, 34, None], ["motion", 390, 34, 388]],
        )

    def test_cutter_descent_predictions(self):
        data = melee.FrameData()
        stream = CounterStream()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        rows = dict(windows())["cutter", 1]
        checked = []
        for group in get_framedata(4, 390).phase_hitboxes:
            for phase in group.phases:
                for pose in phase.frames:
                    key = pose.frame
                    prev = rows[173 - 150 + key - 2]
                    actor = stream.step(4, 390, prev["anim"], air=True)
                    self.assertEqual(actor.action_frame, key - 1)
                    actor.facing = True
                    actor.position.y = np.float32(40)
                    target.position.x = np.float32(pose.x)
                    target.position.y = np.float32(40 + pose.y - data.characterdata[target.character]["size"])
                    predicted = data.in_range(actor, target, stage, phase_id=phase.phase_id)
                    if key == 2:
                        self.assertEqual(predicted, 0)
                    else:
                        self.assertEqual(predicted, key)
                        checked.append(key)
                    target.position.x = np.float32(1000)
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
        self.assertEqual(checked, list(range(25, 35)))

    def test_stone_repeats_the_first_counter_without_repeating_entry(self):
        stream = CounterStream()
        rows = dict(windows())["cutter", 2]
        for prev, row in pairwise(rows):
            tick = row["tick"]
            if tick < 183:
                continue
            motion = 396 if tick < 211 else 397 if tick < 221 else 394
            self.assertEqual(row["motion"], motion)
            self.assertEqual(row["speed"], int(motion == 396))
            actor = stream.step(4, motion, row["anim"], air=bool(row["air"]))
            self.assertEqual(actor.action_frame, tick - 182 if motion == 396 else 1)
            if motion == 397:
                self.assertEqual([(h[0], h[2]) for h in row["hits"]], [(0, 18)])
                self.assertAlmostEqual(rise(prev, row), -4.5, delta=0.00011)
            else:
                self.assertFalse(row["hits"])

    def test_stone_second_key_is_a_package_lookup_not_a_live_advance(self):
        data = melee.FrameData()
        stream = CounterStream()
        first, second = dict(windows())["cutter", 2][61:63]
        self.assertEqual((first["motion"], second["motion"]), (397, 397))
        actor = stream.step(4, 397, first["anim"], air=True)
        actor.position.y = np.float32(first["xy"][1])
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        target.position.y = np.float32(actor.position.y - data.characterdata[target.character]["size"])
        self.assertEqual(actor.action_frame, 1)
        self.assertEqual(data.in_range(actor, target, melee.Stage.FINAL_DESTINATION, phase_id="0:0:1"), 2)
        self.assertEqual(stream.step(4, 397, second["anim"], air=True).action_frame, 1)
        self.assertEqual(rise(first, second), -4.5)

    def test_punch_loops_carry_on_landing_and_entry_depends_on_velocity(self):
        stream = CounterStream()
        captures = dict(windows())
        for port, start in ((1, 151), (2, 171)):
            for row in captures["punch", port]:
                t = row["tick"] - start
                if t < 0:
                    continue
                air = port == 2 and row["tick"] < 221
                motion = (374 if air else 369) + (t >= 7)
                self.assertEqual((row["motion"], row["air"], row["hits"]), (motion, air, []))
                actor = stream.step(3, motion, row["anim"], air=air)
                self.assertEqual(actor.action_frame, t + 1 if t < 7 else 1 + (t - 7) % 12)
        original = captures["punch", 2]
        delayed = captures["punch-delayed", 2]
        self.assertAlmostEqual(rise(original[27], original[28]), 1.057, delta=0.00011)
        for prev, row in pairwise(delayed):
            motion = 374 if row["tick"] < 184 else 375
            self.assertEqual(row["motion"], motion)
            key = stream.step(3, motion, row["anim"], air=True).action_frame
            segments = get_framedata(3, motion).segments
            matches = [s.locomotion_y for s in segments if s.start_frame <= key <= s.end_frame]
            if (motion, key) == (375, 2):
                self.assertFalse(matches)
                self.assertAlmostEqual(rise(prev, row), 0.357, delta=0.00011)
            else:
                (dy,) = matches
                self.assertAlmostEqual(max(0, rise(prev, row)), dy, delta=0.00011)

    def test_screw_and_spin_enabled_ids_match_active_poses(self):
        stream = CounterStream()
        captures = dict(windows())
        for run, port, fighter, motion, first, last in (
            ("screw", 1, 13, 353, 151, 49),
            ("screw", 2, 13, 354, 161, 47),
            ("spin", 2, 6, 357, 161, 64),
        ):
            groups = get_framedata(fighter, motion).phase_hitboxes
            rows = [r for r in captures[run, port] if r["motion"] == motion]
            self.assertEqual([r["tick"] for r in rows], list(range(first, first + last)))
            for key, row in enumerate(rows, 1):
                actor = stream.step(fighter, motion, row["anim"], air=bool(row["air"]))
                self.assertEqual((actor.action_frame, actor.on_ground), (key, motion == 353 and key < 4))
                expected = [
                    (g.hitbox_id, p.combat.damage)
                    for g in groups
                    for p in g.phases
                    if p.start_frame <= key <= p.end_frame
                ]
                self.assertCountEqual([(h[0], h[2]) for h in row["hits"]], expected)
                if run == "screw" and key == 6:
                    ops = [e[1] for e in row["events"] if e[1] in ("clear", "create")]
                    self.assertEqual(ops, ["clear"] * (motion == 354) + ["create"] * 4)
