"""GALE01r2 collision clocks, not Slippi packets. See docs/sweetspot-roster-audit/pikachu-witnesses.md."""

import hashlib
import json
import unittest
from itertools import groupby, pairwise
from pathlib import Path

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata

FIXTURE = Path(__file__).with_name("test_artifacts") / "pikachu_passes.jsonl"
DAT = {347: 299, 350: 300, 351: 305, 352: 304, **{motion: motion - 47 for motion in range(353, 366)}}


def records():
    for key, group in groupby(map(json.loads, FIXTURE.read_bytes().splitlines()), lambda r: (r["run"], r["port"])):
        yield key, list(group)


class PikachuWitnessTests(unittest.TestCase):
    def test_complete_ordered_windows(self):
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "09ca05fddc649dea83429bcaa99f7dea81b6af5f015f790348ac7a004b7615c4",
        )
        expected = {
            ("quick", 1): (151, 32), ("quick", 2): (160, 32), ("ground2", 1): (191, 32),
            ("skull2", 1): (164, 41), ("skull2", 2): (173, 41),
            ("thunder", 1): (188, 34), ("thunder", 2): (204, 34),
            ("sky", 1): (220, 34), ("sky", 2): (227, 34),
        }
        for key, rows in records():
            start, count = expected.pop(key)
            self.assertEqual([r["tick"] for r in rows], list(range(start, start + count)))
            seq = []
            for row in rows:
                self.assertEqual(row["dat"], DAT[row["motion"]])
                self.assertEqual(len(row["passes"]), 3)
                self.assertEqual(len(row["hits"]), len(row["geom"]))
                seq.extend(e[0] for e in row["events"])
                seq.extend(row["passes"])
            self.assertTrue(all(a < b for a, b in pairwise(seq)))
        self.assertFalse(expected)

    def test_thunder_first_pass_and_wraps(self):
        stream = CounterStream()
        for (run, port), rows in records():
            if run not in ("thunder", "sky"):
                continue
            motion = 361 if run == "thunder" else 365
            self.assertEqual((rows[0]["motion"], rows[0]["hits"]), (motion - 1, []))
            phases = get_framedata(12, motion).phase_hitboxes[0].phases
            phase, = phases
            self.assertEqual((phase.start_frame, phase.end_frame, phase.combat.damage), (1, 9, 17))
            samples = get_framedata(12, motion).segments
            movement = {k: s.locomotion_y for s in samples for k in range(s.start_frame, s.end_frame + 1)}
            self.assertEqual(list(movement), [1, *range(3, 11)])
            for t, (prev, row) in enumerate(pairwise(rows)):
                with self.subTest(run=run, port=port, elapsed=t):
                    self.assertEqual((row["motion"], row["script"], row["anim"], row["speed"]), (motion, t, t % 10, 1))
                    self.assertEqual(row["timer"], 9 - t if t < 9 else 4 - (t - 9) % 4)
                    actor = stream.step(12, motion, row["anim"], air=bool(row["air"]))
                    self.assertEqual(actor.action_frame, t % 10 + 1)
                    tags = [e[1] for e in row["events"]]
                    if t == 0:
                        self.assertEqual(tags, ["motion", "create", "set_damage", "relative"])
                    elif t == 9:
                        self.assertEqual(tags, ["clear", "relative"])
                    else:
                        self.assertEqual(tags, ["relative"] if t > 9 and (t - 9) % 4 == 0 else [])
                    if t < 10:
                        dy = row["xy"][1] - prev["xy"][1]
                        if t == 1:
                            self.assertAlmostEqual(dy, 0.628 if motion == 365 else 0, delta=0.00011)
                        else:
                            self.assertAlmostEqual(dy, movement[t + 1], delta=0.00011)
                    if t >= 9:
                        self.assertEqual(row["hits"], [])
                        continue
                    self.assertEqual(row["hits"], [[0, 2 if t == 0 else 3, 17, 17]])
                    slot, _, radius, x, y, z = row["geom"][0]
                    pose = phase.frames[t]
                    self.assertEqual((slot, pose.frame), (0, actor.action_frame))
                    for live, static in zip(
                        (radius, x - row["xy"][0], y - row["xy"][1], z),
                        (pose.radius, pose.x, pose.y, pose.z), strict=True,
                    ):
                        self.assertAlmostEqual(live, static, delta=0.00011)

    def test_quick_attack_freezes_and_replaces_damage(self):
        stream = CounterStream()
        for (run, port), rows in records():
            if run not in ("quick", "ground2"):
                continue
            start = 353 if port == 1 else 356
            travel = 354 if run == "ground2" else 357
            end = travel + 1
            expected = (
                [(start, n, 1, 3 if n == 13 else 0) for n in range(1, 14)]
                + [(travel, 14, 0, 3)] * 5 + [(end, n, 1, 0) for n in range(8)]
                + [(travel, 14, 0, 2)] * 5 + [(end, 0, 1, 0)]
            )
            for row, (motion, raw, speed, damage) in zip(rows, expected, strict=True):
                with self.subTest(run=run, port=port, tick=row["tick"]):
                    clock = row["motion"], row["anim"], row["script"], row["speed"]
                    self.assertEqual(clock, (motion, raw, raw, speed))
                    actor = stream.step(12, motion, raw, air=bool(row["air"]))
                    self.assertEqual(actor.action_frame, raw + int(motion == end))
                    self.assertEqual([(h[0], h[2], h[3]) for h in row["hits"]], [(0, damage, damage)] if damage else [])
                    if damage:
                        phase, = get_framedata(12, motion).phase_hitboxes[0].phases
                        self.assertEqual((phase.start_frame, phase.end_frame), (raw, raw))
                        self.assertEqual(phase.combat.damage, 3 if motion == start else 2)
                        pose, = phase.frames
                        _, _, radius, _, y, _ = row["geom"][0]
                        self.assertAlmostEqual(pose.radius, radius, places=5)
                        error = abs(y - row["xy"][1] - pose.y)
                        if motion == start:
                            self.assertLess(error, 0.00011)
                        else:
                            self.assertGreater(error, 0.01)
            self.assertEqual([e[1] for e in rows[13]["events"]], ["motion", "absolute"])
            self.assertEqual(
                [e[1:] for e in rows[26]["events"]],
                [["motion", end, 8, travel], ["absolute", travel, 12, 13], ["create", travel, 13, None],
                 ["set_damage", travel, 13, 2], ["motion", travel, 13, travel], ["absolute", travel, 13, 13]],
            )

    def test_skull_bash_switches_before_collision(self):
        stream = CounterStream()
        for (run, port), rows in records():
            if run != "skull2":
                continue
            release = 347 if port == 1 else 352
            self.assertEqual(
                [e[1:] for e in rows[4]["events"]],
                [["create", release, 4, None], ["set_damage", release, 4, 4], ["absolute", release, 4, 30],
                 ["set_damage", release, 4, 9], ["motion", release, 4, 350], ["absolute", 350, 4, 24]],
            )
            for t, row in enumerate(rows):
                motion = release if t < 4 else 350 if t < 40 else 351
                self.assertEqual((row["motion"], row["anim"], row["script"]), (motion, t % 40, t % 40))
                self.assertEqual(row["hits"], [[0, 2 if t == 4 else 3, 9, 9]] if motion == 350 else [])
                actor = stream.step(12, motion, row["anim"], air=bool(row["air"]))
                self.assertEqual(actor.action_frame, t % 40 + 1)

    def test_launch_collision_ownership_and_flight_boundaries(self):
        stream = CounterStream()
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        stage = melee.Stage.FINAL_DESTINATION
        for fighter, releases, flight, end in ((23, (347, 352), 350, 40), (17, (347, 348, 353, 354), 351, 44)):
            for release in releases:
                with self.subTest(fighter=fighter, release=release):
                    phase, = get_framedata(fighter, release).phase_hitboxes[0].phases
                    self.assertEqual([p.frame for p in phase.frames], list(range(5, end + 1)))
                    for raw in range(4):
                        actor = stream.step(fighter, release, raw, air=release >= 352)
                        self.assertEqual(actor.action_frame, raw + 1)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                    for raw in range(4, end):
                        actor = stream.step(fighter, flight, raw, air=True)
                        self.assertEqual(actor.action_frame, raw + 1)
                        row = data.framedata[actor.character][actor.action].get(actor.action_frame)
                        if not row:
                            self.fail(f"missing flight sample at {raw + 1}")
                        self.assertTrue(row["hitbox_1_status"])
                    self.assertFalse(get_framedata(fighter, flight).phase_hitboxes)

    def test_prediction_uses_recorded_keys_only(self):
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        size = data.characterdata[target.character]["size"]
        stage = melee.Stage.FINAL_DESTINATION
        stream = CounterStream()
        for fighter, motions in ((12, (353, 354, 356, 357, 361, 365)), (23, (361, 365))):
            for motion in motions:
                thunder = motion in (361, 365)
                air = motion in (356, 357, 365)
                phase, = get_framedata(fighter, motion).phase_hitboxes[0].phases
                keys = list(range(3, 10)) if thunder else [13 if motion in (353, 356) else 14]
                for key in keys:
                    with self.subTest(fighter=fighter, motion=motion, key=key):
                        actor = stream.step(fighter, motion, key - 1 - int(thunder), air=air)
                        self.assertEqual(actor.action_frame, key - 1)
                        actor.facing = True
                        frames = data.framedata[actor.character][actor.action]
                        pose, = (p for p in phase.frames if p.frame == key)
                        target.position.x = np.float32(pose.x + frames[key]["locomotion_x"])
                        target.position.y = np.float32(pose.y + frames[key]["locomotion_y"] - size)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), key)
                        if thunder and key == 3:
                            actor.action_frame = 1
                            self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 3)
                            self.assertNotIn(2, frames)
                        actor.action_frame = phase.end_frame
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                        actor.action_frame = key - 1
                        target.position.x = np.float32(1000)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
