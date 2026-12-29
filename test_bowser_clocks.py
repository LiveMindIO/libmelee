"""Offline checks for docs/sweetspot-roster-audit/bowser-clocks.md."""

import unittest

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv

Window = tuple[int, int, tuple[int, ...]]


def spin(opening: int, middle: int, late: int, slots: int) -> tuple[Window, ...]:
    return (
        (5, 6, (opening,) * slots),
        *((start, start + 3, (middle if start < 27 else late,) * slots) for start in range(7, 47, 4)),
    )


# Last historical CSV key, inclusive script windows and base damage in engine ID order.
SIDE = ((16, 18, (8, 8, 12, 10)),)
CASES: dict[int, tuple[int, tuple[Window, ...]]] = {
    347: (59, SIDE),
    353: (59, SIDE),
    359: (79, spin(13, 5, 3, 2)),
    360: (49, spin(10, 3, 2, 1)),
    362: (32, ((32, 32, (21,)),)),
    363: (59, ((1, 1, (8,)),)),
}
AIR = (353, 360, 361, 362)


def bowser_at(stream: CounterStream, motion: int, raw: int) -> melee.PlayerState:
    actor = stream.step(5, motion, raw, air=motion in AIR)
    actor.facing = True
    if motion in AIR:
        actor.position.y = np.float32(30)
    return actor


