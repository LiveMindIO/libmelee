"""Offline checks for docs/sweetspot-roster-audit/falcon-clocks.md."""

import unittest
from collections import Counter
from itertools import permutations

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import HitboxSnapshot, get_framedata
from melee.bot.hitbox_phases import HitboxFrame

# Engine ID, inclusive static keys, create damage. Search activation ends before the poses do.
PUNCH = ((0, 52, 56, 27), (1, 52, 56, 25), (2, 52, 56, 23))
WARLOCK = ((0, 70, 72, 30), (1, 70, 72, 32), (2, 70, 72, 34))
GROUND_SEARCH = tuple((i, 15, 79, 0) for i in range(3))
AIR_SEARCH = tuple((i, 18, 79, 0) for i in range(3))
CATCH = ((0, 13, 33, 1), (1, 13, 13, 1))
GROUND_KICK = tuple(
    (i, start, end, damage) for i in (0, 1) for start, end, damage in ((14, 16, 15), (17, 24, 12), (25, 32, 9))
)
AIR_KICK = tuple(
    (i, start, end, damage) for i in (1, 2) for start, end, damage in ((15, 17, 15), (18, 25, 13), (26, 29, 11))
)

# Last CSV key and independently replayed phases.
CASES = {
    (2, 347): (99, PUNCH),
    (2, 348): (99, PUNCH),
    (2, 349): (79, GROUND_SEARCH),
    (2, 351): (74, AIR_SEARCH),
    (2, 353): (64, CATCH),
    (2, 354): (64, CATCH),
    (2, 357): (39, GROUND_KICK),
    (2, 359): (29, AIR_KICK),
    (25, 347): (119, WARLOCK),
    (25, 348): (113, WARLOCK),
    (25, 349): (79, GROUND_SEARCH),
    (25, 351): (75, AIR_SEARCH),
    (25, 353): (64, CATCH),
    (25, 354): (64, CATCH),
    (25, 357): (39, ((0, 14, 34, 15), (1, 14, 34, 15))),
    (25, 359): (29, ((0, 15, 29, 14), (1, 15, 29, 14))),
}


def pose_error(slots: list[HitboxSnapshot], poses: list[HitboxFrame], fighter: int) -> float:
    """Allow extra CSV slots and exclude Ganondorf's zeroed third X (062ed4f)."""
    return min(
        max(
            max(
                abs(slot.size - pose.radius),
                abs(slot.y - pose.y),
                0 if fighter == 25 and slot.index == 3 else abs(slot.x - pose.x),
            )
            for slot, pose in zip(order, poses, strict=True)
        )
        for order in permutations(slots, len(poses))
    )


class FalconClockTests(unittest.TestCase):
    def test_fresh_counters_phases_and_recorded_boundaries(self) -> None:
        stream = CounterStream()
        for (fighter, action), (last, phases) in CASES.items():
            with self.subTest(fighter=fighter, action=action):
                result = get_framedata(fighter, action)
                self.assertCountEqual(
                    [
                        (g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage)
                        for g in result.phase_hitboxes
                        for p in g.phases
                    ],
                    phases,
                )
                counts = Counter(t for _, lo, hi, _ in phases for t in range(lo, hi + 1))
                for t in range(1, max(last, max(counts)) + 1):
                    air = action in (348, 351, 354, 359) or (action == 353 and t >= 14)
                    self.assertEqual(stream.step(fighter, action, t, air=air).action_frame, t)

                # CSV includes the fighter-disabled kick slot. Commit 4c7620a edited both ground searches.
                if action == 357:
                    counts = Counter({t: n + 1 for t, n in counts.items()})
                if action == 349:
                    counts = Counter(dict.fromkeys(range(15, 35), 3 if fighter == 2 else 2))
                recorded = {
                    t: sum(slot.active for slot in segment.hitboxes)
                    for segment in result.segments
                    for t in range(segment.start_frame, segment.end_frame + 1)
                }
                self.assertEqual(recorded, {t: counts[t] for t in range(1, last + 1)})
                (summary,) = result.resolved_actions
                self.assertEqual(
                    (summary.first_hitbox_frame, summary.last_hitbox_frame), (min(counts), min(last, max(counts)))
                )

    def test_neutral_switch_carries_counter_in_both_directions(self) -> None:
        stream = CounterStream()
        for fighter, first, clear in ((2, 52, 57), (25, 70, 73)):
            for source, target in ((347, 348), (348, 347)):
                for switch in range(first - 1, clear + 1):
                    for t in range(switch - 1, clear + 2):
                        motion = source if t < switch else target
                        self.assertEqual(stream.step(fighter, motion, t, air=motion == 348).action_frame, t)

    def test_punch_and_kick_pose_keys_exclude_adjacent_samples(self) -> None:
        for fighter, action in CASES:
            if action not in (347, 348, 357, 359):
                continue
            result = get_framedata(fighter, action)
            poses: dict[int, list[HitboxFrame]] = {}
            for group in result.phase_hitboxes:
                for phase in group.phases:
                    for pose in phase.frames:
                        poses.setdefault(pose.frame, []).append(pose)
            for segment in result.segments:
                slots = [s for s in segment.hitboxes if s.active]
                if slots:
                    for t in range(segment.start_frame, segment.end_frame + 1):
                        with self.subTest(fighter=fighter, action=action, frame=t):
                            self.assertLess(pose_error(slots, poses[t], fighter), 0.00003)
                            for neighbor in (t - 1, t + 1):
                                if neighbor in poses:
                                    self.assertGreater(pose_error(slots, poses[neighbor], fighter), 0.0006)

    def test_selected_next_keys_on_uninterrupted_paths(self) -> None:
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        size = data.characterdata[target.character]["size"]
        for (fighter, action), (last, _) in CASES.items():
            actor = melee.PlayerState(
                character=melee.Character(fighter), action=melee.Action(action), facing=True, on_ground=True
            )
            rows = data.framedata[actor.character][actor.action]
            for group in get_framedata(fighter, action).phase_hitboxes:
                for phase in group.phases:
                    with self.subTest(fighter=fighter, action=action, phase=phase.phase_id):
                        self.assertEqual(
                            [p.frame for p in phase.frames], list(range(phase.start_frame, phase.end_frame + 1))
                        )
                        for pose in phase.frames:
                            actor.action_frame = pose.frame - 1
                            self.assertIn(pose.frame, rows)
                            row = rows[pose.frame]
                            target.position.x = np.float32(pose.x + row["locomotion_x"])
                            target.position.y = np.float32(pose.y + row["locomotion_y"] - size)
                            self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), pose.frame)
                            if action in (349, 351) and pose.frame == 35:
                                # The static slot outlasts the native detection window.
                                self.assertEqual(data.in_range(actor, target, stage), 0 if action == 349 else 35)
                                break
                            if action in (353, 354) and group.hitbox_id == 1:
                                target.on_ground = False
                                self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                                target.on_ground = True
                        actor.action_frame = min(last, phase.end_frame)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                        actor.action_frame = phase.start_frame - 1
                        target.position.x = np.float32(1000)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
            self.assertEqual(set(rows), set(range(1, last + 1)))
