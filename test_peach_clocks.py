"""Offline checks for docs/sweetspot-roster-audit/peach-clocks.md."""

import json
import unittest
from collections import defaultdict
from importlib.resources import files
from itertools import permutations

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import HitboxSnapshot, get_framedata, get_raw_framedata_csv
from melee.bot.hitbox_phases import HitboxFrame

# Engine ID, bone, inclusive public keys, damage and element.
RISE = (
    (0, 87, 6, 9, 5, 0),
    (1, 109, 6, 9, 5, 0),
    *((i, bone, k, k + 1, 1, 0) for k in range(10, 30, 2) for i, bone in ((0, 4), (1, 109))),
)
PHASES = {360: ((0, 4, 2, 10, 0, 11),), 361: RISE, 363: RISE, 369: ((0, 109, 10, 15, 3, 3),)}
TOLERANCE = {360: 1.1e-6, 361: 6.3e-6, 363: 1.1e-5, 369: 7.6e-5}


def peach_at(stream: CounterStream, motion: int, key: int) -> melee.PlayerState:
    return stream.step(9, motion, key - int(motion == 360), air=motion != 361 or key >= 8)


def pose_error(slots: list[HitboxSnapshot], poses: list[HitboxFrame]) -> float:
    """Compare sets without assuming a mapping between recorder slots and engine IDs."""
    return min(
        max(
            max(abs(slot.x - pose.x), abs(slot.y - pose.y), abs(slot.size - pose.radius))
            for slot, pose in zip(slots, order, strict=True)
        )
        for order in permutations(poses)
    )


