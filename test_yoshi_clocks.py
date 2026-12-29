"""Offline checks for docs/sweetspot-roster-audit/yoshi-clocks.md."""

import unittest

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv

STAGE = melee.Stage.FINAL_DESTINATION
AIR = (351, 360, 361, 362, 366, 368)
ROLL = (357, 362)
LAST = {346: 39, 351: 39, 357: 2, 362: 2, 366: 27, 368: 20}
TONGUE = {17: (1, 2, 3), **{key: (1, 2) for key in range(18, 22)}}
EGG = {1: (1, 2), 2: (1, 2)}
SLOTS = {346: TONGUE, 351: TONGUE, 357: EGG, 362: EGG, 366: {27: (1,)}, 368: {19: (1,), 20: (1,)}}


def yoshi_at(stream: CounterStream, motion: int, raw: int) -> melee.PlayerState:
    actor = stream.step(14, motion, raw, air=motion in AIR)
    actor.facing = True
    actor.position.y = np.float32(30 if motion in AIR else 0)
    return actor


class YoshiClockTests(unittest.TestCase):
    def test_console_entry_switches_and_repeats(self) -> None:
        stream = CounterStream()
        for motion, last in ((346, 39), (351, 39), (366, 27), (368, 19)):
            for raw in range(1, last + 1):
                actor = yoshi_at(stream, motion, raw)
                self.assertEqual((actor.action_frame, actor.on_ground), (raw, motion not in AIR))
        for source, dest in ((346, 351), (351, 346)):
            for key in (16, 17, 18, 21, 22):
                yoshi_at(stream, source, key - 1)
                for raw in (key, key, key + 1):
                    self.assertEqual(yoshi_at(stream, dest, raw).action_frame, raw)
        for motion, raw, public in ((366, 27, 27), (368, 20, 20), (368, 20, 20), (367, 0, 1), (367, 1, 2)):
            self.assertEqual(yoshi_at(stream, motion, raw).action_frame, public)
        self.assertEqual(yoshi_at(stream, 360, 1).action_frame, 1)
        for motion in (361, 362, 362, 357, 357, 358, 358, 357):
            self.assertEqual(yoshi_at(stream, motion, 0).action_frame, 1)

    def test_recorded_order_and_public_slots(self) -> None:
        for motion, last in LAST.items():
            with self.subTest(motion=motion):
                raw = get_raw_framedata_csv(14, motion)
                self.assertFalse(raw.truncated)
                order = [20, *range(1, 20)] if motion == 368 else list(range(1, last + 1))
                self.assertEqual([int(r["frame"]) for r in raw.rows], order)
                for row in raw.rows:
                    statuses = (
                        row["hitbox_1_status"],
                        row["hitbox_2_status"],
                        row["hitbox_3_status"],
                        row["hitbox_4_status"],
                    )
                    active = tuple(i for i, status in enumerate(statuses, 1) if status == "True")
                    self.assertEqual(active, SLOTS[motion].get(int(row["frame"]), ()))
                    self.assertEqual((row["iasa"], row["projectile"]), ("False", "False"))

                result = get_framedata(14, motion)
                self.assertIsNone(result.phase_data_error)
                (summary,) = result.resolved_actions
                self.assertEqual(summary.total_frames, last)
                self.assertEqual(
                    (summary.first_hitbox_frame, summary.last_hitbox_frame), (min(SLOTS[motion]), max(SLOTS[motion]))
                )
                slots = {
                    key: tuple(h.index for h in s.hitboxes if h.active)
                    for s in result.segments
                    for key in range(s.start_frame, s.end_frame + 1)
                }
                self.assertEqual(slots, {k: SLOTS[motion].get(k, ()) for k in range(1, last + 1)})
                self.assertFalse(any(s.iasa or s.projectile for s in result.segments))

    def test_direct_script_windows_and_geometry(self) -> None:
        for motion, start, bone, damage, ends in (
            (346, 17, 68, 1, (21, 21, 17)),
            (351, 17, 68, 1, (21, 21, 17)),
            (366, 27, 4, 16, (27,)),
            (368, 19, 4, 14, (19,)),
        ):
            result = get_framedata(14, motion)
            samples = {k: s.hitboxes for s in result.segments for k in range(s.start_frame, s.end_frame + 1)}
            self.assertCountEqual([g.hitbox_id for g in result.phase_hitboxes], range(len(ends)))
            for group in result.phase_hitboxes:
                slot = group.hitbox_id
                (phase,) = group.phases
                with self.subTest(motion=motion, phase=phase.phase_id):
                    self.assertEqual((group.bone_id, phase.phase_id), (bone, f"{slot}:{bone}:1"))
                    self.assertEqual((phase.start_frame, phase.end_frame), (start, ends[slot]))
                    self.assertEqual([p.frame for p in phase.frames], list(range(start, ends[slot] + 1)))
                    self.assertEqual((phase.combat.damage, phase.combat.element), (damage, 8 if bone == 68 else 0))
                    self.assertTrue(phase.combat.hits_aerial and phase.combat.hits_grounded)
                    for pose in phase.frames:
                        recorded = samples[pose.frame][slot]
                        self.assertAlmostEqual(recorded.size, pose.radius, delta=0.000001)
                        self.assertAlmostEqual(recorded.y, pose.y, delta=0.00001)
                        if slot == 2:
                            self.assertEqual(recorded.x, 0)
                            self.assertAlmostEqual(pose.x, 6.99437 if motion == 346 else 8.09824, delta=0.00001)
                        else:
                            self.assertAlmostEqual(recorded.x, pose.x, delta=0.00001)
                            for other in (pose.frame - 1, pose.frame + 1):
                                if start <= other <= ends[slot]:
                                    self.assertGreater(abs(samples[other][slot].x - pose.x), 0.48)

    def test_selected_next_keys(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        target = melee.PlayerState(character=melee.Character.FOX)
        size = data.characterdata[target.character]["size"]
        for motion in (346, 351, 366, 368):
            rows = data.framedata[melee.Character.YOSHI][melee.Action(motion)]
            count = 0
            for group in get_framedata(14, motion).phase_hitboxes:
                (phase,) = group.phases
                with self.subTest(motion=motion, phase=phase.phase_id):
                    for pose in phase.frames:
                        actor = yoshi_at(stream, motion, pose.frame - 1)
                        self.assertEqual(actor.action_frame, pose.frame - 1)
                        self.assertGreaterEqual(actor.action_frame, 1)
                        self.assertIn(actor.action_frame, rows)
                        self.assertIn(pose.frame, rows)
                        row = rows[pose.frame]
                        target.position.x = np.float32(pose.x + row["locomotion_x"])
                        target.position.y = np.float32(actor.position.y + pose.y + row["locomotion_y"] - size)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), pose.frame)
                        self.assertEqual(data.in_range(actor, target, STAGE), pose.frame)
                        count += 1
                    end = yoshi_at(stream, motion, phase.end_frame)
                    self.assertEqual(data.in_range(end, target, STAGE, phase_id=phase.phase_id), 0)
                    target.position.x = np.float32(1000)
                    before = yoshi_at(stream, motion, phase.start_frame - 1)
                    self.assertEqual(data.in_range(before, target, STAGE, phase_id=phase.phase_id), 0)
            self.assertEqual(count, 11 if motion in (346, 351) else 1)
            self.assertEqual(set(rows), set(range(1, LAST[motion] + 1)))

    def test_csv_only_reach_and_bomb_tail(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX)
        size = data.characterdata[target.character]["size"]
        for motion in (346, 351):
            actor = yoshi_at(stream, motion, 16)
            target.position.x = np.float32(-10)
            target.position.y = np.float32(actor.position.y + 5 - size)
            self.assertEqual(data.in_range(actor, target, STAGE), 17)
            for slot in range(3):
                self.assertEqual(data.in_range(actor, target, STAGE, phase_id=f"{slot}:68:1"), 0)

        tail = get_raw_framedata_csv(14, 368).rows[0]
        actor = yoshi_at(stream, 368, 19)
        target.position.x = np.float32(tail["hitbox_1_x"])
        target.position.y = np.float32(actor.position.y + float(tail["hitbox_1_y"]) - size)
        self.assertEqual(data.in_range(actor, target, STAGE), 20)
        self.assertEqual(data.in_range(actor, target, STAGE, phase_id="0:4:1"), 0)
        self.assertEqual(data.in_range(yoshi_at(stream, 368, 20), target, STAGE), 0)
        self.assertFalse(get_framedata(14, 367).phase_hitboxes)

    def test_frozen_roll_lookup_is_synthetic(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX)
        size = data.characterdata[target.character]["size"]
        for motion in ROLL:
            with self.subTest(motion=motion):
                result = get_framedata(14, motion)
                (group,) = result.phase_hitboxes
                (phase,) = group.phases
                self.assertEqual((group.hitbox_id, phase.phase_id, phase.combat.damage), (0, "0:0:1", 4))
                self.assertEqual((phase.start_frame, phase.end_frame), (1, 59))
                self.assertEqual([p.frame for p in phase.frames], list(range(1, 60)))
                self.assertEqual(len({(p.x, p.y, p.z, p.radius) for p in phase.frames}), 1)
                first, second = get_raw_framedata_csv(14, motion).rows
                self.assertAlmostEqual(float(first["hitbox_1_y"]), 5.74182, delta=0.00001)
                self.assertAlmostEqual(float(first["hitbox_2_x"]), 6.15195, delta=0.00001)
                self.assertAlmostEqual(float(second["hitbox_2_x"]), 1.1 * float(first["hitbox_2_x"]), delta=0.00001)
                self.assertAlmostEqual(float(second["hitbox_1_y"]), 0.65 * float(first["hitbox_1_y"]), delta=0.00001)
                rows = data.framedata[melee.Character.YOSHI][melee.Action(motion)]
                self.assertEqual(set(rows), {1, 2})
                pose = phase.frames[1]
                actor = yoshi_at(stream, motion, 0)
                self.assertEqual(actor.action_frame, 1)
                target.position.x = np.float32(pose.x + float(second["locomotion_x"]))
                target.position.y = np.float32(actor.position.y + pose.y + float(second["locomotion_y"]) - size)
                self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), 2)
                self.assertEqual(yoshi_at(stream, motion, 0).action_frame, 1)
                hypothetical = yoshi_at(stream, motion, 1)
                self.assertEqual(hypothetical.action_frame, 2)
                self.assertEqual(data.in_range(hypothetical, target, STAGE, phase_id=phase.phase_id), 0)
                target.position.x = np.float32(1000)
                self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), 0)
                self.assertEqual(set(rows), {1, 2})
