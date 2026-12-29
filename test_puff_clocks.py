"""Offline checks for Jigglypuff's Pound, right Sing/Rest and Rollout releases."""

import unittest

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv

STAGE = melee.Stage.FINAL_DESTINATION
AIR = (358, 364, 368, 372)
ROLL = ((1, 59, 500),)
POUND = ((12, 27, 900),)
SING = ((28, 35, 2800), (36, 68, 200), (69, 76, 2800), (77, 112, 200), (113, 125, 3300))
REST = ((1, 1, 500),)
# Parsed end, first/last enabled keys, slot count; catalog bones, damage, windows.
RECORDINGS = {
    350: (1, 1, 1, 3, (0,), 10, ROLL),
    358: (1, 1, 1, 1, (0,), 10, ROLL),
    363: (45, 12, 27, 2, (0, 30), 13, POUND),
    364: (45, 12, 27, 2, (0, 30), 13, POUND),
    367: (179, 28, 125, 1, (5,), 0, SING),
    368: (97, 28, 97, 1, (5,), 0, SING),
    371: (249, 1, 1, 1, (5,), 28, REST),
}


def puff_at(stream: CounterStream, motion: int, raw: int) -> melee.PlayerState:
    player = stream.step(15, motion, raw, air=motion in AIR)
    player.facing = True
    player.position.y = np.float32(motion in AIR)
    return player