class PeachClockTests(unittest.TestCase):
    def test_fresh_entries(self) -> None:
        stream = CounterStream()
        for startup, last in ((354, 21), (357, 31)):
            with self.subTest(startup=startup):
                self.assertEqual(stream.step(9, startup, last, air=startup == 357).action_frame, last)
                self.assertEqual(stream.step(9, 360, 0, air=True).action_frame, 1)
        for rise in (361, 363):
            self.assertEqual(stream.step(9, rise, 40, air=True).action_frame, 40)
            self.assertEqual(stream.step(9, 369, 1, air=True).action_frame, 1)
            self.assertEqual(stream.step(9, 369, 15, air=True).action_frame, 15)
            self.assertEqual(stream.step(9, 370, 0, air=True).action_frame, 1)

    def test_counters_and_movement(self) -> None:
        stream = CounterStream()
        dy: dict[int, list[float]] = {}
        for motion, last, first_hit, last_hit in (
            (360, 25, 1, 10),
            (361, 40, 6, 29),
            (363, 40, 2, 29),
            (369, 15, 10, 15),
        ):
            raw = get_raw_framedata_csv(9, motion)
            dy[motion] = [float(row["locomotion_y"]) for row in raw.rows]
            with self.subTest(motion=motion):
                result = get_framedata(9, motion)
                (summary,) = result.resolved_actions
                self.assertEqual(summary.total_frames, last)
                self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (first_hit, last_hit))
                self.assertEqual([int(row["frame"]) for row in raw.rows], list(range(1, last + 1)))
                for key, row in enumerate(raw.rows, 1):
                    self.assertEqual(peach_at(stream, motion, key).action_frame, key)
                    segment = next(s for s in result.segments if s.start_frame <= key <= s.end_frame)
                    self.assertEqual((segment.locomotion_x, segment.locomotion_y), (0, dy[motion][key - 1]))
                    self.assertEqual(float(row["locomotion_x"]), 0)
                    self.assertEqual(segment.projectile, (motion, key) == (363, 2))
                    self.assertEqual(row["projectile"], str(segment.projectile))
                    count = sum(start <= key <= end for _, _, start, end, _, _ in PHASES[motion])
                    count += int((motion, key) == (360, 1))
                    self.assertEqual(sum(h.active for h in segment.hitboxes), count)
                    self.assertEqual(sum(row[f"hitbox_{i}_status"] == "True" for i in range(1, 5)), count)
        for actual, expected in zip(dy[360], [3.92, 0.34, 0.26, 0.18, 0.10, 0.02] + [0.0] * 19, strict=True):
            self.assertAlmostEqual(actual, expected, delta=3e-7)
        for key, (ground, air) in enumerate(zip(dy[361], dy[363], strict=True), 1):
            self.assertEqual(ground > 0, 8 <= key <= 33)
            self.assertEqual(air > 0, 8 <= key <= 33)
            self.assertAlmostEqual(air, ground * 0.95, delta=2e-6)
        self.assertEqual(dy[369], [0.0] * 15)

    def test_public_phases_and_recorded_neighbors(self) -> None:
        with files("melee").joinpath("hitbox_catalog.json").open(encoding="utf-8") as source:
            catalog = json.load(source)["actions"]
        for motion, expected in PHASES.items():
            with self.subTest(motion=motion):
                result = get_framedata(9, motion)
                self.assertCountEqual(
                    [
                        (g.hitbox_id, g.bone_id, p.start_frame, p.end_frame, p.combat.damage, p.combat.element)
                        for g in result.phase_hitboxes
                        for p in g.phases
                    ],
                    expected,
                )
                poses: dict[int, list[HitboxFrame]] = defaultdict(list)
                for group, stored in zip(result.phase_hitboxes, catalog[f"9:{motion}"], strict=True):
                    for phase, old in zip(group.phases, stored["phases"], strict=True):
                        self.assertEqual(phase.phase_id, old["phase_id"])
                        self.assertEqual(
                            [p.frame for p in phase.frames], list(range(phase.start_frame, phase.end_frame + 1))
                        )
                        self.assertEqual(
                            [[p.frame - int(motion == 360), p.x, p.y, p.z, p.radius] for p in phase.frames],
                            old["frames"],
                        )
                        for pose in phase.frames:
                            poses[pose.frame].append(pose)
                for segment in result.segments:
                    slots = [h for h in segment.hitboxes if h.active]
                    if not slots:
                        continue
                    for key in range(segment.start_frame, segment.end_frame + 1):
                        if (motion, key) == (360, 1):
                            self.assertNotIn(1, poses)
                            self.assertGreater(min(pose_error(slots, group) for group in poses.values()), 0.058)
                            continue
                        self.assertLess(pose_error(slots, poses[key]), TOLERANCE[motion])
                        for adjacent in (key - 1, key + 1):
                            if adjacent in poses:
                                self.assertGreater(pose_error(slots, poses[adjacent]), 0.063)

    def test_selected_next_keys(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        size = data.characterdata[target.character]["size"]
        gravity = data.characterdata[melee.Character.PEACH]["Gravity"]
        for motion in PHASES:
            raw = get_raw_framedata_csv(9, motion).rows
            for group in get_framedata(9, motion).phase_hitboxes:
                for phase in group.phases:
                    with self.subTest(motion=motion, phase=phase.phase_id):
                        for pose in phase.frames:
                            key = pose.frame
                            self.assertGreaterEqual(key, 2)
                            actor = peach_at(stream, motion, key - 1)
                            self.assertEqual(actor.action_frame, key - 1)
                            actor.facing = True
                            actor.position.y = np.float32(0 if actor.on_ground else 20)
                            rise = float(raw[key - 1]["locomotion_y"])
                            if not actor.on_ground and not rise:
                                rise = -gravity
                            edge = actor.position.y + rise + pose.y + pose.radius
                            target.position.x = np.float32(pose.x)
                            target.position.y = np.float32(edge - 0.001)
                            self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), key)
                            self.assertEqual(data.in_range(actor, target, stage), key)
                            target.position.y = np.float32(edge + 0.001)
                            self.assertNotEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), key)
                        actor = peach_at(stream, motion, phase.end_frame)
                        actor.facing = True
                        target.position.y = np.float32(phase.frames[-1].y - size)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                        actor = peach_at(stream, motion, phase.start_frame - 1)
                        target.position.x = np.float32(1000)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
