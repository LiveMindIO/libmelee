"""Offline Kirby Inhale checks. See inhale-clocks.md for loop pose limits."""

import json
import unittest
from importlib.resources import files

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv

LOOPS = (354, 372)
AIR = (371, 372)
IDS = {353: (0,), 354: (0, 1), 371: (0,), 372: (1,)}


class InhaleClockTests(unittest.TestCase):
    def test_startup_loop_and_carried_counters(self) -> None:
        stream = CounterStream()
        for start, loop in ((353, 354), (371, 372)):
            for motion, counters in ((start, range(1, 20)), (loop, range(18))):
                for raw in counters:
                    actor = stream.step(4, motion, raw, air=motion in AIR)
                    self.assertEqual(actor.action_frame, raw + int(motion == loop))
                    self.assertEqual(actor.on_ground, motion not in AIR)
        for ground, air, raw in ((353, 371, 17), (354, 372, 11)):
            for src, dst in ((ground, air), (air, ground)):
                stream.step(4, src, raw - 1, air=src == air)
                for counter in (raw, raw, raw + 1):
                    actor = stream.step(4, dst, counter, air=dst == air)
                    self.assertEqual(actor.action_frame, counter + int(dst in LOOPS))

    def test_source_activity_and_distinct_pose_samples(self) -> None:
        catalog = json.loads(files("melee").joinpath("hitbox_catalog.json").read_text(encoding="utf-8"))["actions"]
        for motion, ids in IDS.items():
            first, last = (1, 17) if motion in LOOPS else (17, 19)
            rows = get_raw_framedata_csv(4, motion).rows
            self.assertEqual([int(r["frame"]) for r in rows], list(range(1, last + 1)))
            for key, row in enumerate(rows, 1):
                flags = row["hitbox_1_status"], row["hitbox_2_status"], row["hitbox_3_status"], row["hitbox_4_status"]
                active = tuple(i for i, flag in enumerate(flags) if flag == "True")
                self.assertEqual(active, ids if key >= first else ())
                self.assertEqual((row["iasa"], row["projectile"]), ("False", "False"))
            groups = catalog[f"4:{motion}"]
            self.assertEqual(tuple(g["hitbox_id"] for g in groups), ids)
            for group in groups:
                slot = group["hitbox_id"]
                (phase,) = group["phases"]
                self.assertEqual((group["bone_id"], phase["phase_id"]), (57, f"{slot}:57:1"))
                poses = phase["frames"]
                self.assertEqual([p[0] for p in poses], list(range(first, last + 1)))
                for key, x, y, _, radius in poses:
                    with self.subTest(motion=motion, slot=slot, key=key):
                        row = rows[key - 1]
                        self.assertAlmostEqual(float((row["hitbox_1_x"], row["hitbox_2_x"])[slot]), x, delta=1e-5)
                        size = float((row["hitbox_1_size"], row["hitbox_2_size"])[slot])
                        self.assertAlmostEqual(size, radius, delta=1e-6)
                        height = float((row["hitbox_1_y"], row["hitbox_2_y"])[slot])
                        if key == 1:
                            self.assertGreater(height - y, 0.00006)
                            self.assertLess(height - y, 0.00007)
                        else:
                            self.assertAlmostEqual(height, y, delta=1e-5)
                        self.assertGreater(min(abs(height - p[2]) for p in poses if p[0] != key), 0.00017)

    def test_selected_next_keys(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        target = melee.PlayerState(character=melee.Character.FOX)
        stage = melee.Stage.FINAL_DESTINATION
        for motion, ids in IDS.items():
            result = get_framedata(4, motion)
            self.assertIsNone(result.phase_data_error)
            self.assertEqual(tuple(g.hitbox_id for g in result.phase_hitboxes), ids)
            for group in result.phase_hitboxes:
                (phase,) = group.phases
                outer = (motion, group.hitbox_id) == (354, 0)
                self.assertEqual(phase.phase_id, f"{group.hitbox_id}:57:1")
                combat = phase.combat
                self.assertEqual((combat.damage, combat.element), (1, 8))
                self.assertEqual((combat.hits_grounded, combat.hits_aerial), (True, not outer))
                counters = range(1, 17) if motion in LOOPS else range(16, 19)
                if motion in LOOPS:
                    self.assertEqual([pose.frame for pose in phase.frames], list(range(2, 19)))
                    actor = stream.step(4, motion, 0, air=motion in AIR)
                    target.position.x = np.float32(-8)
                    target.on_ground = True
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 3)
                    self.assertNotIn(2, data.framedata[actor.character][actor.action])
                for raw in counters:
                    with self.subTest(motion=motion, phase=phase.phase_id, raw=raw):
                        actor = stream.step(4, motion, raw, air=motion in AIR)
                        actor.position.y = np.float32(1 if motion in AIR else 0)
                        self.assertEqual(actor.action_frame, raw + int(motion in LOOPS))
                        key = actor.action_frame + 1
                        target.position.x = np.float32(-8)
                        target.on_ground = True
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), key)
                        self.assertEqual(data.in_range(actor, target, stage), key)
                        target.on_ground = False
                        airborne = data.in_range(actor, target, stage, phase_id=phase.phase_id)
                        self.assertEqual(airborne, 0 if outer else key)
                        target.on_ground = True
                        target.position.x = np.float32(-1000)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                actor = stream.step(4, motion, 17 if motion in LOOPS else 19, air=motion in AIR)
                target.position.x = np.float32(-8)
                self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)

    def test_only_the_ground_only_slot_reaches_the_outer_target(self) -> None:
        actor = CounterStream().step(4, 354, 1)
        target = melee.PlayerState(character=melee.Character.FOX)
        target.position.x = np.float32(-24)
        data = melee.FrameData()
        for grounded in (False, True):
            target.on_ground = grounded
            args = actor, target, melee.Stage.FINAL_DESTINATION
            self.assertEqual(data.in_range(*args, phase_id="0:57:1"), 3 if grounded else 0)
            self.assertEqual(data.in_range(*args, phase_id="1:57:1"), 0)
            self.assertEqual(data.in_range(*args), 3)
