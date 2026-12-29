"""Offline checks for Sheik's Chain startup clocks (sheik-clocks.md)."""

import unittest

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv

STAGE = melee.Stage.FINAL_DESTINATION
STARTS = (349, 352)


def sheik_at(stream: CounterStream, motion: int, raw: int) -> melee.PlayerState:
    actor = stream.step(7, motion, raw, air=motion == 352)
    actor.facing = True
    actor.position.y = np.float32(30 if motion == 352 else 0)
    return actor


class SheikClockTests(unittest.TestCase):
    def test_entry_and_carried_counters(self) -> None:
        stream = CounterStream()
        for motion in STARTS:
            for raw in range(1, 26):
                actor = sheik_at(stream, motion, raw)
                self.assertEqual((actor.action_frame, actor.on_ground), (raw, motion == 349))
        for source, dest in (STARTS, STARTS[::-1]):
            self.assertEqual(sheik_at(stream, source, 21).action_frame, 21)
            for raw in (22, 22, 23):
                self.assertEqual(sheik_at(stream, dest, raw).action_frame, raw)

    def test_recorded_slots_and_static_poses(self) -> None:
        for motion in STARTS:
            with self.subTest(motion=motion):
                result = get_framedata(7, motion)
                (summary,) = result.resolved_actions
                self.assertEqual(summary.total_frames, 25)
                self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (22, 25))
                samples = {k: s for s in result.segments for k in range(s.start_frame, s.end_frame + 1)}
                rows = get_raw_framedata_csv(7, motion).rows
                self.assertEqual([int(r["frame"]) for r in rows], list(range(1, 26)))
                for key, row in enumerate(rows, 1):
                    sample = samples[key]
                    self.assertEqual((sample.projectile, sample.iasa), (key == 23, False))
                    self.assertEqual((row["projectile"], row["iasa"]), (str(key == 23), "False"))
                    for slot in sample.hitboxes:
                        self.assertEqual(slot.active, key >= 22)
                        self.assertEqual(row[f"hitbox_{slot.index}_status"], str(slot.active))

                self.assertCountEqual([g.hitbox_id for g in result.phase_hitboxes], range(4))
                self.assertEqual(len({g.phases[0].frames for g in result.phase_hitboxes}), 1)
                for group in result.phase_hitboxes:
                    (phase,) = group.phases
                    self.assertEqual((group.bone_id, phase.phase_id), (26, f"{group.hitbox_id}:26:1"))
                    self.assertEqual((phase.start_frame, phase.end_frame), (22, 24))
                    self.assertEqual(phase.combat.damage, 5 if group.hitbox_id == 3 else 3)
                    self.assertEqual([p.frame for p in phase.frames], [22, 23, 24])
                    for pose in phase.frames:
                        for slot in samples[pose.frame].hitboxes:
                            self.assertAlmostEqual(slot.size, pose.radius, delta=1e-6)
                            if pose.frame < 24:
                                self.assertAlmostEqual(slot.x, pose.x, delta=7e-6)
                                self.assertAlmostEqual(slot.y, pose.y, delta=7e-6)
                            else:
                                self.assertGreater(abs(slot.y - pose.y), 0.13)
                for key, spread in ((24, 2.9), (25, 5.9)):
                    xs = [slot.x for slot in samples[key].hitboxes]
                    self.assertGreater(max(xs) - min(xs), spread)

    def test_selected_next_keys(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        size = data.characterdata[target.character]["size"]
        gravity = data.characterdata[melee.Character.SHEIK]["Gravity"]
        for motion in STARTS:
            rows = data.framedata[melee.Character.SHEIK][melee.Action(motion)]
            self.assertEqual(set(rows), set(range(1, 26)))
            groups = get_framedata(7, motion).phase_hitboxes
            self.assertEqual(len(groups), 4)
            for group in groups:
                (phase,) = group.phases
                with self.subTest(motion=motion, phase=phase.phase_id):
                    for raw, pose in zip((21, 22, 23), phase.frames, strict=True):
                        actor = sheik_at(stream, motion, raw)
                        self.assertEqual((actor.action_frame, pose.frame), (raw, raw + 1))
                        y = actor.position.y + pose.y - (0 if actor.on_ground else gravity)
                        target.position.y = np.float32(y - size)
                        edge = pose.x + pose.radius + size
                        target.position.x = np.float32(edge - 0.01)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), raw + 1)
                        self.assertEqual(data.in_range(actor, target, STAGE), raw + 1)
                        target.position.x = np.float32(edge + 0.01)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), 0)
                        self.assertEqual(data.in_range(actor, target, STAGE), 24)
                    target.position.x = np.float32(phase.frames[-1].x)
                    for raw, plain in ((24, 25), (25, 0)):
                        actor = sheik_at(stream, motion, raw)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), 0)
                        self.assertEqual(data.in_range(actor, target, STAGE), plain)
