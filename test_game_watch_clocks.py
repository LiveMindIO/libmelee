"""Offline checks for the entry paths in docs/sweetspot-roster-audit/game-watch-clocks.md."""

import csv
import json
import unittest
from importlib.resources import files

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata


def fresh_windows(motion: int) -> tuple[tuple[int, int], ...]:
    """Inclusive fighter-slot intervals from the ordered create and clear commands."""
    if motion in (353, 354):
        return ((18, 21),)
    if motion in (359, 368):
        return tuple((start, start + 2) for start in range(16, 28, 3))
    if motion in (373, 374):
        return ((1, 37),)
    return ((16, 29),)


class GameWatchClockTests(unittest.TestCase):
    def setUp(self) -> None:
        self.stream = CounterStream()

    def check_packet(self, motion: int, raw: int) -> None:
        air = motion == 354 or 364 <= motion <= 372 or motion == 374
        player = self.stream.step(24, motion, raw, air=air)
        self.assertEqual(player.on_ground, not air)
        self.assertEqual(player.action_frame, raw)

    def test_fresh_counters_and_complete_csv_coverage(self):
        source = {motion: [] for motion in range(353, 375)}
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as stream:
            for row in csv.DictReader(stream):
                if row["character"] == "24" and int(row["action"]) in source:
                    slots = sum(row[f"hitbox_{i}_status"] == "True" for i in range(1, 5))
                    source[int(row["action"])].append((int(row["frame"]), slots, row["projectile"] == "True"))
        for motion in range(353, 375):
            with self.subTest(motion=motion):
                end = 39 if motion >= 373 else 49
                recorded = 27 if motion == 354 else end
                for raw in range(1, end + 1):
                    self.check_packet(motion, raw)
                judge = 355 <= motion <= 372
                marker = 16 if judge else 18 if motion < 355 else None
                windows = fresh_windows(motion)
                active = {f for a, b in windows for f in range(a, b + 1)}
                slots = 2 if judge else 1
                expected = [
                    (frame, slots if frame in active else 0, frame == marker) for frame in range(1, recorded + 1)
                ]
                self.assertEqual(source[motion], expected)
                result = get_framedata(24, motion)
                self.assertEqual(
                    [
                        (f, sum(h.active for h in s.hitboxes), s.projectile)
                        for s in result.segments
                        for f in range(s.start_frame, s.end_frame + 1)
                    ],
                    expected,
                )
                self.assertFalse(any(s.iasa for s in result.segments))
                (summary,) = result.resolved_actions
                self.assertEqual((summary.total_frames, summary.iasa_frame), (recorded, recorded))
                self.assertEqual(
                    (summary.first_hitbox_frame, summary.last_hitbox_frame), (windows[0][0], windows[-1][1])
                )

    def test_source_and_public_phases_preserve_each_roll_and_recreation(self):
        catalog = json.loads(files("melee").joinpath("hitbox_catalog.json").read_text(encoding="utf-8"))
        damages = (2, 4, 6, 8, 3, 12, 14, 4, 32)
        for motion in range(353, 375):
            with self.subTest(motion=motion):
                judge = 355 <= motion <= 372
                damage = damages[(motion - 355) % 9] if judge else 5 if motion < 355 else 6
                expected = [
                    (slot, 17 if judge else 0, first, last, damage, list(range(first, last + 1)))
                    for slot in range(2 if judge else 1)
                    for first, last in fresh_windows(motion)
                ]
                self.assertEqual(
                    [
                        (
                            g["hitbox_id"],
                            g["bone_id"],
                            p["start_frame"],
                            p["end_frame"],
                            p["combat"]["damage"],
                            [f[0] for f in p["frames"]],
                        )
                        for g in catalog["actions"][f"24:{motion}"]
                        for p in g["phases"]
                    ],
                    expected,
                )
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            p.start_frame,
                            p.end_frame,
                            p.combat.damage,
                            [f.frame for f in p.frames],
                        )
                        for g in get_framedata(24, motion).phase_hitboxes
                        for p in g.phases
                    ],
                    expected,
                )

    def test_chef_rewind_can_carry_a_slot_across_identical_public_keys(self):
        # The motion change skips hit clearing and seeks past earlier fighter commands.
        for motion in (353, 354):
            result = get_framedata(24, motion)
            fresh = {f.frame for g in result.phase_hitboxes for p in g.phases for f in p.frames}
            for trigger in range(20, 36):
                with self.subTest(motion=motion, trigger=trigger):
                    self.check_packet(motion, trigger - 1)
                    self.check_packet(motion, 3)
                    enabled = False
                    replay = set()
                    for raw in (*range(1, trigger + 1), *range(3, 23)):
                        if raw == 18:
                            enabled = True
                        if raw == 22:
                            enabled = False
                        if raw == 3:
                            replay.clear()
                        if enabled:
                            replay.add(raw)
                    self.assertEqual(replay - fresh, set(range(3, 18)) if trigger < 22 else set())
                    self.assertTrue(fresh <= replay)

    def check_first_fresh_rapid_jab(self, plain_by_start: dict[int, int]) -> None:
        """First pulse before any wrap; see rapid-loop-timers.md."""
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        players = [self.stream.step(24, 343, raw) for raw in range(8)]
        self.assertEqual([p.action_frame for p in players], list(range(1, 9)))
        result = get_framedata(24, 343)
        self.assertIsNone(result.phase_data_error)
        (summary,) = result.resolved_actions
        self.assertEqual(
            [(r.hitbox_index, r.start_frame, r.end_frame) for r in summary.hitbox_active_ranges],
            [(1, 5, 7), (2, 5, 7), (3, 5, 7)],
        )
        self.assertEqual([g.hitbox_id for g in result.phase_hitboxes], [0, 1, 2])
        for group, phase_id in zip(result.phase_hitboxes, ("0:32:1", "1:32:1", "2:26:1"), strict=True):
            phase = group.phases[0]
            self.assertEqual((phase.phase_id, phase.combat.damage), (phase_id, 3))
            self.assertEqual((phase.start_frame, phase.end_frame), (6, 8))
            positions = {pose.frame: pose.x for pose in phase.frames}
            self.assertEqual(list(positions), [6, 7, 8])
            for start, plain in plain_by_start.items():
                with self.subTest(phase=phase_id, start=start):
                    actor = players[start - 1]
                    self.assertTrue(actor.on_ground)
                    actor.facing = True
                    rows = data.framedata[actor.character][actor.action]
                    self.assertIn(start, rows)
                    self.assertIn(start + 1, rows)
                    target.position.x = np.float32(positions[start + 1])
                    self.assertEqual(data.in_range(actor, target, stage), plain)
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=phase_id), start + 1)
                    target.position.x = np.float32(1000)
                    self.assertEqual(data.in_range(actor, target, stage), 0)
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=phase_id), 0)

    def test_first_fresh_rapid_jab_next_keys(self) -> None:
        self.check_first_fresh_rapid_jab({5: 6, 6: 7})

    def test_first_fresh_rapid_jab_last_pose_disagrees_with_csv(self) -> None:
        self.check_first_fresh_rapid_jab({7: 0})
