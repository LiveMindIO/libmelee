"""Offline checks for docs/sweetspot-roster-audit/sing-clocks.md."""

import csv
import json
import unittest
from importlib.resources import files

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv

GROUND, AIR = 365, 366
CSV_END = {GROUND: 179, AIR: 97}
# DAT 319/320: first counter, exclusive stop, size operand.
WINDOWS = ((28, 36, 2800), (36, 69, 200), (69, 77, 2800), (77, 113, 200), (113, 126, 3300))


class SingClockTests(unittest.TestCase):
    def test_fresh_and_carried_counters(self) -> None:
        with files("melee").joinpath("actiondata.csv").open("r", encoding="utf-8") as source:
            origins = {int(row["action"]) for row in csv.DictReader(source) if row["character"] == "15"}
        self.assertTrue(origins.isdisjoint(CSV_END))
        for source_motion, dest in ((GROUND, AIR), (AIR, GROUND)):
            stream = CounterStream()
            for raw in range(1, 127):
                actor = stream.step(15, source_motion, raw, air=source_motion == AIR)
                self.assertEqual((actor.action_frame, actor.on_ground), (raw, source_motion == GROUND))
            for key in (28, 36, 69, 77, 97, 98, 113, 125, 126):
                with self.subTest(source_motion=source_motion, dest=dest, key=key):
                    stream.step(15, source_motion, key - 1, air=source_motion == AIR)
                    for raw in (key, key, key + 1):
                        actor = stream.step(15, dest, raw, air=dest == AIR)
                        self.assertEqual((actor.action_frame, actor.on_ground), (raw, dest == GROUND))

    def test_script_sizes_and_ground_only_phases(self) -> None:
        with files("melee").joinpath("hitbox_catalog.json").open("r", encoding="utf-8") as source:
            catalog = json.load(source)["actions"]
        for motion in (GROUND, AIR):
            (stored,) = catalog[f"15:{motion}"]
            result = get_framedata(15, motion)
            self.assertIsNone(result.phase_data_error)
            (group,) = result.phase_hitboxes
            self.assertEqual((group.action_id, group.hitbox_id, group.bone_id), (motion, 0, 5))
            phases = zip(WINDOWS, stored["phases"], group.phases, strict=True)
            for i, ((start, stop, size), raw, phase) in enumerate(phases, 1):
                with self.subTest(motion=motion, phase=i):
                    expected = (f"0:5:{i}", start, stop - 1, list(range(start, stop)))
                    self.assertEqual(
                        (raw["phase_id"], raw["start_frame"], raw["end_frame"], [p[0] for p in raw["frames"]]),
                        expected,
                    )
                    self.assertEqual(
                        (phase.phase_id, phase.start_frame, phase.end_frame, [p.frame for p in phase.frames]),
                        expected,
                    )
                    combat = phase.combat
                    self.assertEqual(
                        (combat.damage, combat.element, combat.hits_grounded, combat.hits_aerial), (0, 6, True, False)
                    )
                    self.assertEqual(raw["combat"]["size"] * 256, size)
                    self.assertEqual({p.radius for p in phase.frames}, {float(np.float32(0.003906 * size))})

    def test_csv_coverage_and_pose_neighbors(self) -> None:
        for motion, end in CSV_END.items():
            raw = get_raw_framedata_csv(15, motion)
            self.assertFalse(raw.truncated)
            self.assertEqual([int(r["frame"]) for r in raw.rows], list(range(1, end + 1)))
            result = get_framedata(15, motion)
            (summary,) = result.resolved_actions
            self.assertEqual(
                (summary.total_frames, summary.first_hitbox_frame, summary.last_hitbox_frame), (end, 28, min(end, 125))
            )
            (group,) = result.phase_hitboxes
            poses = {p.frame: p for phase in group.phases for p in phase.frames}
            parsed = ((k, s) for s in result.segments for k in range(s.start_frame, s.end_frame + 1))
            for row, (key, segment) in zip(raw.rows, parsed, strict=True):
                with self.subTest(motion=motion, key=key):
                    self.assertEqual(key, int(row["frame"]))
                    active = 28 <= key <= 125
                    self.assertEqual(row["hitbox_1_status"], str(active))
                    other_slots = row["hitbox_2_status"], row["hitbox_3_status"], row["hitbox_4_status"]
                    self.assertEqual(other_slots, ("False", "False", "False"))
                    self.assertEqual([h.index for h in segment.hitboxes if h.active], [1] if active else [])
                    self.assertFalse(segment.iasa or segment.projectile)
                    if active:
                        slot = segment.hitboxes[0]
                        self.assertAlmostEqual(slot.size, poses[key].radius, delta=1e-9)
                        self.assertAlmostEqual(slot.y, poses[key].y, delta=1e-5)
                        for neighbor in (key - 1, key + 1):
                            if neighbor in poses:
                                self.assertGreater(abs(slot.y - poses[neighbor].y), 0.0015)

    def test_ground_only_next_key_predictions(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX)
        for motion, end in CSV_END.items():
            rows = data.framedata[melee.Character.JIGGLYPUFF][melee.Action(motion)]
            keys = set(range(1, end + 1))
            self.assertEqual(set(rows), keys)
            (group,) = get_framedata(15, motion).phase_hitboxes
            samples = ((phase, pose) for phase in group.phases for pose in phase.frames)
            for key, (phase, pose) in zip(range(28, 126), samples, strict=True):
                with self.subTest(motion=motion, key=key):
                    actor = stream.step(15, motion, key - 1, air=motion == AIR)
                    self.assertEqual(actor.action_frame, key - 1)
                    self.assertTrue(actor.facing_left())
                    if motion == AIR:
                        actor.position.y = np.float32(1)
                    target.position.x = np.float32(-pose.x)
                    target.on_ground = True
                    expected = key if key <= end else 0
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), expected)
                    self.assertEqual(data.in_range(actor, target, stage), expected)
                    target.on_ground = False
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                    target.on_ground = True
                    target.position.x = np.float32(1000)
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
            for phase in group.phases:
                actor = stream.step(15, motion, phase.end_frame, air=motion == AIR)
                target.position.x = np.float32(-phase.frames[-1].x)
                self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
            self.assertEqual(set(rows), keys)