class PuffClockTests(unittest.TestCase):
    def test_unit_rate_entries_and_carried_counters(self) -> None:
        stream = CounterStream()
        for ground, air, boundaries in (
            (363, 364, (12, 27, 28)),
            (367, 368, (28, 36, 69, 77, 97, 98, 113, 125, 126)),
            (371, 372, (2,)),
        ):
            for source, dest in ((ground, air), (air, ground)):
                self.assertEqual(puff_at(stream, source, 1).action_frame, 1)
                for key in boundaries:
                    self.assertEqual(puff_at(stream, source, key - 1).action_frame, key - 1)
                    for raw in (key, key, key + 1):
                        actor = puff_at(stream, dest, raw)
                        self.assertEqual((actor.action_frame, actor.on_ground), (raw, dest == ground))

    def test_recorded_slots_and_static_poses(self) -> None:
        for motion, (last, start, end, count, bones, damage, windows) in RECORDINGS.items():
            with self.subTest(motion=motion):
                raw = get_raw_framedata_csv(15, motion)
                self.assertEqual(raw.truncated, motion == 371)
                rows = raw.rows
                if raw.truncated:
                    rows += get_raw_framedata_csv(15, motion, frame_start=201).rows
                keys = range(1, last + 1)
                self.assertEqual([int(r["frame"]) for r in rows], [2] if motion == 358 else list(keys))
                result = get_framedata(15, motion)
                self.assertIsNone(result.phase_data_error)
                (summary,) = result.resolved_actions
                bounds = summary.total_frames, summary.first_hitbox_frame, summary.last_hitbox_frame
                self.assertEqual(bounds, (last, start, end))
                slots = {k: s.hitboxes for s in result.segments for k in range(s.start_frame, s.end_frame + 1)}
                self.assertEqual(set(slots), set(keys))
                for k, row in zip(keys, rows, strict=True):
                    enabled = count if start <= k <= end else 0
                    flags = (
                        row["hitbox_1_status"],
                        row["hitbox_2_status"],
                        row["hitbox_3_status"],
                        row["hitbox_4_status"],
                    )
                    self.assertEqual(flags, tuple(str(i < enabled) for i in range(4)))
                    self.assertEqual([h.index for h in slots[k] if h.active], list(range(1, enabled + 1)))

                self.assertEqual([(g.hitbox_id, g.bone_id) for g in result.phase_hitboxes], list(enumerate(bones)))
                for group in result.phase_hitboxes:
                    for number, (phase, (lo, hi, size)) in enumerate(zip(group.phases, windows, strict=True), 1):
                        self.assertEqual(phase.phase_id, f"{group.hitbox_id}:{group.bone_id}:{number}")
                        self.assertEqual((phase.start_frame, phase.end_frame), (lo, hi))
                        self.assertEqual(phase.combat.damage, damage)
                        self.assertTrue(phase.combat.hits_grounded)
                        self.assertEqual(phase.combat.hits_aerial, motion not in (367, 368))
                        self.assertEqual([p.frame for p in phase.frames], list(range(lo, hi + 1)))
                        self.assertEqual({p.radius for p in phase.frames}, {float(np.float32(0.003906 * size))})
                        for pose in phase.frames:
                            if pose.frame in slots:
                                hit = slots[pose.frame][group.hitbox_id]
                                self.assertAlmostEqual(hit.x, pose.x, delta=1e-5)
                                self.assertAlmostEqual(hit.y, pose.y, delta=1e-5)
                                self.assertAlmostEqual(hit.size, pose.radius, delta=1e-9)

    def test_selected_next_keys(self) -> None:
        data, stream = melee.FrameData(), CounterStream()
        target = melee.PlayerState(character=melee.Character.FOX)
        for motion, expected in ((363, 32), (364, 32), (367, 98), (368, 70)):
            rows = data.framedata[melee.Character.JIGGLYPUFF][melee.Action(motion)]
            last = RECORDINGS[motion][0]
            hits = 0
            for group in get_framedata(15, motion).phase_hitboxes:
                for phase in group.phases:
                    for pose in phase.frames:
                        with self.subTest(motion=motion, phase=phase.phase_id, key=pose.frame):
                            actor = puff_at(stream, motion, pose.frame - 1)
                            self.assertEqual(actor.action_frame, pose.frame - 1)
                            self.assertGreaterEqual(actor.action_frame, 1)
                            target.position.x = np.float32(pose.x)
                            target.on_ground = True
                            key = pose.frame if pose.frame <= last else 0
                            hit = data.in_range(actor, target, STAGE, phase_id=phase.phase_id)
                            self.assertEqual(hit, key)
                            self.assertEqual(data.in_range(actor, target, STAGE), key)
                            hits += int(hit > 0)
                            if motion in (367, 368):
                                target.on_ground = False
                                self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), 0)
                    target.on_ground = True
                    end = puff_at(stream, motion, phase.end_frame)
                    self.assertEqual(data.in_range(end, target, STAGE, phase_id=phase.phase_id), 0)
                    target.position.x = np.float32(1000)
                    before = puff_at(stream, motion, phase.start_frame - 1)
                    self.assertEqual(data.in_range(before, target, STAGE, phase_id=phase.phase_id), 0)
            self.assertEqual(hits, expected)
            self.assertEqual(set(rows), set(range(1, last + 1)))

    def test_rest_entry_and_frozen_rollout_are_excluded(self) -> None:
        data, stream = melee.FrameData(), CounterStream()
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        for motion in (371, 350, 358):
            (group,) = get_framedata(15, motion).phase_hitboxes
            (phase,) = group.phases
            self.assertEqual(len({(p.x, p.y, p.z, p.radius) for p in phase.frames}), 1)
            target.position.x = np.float32(phase.frames[0].x)
            if motion == 371:
                for raw in (1, 1, 2):
                    actor = puff_at(stream, motion, raw)
                    self.assertEqual(actor.action_frame, raw)
                    self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), 0)
            else:
                actor = puff_at(stream, motion, 0)
                repeat = puff_at(stream, motion, 0)
                self.assertEqual((actor.action_frame, repeat.action_frame), (1, 1))
                self.assertEqual(data.in_range(repeat, target, STAGE, phase_id=phase.phase_id), 0)
                self.assertEqual(data.in_range(repeat, target, STAGE), 0)
                self.assertEqual(set(data.framedata[repeat.character][repeat.action]), {1})
