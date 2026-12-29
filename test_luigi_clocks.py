"""Offline checks for the four identity clocks in docs/sweetspot-roster-audit/luigi-clocks.md."""

import csv
import unittest
from collections import defaultdict
from importlib.resources import files
from itertools import permutations

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import HitboxSnapshot, get_framedata
from melee.bot.hitbox_phases import HitboxFrame

# Inclusive script windows and base damage in engine ID order, before any mid-pulse switch.
WINDOWS = {
    355: ((5, 5, (25,)), (6, 23, (1, 1))),
    356: ((5, 5, (20,)), (6, 23, (1, 1))),
    357: ((6, 29, (8, 8)), (43, 43, (12, 12, 12))),
    358: ((6, 29, (9, 9, 9)), (43, 43, (12, 12, 12))),
}


def luigi_at(stream: CounterStream, motion: int, raw: int) -> melee.PlayerState:
    air = motion in (356, 358) or (motion == 355 and raw >= 9)
    actor = stream.step(17, motion, raw, air=air)
    actor.facing = True
    return actor


def pose_error(slots: list[HitboxSnapshot], poses: list[HitboxFrame], motion: int) -> float:
    """Compare unordered slots, reflecting the aerial punch recording for this comparison only."""
    sign = -1 if motion == 356 else 1
    return min(
        max(
            max(abs(sign * slot.x - pose.x), abs(slot.y - pose.y), abs(slot.size - pose.radius))
            for slot, pose in zip(slots, order, strict=True)
        )
        for order in permutations(poses)
    )


class LuigiClockTests(unittest.TestCase):
    def test_public_counters_windows_and_recorded_neighbors(self) -> None:
        stream = CounterStream()
        source: dict[int, list[tuple[int, int]]] = defaultdict(list)
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as raw:
            for row in csv.DictReader(raw):
                if row["character"] == "17" and int(row["action"]) in WINDOWS:
                    count = sum(row[f"hitbox_{i}_status"] == "True" for i in range(1, 5))
                    source[int(row["action"])].append((int(row["frame"]), count))

        for motion, windows in WINDOWS.items():
            with self.subTest(motion=motion):
                result = get_framedata(17, motion)
                (summary,) = result.resolved_actions
                self.assertEqual(
                    (summary.first_hitbox_frame, summary.last_hitbox_frame), (windows[0][0], windows[-1][1])
                )
                self.assertCountEqual(
                    [
                        (g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage)
                        for g in result.phase_hitboxes
                        for p in g.phases
                    ],
                    [(i, start, end, value) for start, end, damage in windows for i, value in enumerate(damage)],
                )
                counts = {n: len(damage) for start, end, damage in windows for n in range(start, end + 1)}
                expected = [(n, counts.get(n, 0)) for n in range(1, 40 if motion < 357 else 80)]
                self.assertEqual(source[motion], expected)
                self.assertFalse(any(s.projectile or s.iasa for s in result.segments))
                recorded = {
                    n: [h for h in s.hitboxes if h.active]
                    for s in result.segments
                    for n in range(s.start_frame, s.end_frame + 1)
                }
                self.assertEqual([(n, len(slots)) for n, slots in recorded.items()], expected)
                poses: dict[int, list[HitboxFrame]] = defaultdict(list)
                for group in result.phase_hitboxes:
                    for phase in group.phases:
                        self.assertTrue(phase.combat.hits_aerial and phase.combat.hits_grounded)
                        if motion in (355, 356):
                            self.assertEqual(phase.spot, "sweet" if phase.start_frame == 5 else "sour")
                        self.assertEqual(
                            [p.frame for p in phase.frames], list(range(phase.start_frame, phase.end_frame + 1))
                        )
                        for pose in phase.frames:
                            poses[pose.frame].append(pose)
                for n, slots in recorded.items():
                    self.assertEqual(luigi_at(stream, motion, n).action_frame, n)
                    if slots:
                        self.assertLess(pose_error(slots, poses[n], motion), 0.00005)
                        for adjacent in (n - 1, n + 1):
                            if adjacent in poses and len(poses[adjacent]) == len(slots):
                                self.assertGreater(pose_error(slots, poses[adjacent], motion), 0.01)

    def test_next_pose_predictions(self) -> None:
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        size = data.characterdata[target.character]["size"]
        stream = CounterStream()
        for motion in WINDOWS:
            for group in get_framedata(17, motion).phase_hitboxes:
                for phase in group.phases:
                    with self.subTest(motion=motion, phase=phase.phase_id):
                        for pose in phase.frames:
                            actor = luigi_at(stream, motion, pose.frame - 1)
                            row = data.framedata[actor.character][actor.action][pose.frame]
                            target.position.x = np.float32(pose.x + row["locomotion_x"])
                            target.position.y = np.float32(pose.y + row["locomotion_y"] - size)
                            hit = data.in_range(actor, target, stage, phase_id=phase.phase_id)
                            self.assertEqual(hit, pose.frame)
                        actor = luigi_at(stream, motion, phase.end_frame)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                        actor = luigi_at(stream, motion, phase.start_frame - 1)
                        target.position.x = np.float32(1000)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