class BowserClockTests(unittest.TestCase):
    def test_fresh_counters_switches_and_landing_reset(self) -> None:
        stream = CounterStream()
        for motion, (last, _) in CASES.items():
            with self.subTest(motion=motion):
                counters = range(3) if motion == 363 else range(1, last + 1)
                for raw in counters:
                    actor = stream.step(5, motion, raw, air=motion in AIR)
                    self.assertEqual(
                        (actor.action_frame, actor.on_ground), (raw + int(motion == 363), motion not in AIR)
                    )

        for ground, air, keys in ((347, 353, (15, 16, 18, 19)), (359, 360, (4, 5, 6, 7, 26, 27, 46, 47))):
            for source, dest in ((ground, air), (air, ground)):
                for key in keys:
                    with self.subTest(source=source, dest=dest, key=key):
                        stream.step(5, source, key - 1, air=source == air)
                        for raw in (key, key, key + 1):
                            self.assertEqual(stream.step(5, dest, raw, air=dest == air).action_frame, raw)

        for motion, raw, public in (
            (361, 39, 39),
            (362, 30, 30),
            (362, 31, 31),
            (362, 32, 32),
            (363, 0, 1),
            (363, 1, 2),
        ):
            self.assertEqual(stream.step(5, motion, raw, air=motion in AIR).action_frame, public)

    def test_raw_rows_and_public_boundaries(self) -> None:
        for motion, (last, windows) in CASES.items():
            with self.subTest(motion=motion):
                slots = {t: tuple(range(1, len(damage) + 1)) for lo, hi, damage in windows for t in range(lo, hi + 1)}
                raw = get_raw_framedata_csv(5, motion)
                self.assertFalse(raw.truncated)
                order = [30, 31, 32, *range(1, 30)] if motion == 362 else list(range(1, last + 1))
                self.assertEqual([int(r["frame"]) for r in raw.rows], order)
                for row in raw.rows:
                    statuses = (
                        row["hitbox_1_status"],
                        row["hitbox_2_status"],
                        row["hitbox_3_status"],
                        row["hitbox_4_status"],
                    )
                    enabled = tuple(i for i, status in enumerate(statuses, 1) if status == "True")
                    self.assertEqual(enabled, slots.get(int(row["frame"]), ()))
                    self.assertEqual((row["iasa"], row["projectile"]), ("False", "False"))

                result = get_framedata(5, motion)
                (summary,) = result.resolved_actions
                self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (min(slots), max(slots)))
                self.assertFalse(any(s.iasa or s.projectile for s in result.segments))
                public = {
                    t: tuple(h.index for h in s.hitboxes if h.active)
                    for s in result.segments
                    for t in range(s.start_frame, s.end_frame + 1)
                }
                self.assertEqual({t: ids for t, ids in public.items() if ids}, slots)
                if motion == 363:
                    self.assertEqual(float(raw.rows[0]["locomotion_y"]), 1.6997118)
                    self.assertTrue(all(float(r["locomotion_y"]) == 0 for r in raw.rows[1:]))
                    self.assertEqual(public[1], (1,))
                else:
                    self.assertEqual(list(public), list(range(1, last + 1)))
                    self.assertEqual(summary.total_frames, last)

        self.assertFalse(get_raw_framedata_csv(5, 362, frame_start=33).rows)
        startup = get_framedata(5, 361)
        self.assertEqual(startup.resolved_actions[0].total_frames, 39)
        self.assertFalse(startup.phase_hitboxes)
        self.assertFalse(any(h.active for s in startup.segments for h in s.hitboxes))

    def test_phase_replacements_and_target_masks(self) -> None:
        for motion, (_, windows) in CASES.items():
            with self.subTest(motion=motion):
                result = get_framedata(5, motion)
                self.assertIsNone(result.phase_data_error)
                self.assertCountEqual(
                    [
                        (g.hitbox_id, g.bone_id, p.phase_id, p.start_frame, p.end_frame, p.combat.damage)
                        for g in result.phase_hitboxes
                        for p in g.phases
                    ],
                    [
                        (i, 0, f"{i}:0:{ordinal}", lo, hi, value)
                        for ordinal, (lo, hi, damage) in enumerate(windows, 1)
                        for i, value in enumerate(damage)
                    ],
                )
                samples = {t: s.hitboxes for s in result.segments for t in range(s.start_frame, s.end_frame + 1)}
                for group in result.phase_hitboxes:
                    side = motion in (347, 353)
                    ground = not (side and group.hitbox_id == 0)
                    air = motion != 363 and not (side and group.hitbox_id == 1)
                    for phase in group.phases:
                        self.assertEqual((phase.combat.hits_grounded, phase.combat.hits_aerial), (ground, air))
                        self.assertEqual(
                            [p.frame for p in phase.frames], list(range(phase.start_frame, phase.end_frame + 1))
                        )
                        for pose in phase.frames:
                            slot = samples[pose.frame][group.hitbox_id]
                            self.assertAlmostEqual(slot.size, pose.radius, delta=0.000001)
                            self.assertAlmostEqual(slot.y, pose.y, delta=0.00031)
                            if side and group.hitbox_id == 2:
                                self.assertEqual(slot.x, 0)
                                self.assertAlmostEqual(pose.x, 10.78056, delta=0.000001)
                            else:
                                self.assertAlmostEqual(slot.x, pose.x, delta=0.000003)

    def test_zeroed_third_csv_slot_changes_side_reach(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        target.position.x = np.float32(-10)
        for motion in (347, 353):
            actor = bowser_at(stream, motion, 15)
            actor.position.y = np.float32(1 if motion == 353 else 0)
            self.assertEqual(data.in_range(actor, target, stage), 16)
            for slot in range(4):
                self.assertEqual(data.in_range(actor, target, stage, phase_id=f"{slot}:0:1"), 0)

    def test_selected_next_keys(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX)
        size = data.characterdata[target.character]["size"]
        for motion in (347, 353, 359, 360, 362):
            rows = data.framedata[melee.Character.BOWSER][melee.Action(motion)]
            for group in get_framedata(5, motion).phase_hitboxes:
                for phase in group.phases:
                    with self.subTest(motion=motion, phase=phase.phase_id):
                        for pose in phase.frames:
                            actor = bowser_at(stream, motion, pose.frame - 1)
                            self.assertEqual(actor.action_frame, pose.frame - 1)
                            self.assertIn(actor.action_frame, rows)
                            self.assertIn(pose.frame, rows)
                            row = rows[pose.frame]
                            target.on_ground = not phase.combat.hits_aerial
                            target.position.x = np.float32(pose.x + row["locomotion_x"])
                            target.position.y = np.float32(actor.position.y + pose.y + row["locomotion_y"] - size)
                            self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), pose.frame)
                            self.assertEqual(data.in_range(actor, target, stage), pose.frame)
                            if not (phase.combat.hits_grounded and phase.combat.hits_aerial):
                                target.on_ground = not target.on_ground
                                self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                                target.on_ground = not target.on_ground
                        end = bowser_at(stream, motion, phase.end_frame)
                        self.assertEqual(data.in_range(end, target, stage, phase_id=phase.phase_id), 0)
                        if phase is group.phases[-1]:
                            self.assertEqual(data.in_range(end, target, stage), 0)
                        before = bowser_at(stream, motion, phase.start_frame - 1)
                        target.position.x = np.float32(1000)
                        self.assertEqual(data.in_range(before, target, stage, phase_id=phase.phase_id), 0)
            self.assertEqual(set(rows), set(range(1, CASES[motion][0] + 1)))

    def test_landing_is_entry_only(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        (group,) = get_framedata(5, 363).phase_hitboxes
        (phase,) = group.phases
        (pose,) = phase.frames
        target.position.x = np.float32(pose.x)
        target.position.y = np.float32(pose.y - data.characterdata[target.character]["size"])
        for raw in (0, 1):
            actor = bowser_at(stream, 363, raw)
            self.assertEqual(actor.action_frame, pose.frame + raw)
            self.assertEqual(data.in_range(actor, target, melee.Stage.FINAL_DESTINATION, phase_id=phase.phase_id), 0)
            self.assertEqual(data.in_range(actor, target, melee.Stage.FINAL_DESTINATION), 0)
