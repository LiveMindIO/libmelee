"""Offline checks for docs/sweetspot-roster-audit/link-clocks.md."""

import unittest
from itertools import permutations

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import HitboxSnapshot, get_framedata, get_raw_framedata_csv
from melee.bot.hitbox_phases import HitboxFrame, HitboxPhaseError
from melee.enums import AttackState

# Inclusive create windows from ordered waits. Ground clears and recreates on the same tick.
AIR = ((8, 13), (16, 20), (22, 27), (31, 37), (46, 50))
GROUND = (*((start, start + 2) for start in range(8, 44, 3)), (44, 44))
BONES = {(6, 357): (26, 26, 23, 51), (20, 356): (0, 0, 0, 0), (20, 357): (28, 28, 25, 53)}
LAUNCH = {6: 2.30, 20: 2.31}
STAGE = melee.Stage.FINAL_DESTINATION


def damage(fighter: int, motion: int, start: int, slot: int) -> int:
    if motion == 356:
        return 3 if start == 44 else 1
    if start in (8, 46):
        return (4, 6, 6, 6)[slot] if fighter == 6 else 3
    return 2


def pose_error(slots: tuple[HitboxSnapshot, ...], poses: list[HitboxFrame]) -> float:
    """CSV slot order is independent of engine IDs. Commit 062ed4f zeroed third-slot X."""
    return min(
        max(
            max(abs(s.size - p.radius), abs(s.y - p.y), 0 if s.index == 3 else abs(s.x - p.x))
            for s, p in zip(order, poses, strict=True)
        )
        for order in permutations(slots)
    )


def attacker(stream: CounterStream, fighter: int, motion: int, raw: int) -> melee.PlayerState:
    actor = stream.step(fighter, motion, raw, air=motion == 357)
    actor.facing = True
    if motion == 357:
        actor.position.y = np.float32(30)
        actor.speed_y_self = LAUNCH[fighter] - 0.055 * raw
    return actor


class LinkClockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = melee.FrameData()

    def test_fresh_counters_csv_activity_and_movement(self) -> None:
        stream = CounterStream()
        for fighter, motion in BONES:
            with self.subTest(fighter=fighter, motion=motion):
                air = motion == 357
                runs = AIR if air else ((8, 44),)
                active = {t for first, last in runs for t in range(first, last + 1)}
                result = get_framedata(fighter, motion)
                (summary,) = result.resolved_actions
                self.assertEqual((summary.total_frames, summary.iasa_frame), (79, 79))
                self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (8, max(active)))
                self.assertCountEqual(
                    [(r.hitbox_index, r.start_frame, r.end_frame) for r in summary.hitbox_active_ranges],
                    [(i, lo, hi) for i in range(1, 5) for lo, hi in runs],
                )
                raw = get_raw_framedata_csv(fighter, motion)
                self.assertFalse(raw.truncated)
                self.assertEqual([int(row["frame"]) for row in raw.rows], list(range(1, 80)))
                rows = self.data.framedata[melee.Character(fighter)][melee.Action(motion)]
                self.assertEqual(set(rows), set(range(1, 80)))
                segments = [s for s in result.segments for _ in range(s.start_frame, s.end_frame + 1)]
                for t, (row, segment) in enumerate(zip(raw.rows, segments, strict=True), 1):
                    player = stream.step(fighter, motion, t, air=air)
                    self.assertEqual((player.action_frame, player.on_ground), (t, not air))
                    statuses = (
                        row["hitbox_1_status"],
                        row["hitbox_2_status"],
                        row["hitbox_3_status"],
                        row["hitbox_4_status"],
                    )
                    self.assertEqual(statuses, (str(t in active),) * 4)
                    self.assertEqual(tuple(s.active for s in segment.hitboxes), (t in active,) * 4)
                    self.assertFalse(segment.projectile or segment.iasa or segment.facing_changed)
                    self.assertEqual(float(row["locomotion_x"]), 0)
                    dy = float(row["locomotion_y"])
                    self.assertEqual(rows[t]["locomotion_y"], dy)
                    self.assertAlmostEqual(dy, max(0, LAUNCH[fighter] - 0.055 * t) if air else 0, delta=0.000003)
                    self.assertAlmostEqual(segment.locomotion_y, dy, delta=0.000001)
                if air:
                    self.assertEqual(segments[13].attack_state, AttackState.ATTACKING)
                    self.assertEqual(max(t for t in rows if rows[t]["locomotion_y"] > 0), 41 if fighter == 6 else 42)

    def test_legacy_hitbox_count_is_separate_from_script_pulses(self) -> None:
        for fighter, motion in BONES:
            count = self.data.hitbox_count(melee.Character(fighter), melee.Action(motion))
            self.assertEqual(count, 10 if motion == 356 else 5)

    def test_script_phases_and_neighboring_poses(self) -> None:
        for (fighter, motion), bones in BONES.items():
            with self.subTest(fighter=fighter, motion=motion):
                windows = AIR if motion == 357 else GROUND
                result = get_framedata(fighter, motion)
                self.assertCountEqual([(g.hitbox_id, g.bone_id) for g in result.phase_hitboxes], enumerate(bones))
                poses: dict[int, list[HitboxFrame]] = {}
                for group in result.phase_hitboxes:
                    i = group.hitbox_id
                    for n, (phase, (lo, hi)) in enumerate(zip(group.phases, windows, strict=True), 1):
                        self.assertEqual(phase.phase_id, f"{i}:{bones[i]}:{n}")
                        self.assertEqual((phase.start_frame, phase.end_frame), (lo, hi))
                        self.assertEqual([p.frame for p in phase.frames], list(range(lo, hi + 1)))
                        self.assertEqual((phase.spot, phase.label), (None, None))
                        self.assertEqual(phase.combat.damage, damage(fighter, motion, lo, i))
                        self.assertEqual(phase.combat.hit_group, 0)
                        self.assertTrue(phase.combat.hits_grounded and phase.combat.hits_aerial)
                        for pose in phase.frames:
                            poses.setdefault(pose.frame, []).append(pose)
                for segment in result.segments:
                    for t in range(segment.start_frame, segment.end_frame + 1):
                        if t not in poses:
                            continue
                        self.assertEqual(segment.hitboxes[2].x, 0)
                        self.assertLess(pose_error(segment.hitboxes, poses[t]), 0.00025)
                        for neighbor in (t - 1, t + 1):
                            if neighbor in poses:
                                error = pose_error(segment.hitboxes, poses[neighbor])
                                if motion == 356 and max(t, neighbor) < 44:
                                    self.assertLess(error, 0.00004)
                                else:
                                    self.assertGreater(error, 1.36)

    def test_selected_next_keys_against_fixed_target(self) -> None:
        data = self.data
        stream = CounterStream()
        for (fighter, motion), bones in BONES.items():
            target = melee.PlayerState(character=melee.Character.FOX, on_ground=motion == 356)
            target.position.y = np.float32(30 if motion == 357 else 0)
            for i, bone in enumerate(bones):
                for n, (lo, hi) in enumerate(AIR if motion == 357 else GROUND, 1):
                    phase = f"{i}:{bone}:{n}"
                    with self.subTest(fighter=fighter, motion=motion, phase=phase):
                        for raw in range(lo - 2, hi):
                            actor = attacker(stream, fighter, motion, raw)
                            self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase), max(lo, raw + 1))
                        expired = attacker(stream, fighter, motion, hi)
                        self.assertEqual(data.in_range(expired, target, STAGE, phase_id=phase), 0)
                        before = attacker(stream, fighter, motion, lo - 1)
                        target.position.x = np.float32(1000)
                        self.assertEqual(data.in_range(before, target, STAGE, phase_id=phase), 0)
                        target.position.x = np.float32(0)
            with self.assertRaises(HitboxPhaseError):
                data.in_range(attacker(stream, fighter, motion, 7), target, STAGE, spot="sweet")

    def test_vertical_contact_at_rise_and_descent(self) -> None:
        data = self.data
        stream = CounterStream()
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        # Independent ID 0 pose samples (X, Y + radius), with the nominal special gravity.
        for fighter, end, phase, x, top in (
            (6, 13, "0:26:1", -8.142350, 15.448163),
            (20, 13, "0:28:1", -6.865832, 13.669405),
            (6, 50, "0:26:5", 0.810812, 25.204165),
            (20, 50, "0:28:5", 0.547071, 21.147943),
        ):
            with self.subTest(fighter=fighter, end=end):
                actor = attacker(stream, fighter, 357, end - 1)
                target.position.x = np.float32(x)
                boundary = 30 + LAUNCH[fighter] - 0.055 * end + top
                # On descent the generic gravity step puts the predicted center 0.055 lower.
                for offset, expected in ((-0.07, end), (-0.02, end if end == 13 else 0), (0.02, 0)):
                    target.position.y = np.float32(boundary + offset)
                    self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase), expected)

    def test_horizontal_speed_only_moves_the_zero_locomotion_probe(self) -> None:
        stream = CounterStream()
        # Fox just outside ID 0 at rest. On the rising frames the recorded Y also suppresses X drift.
        for fighter, motion, end, phase, x, y in (
            (20, 356, 44, "0:0:13", 25.67, 0),
            (6, 357, 13, "0:26:1", 8.52605, 30.564763),
            (20, 357, 13, "0:28:1", 10.583768, 29.014805),
        ):
            with self.subTest(fighter=fighter, motion=motion):
                actor = attacker(stream, fighter, motion, end - 1)
                target = melee.PlayerState(character=melee.Character.FOX, on_ground=motion == 356)
                target.position.x = np.float32(x)
                target.position.y = np.float32(y)
                self.assertEqual(self.data.in_range(actor, target, STAGE, phase_id=phase), 0)
                if motion == 356:
                    actor.speed_ground_x_self = 0.5
                else:
                    actor.speed_air_x_self = 0.5
                self.assertEqual(self.data.in_range(actor, target, STAGE, phase_id=phase), end if motion == 356 else 0)
                target.position.x = np.float32(x - 0.4)
                self.assertEqual(self.data.in_range(actor, target, STAGE, phase_id=phase), end)

    def test_ground_finisher_csv_and_selected_geometry_diverge(self) -> None:
        data = self.data
        actor = attacker(CounterStream(), 20, 356, 43)
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        target.position.y = np.float32(9.75)
        self.assertEqual(data.in_range(actor, target, STAGE), 44)
        self.assertEqual([data.in_range(actor, target, STAGE, hitbox_id=i) for i in range(4)], [0] * 4)

    def test_ground_loss_preserves_counter_but_lookup_has_only_fresh_air_slots(self) -> None:
        stream = CounterStream()
        for fighter in (6, 20):
            for motion, raw in ((356, 13), (357, 14), (357, 14), (357, 15), (357, 16)):
                self.assertEqual(stream.step(fighter, motion, raw, air=motion == 357).action_frame, raw)
            for motion, expected in ((356, [5, 5, 5, 15] if fighter == 6 else [1] * 4), (357, [])):
                groups = get_framedata(fighter, motion).phase_hitboxes
                slots = [p.combat.damage for g in groups for p in g.phases if p.start_frame <= 14 <= p.end_frame]
                self.assertEqual(slots, expected)
