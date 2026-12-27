"""Offline checks for docs/sweetspot-roster-audit/mewtwo-clocks.md."""

import unittest

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv

LOOP = (342, 347)
FULL = (343, 348)
CONFUSION = (351, 352)
AIR = (347, 348, 352)
STAGE = melee.Stage.FINAL_DESTINATION


class MewtwoClockTests(unittest.TestCase):
    def test_console_origins_and_carried_counters(self) -> None:
        stream = CounterStream()
        for motion in (*LOOP, *CONFUSION):
            for raw in range(8) if motion in LOOP else range(1, 17):
                actor = stream.step(16, motion, raw, air=motion in AIR)
                self.assertEqual((actor.action_frame, actor.on_ground), (raw + int(motion in LOOP), motion not in AIR))

    def test_recorded_slots_and_static_phases(self) -> None:
        for motion in (*LOOP, *FULL, *CONFUSION):
            with self.subTest(motion=motion):
                raw = get_raw_framedata_csv(16, motion)
                self.assertFalse(raw.truncated)
                end = 55 if motion in CONFUSION else 7
                order = [7, 2, 1, 3, 4, 5, 6] if motion in FULL else list(range(1, end + 1))
                self.assertEqual([int(r["frame"]) for r in raw.rows], order)
                active = (1, 3, 6) if motion in FULL else (1, 4, 5, 6)
                if motion in CONFUSION:
                    active = (12, 13, 14, 15)
                slots = (1, 2) if motion in CONFUSION else (1,)
                for key, row in zip(order, raw.rows, strict=True):
                    recorded = tuple(i for i in range(1, 5) if row[f"hitbox_{i}_status"] == "True")
                    self.assertEqual(recorded, slots if key in active else ())
                    self.assertEqual((row["projectile"], row["iasa"]), ("False", "False"))
                result = get_framedata(16, motion)
                self.assertIsNone(result.phase_data_error)
                parsed = [
                    (k, tuple(h.index for h in s.hitboxes if h.active))
                    for s in result.segments
                    for k in range(s.start_frame, s.end_frame + 1)
                ]
                self.assertEqual(parsed, [(k, slots if k in active else ()) for k in sorted(order)])
                phases = [p for g in result.phase_hitboxes for p in g.phases]
                if motion in CONFUSION:
                    expected = [(f"{i}:66:1", [12, 13, 14, 15], 0, i == 0) for i in (0, 1)]
                else:
                    first, second = ([1], [4, 5, 6]) if motion == 342 else ([1, 2], [5, 6, 7])
                    expected = [("0:58:1", first, 2, True), ("0:58:2", second, 2, True)]
                for p, spec in zip(phases, expected, strict=True):
                    self.assertTrue(p.combat.hits_grounded)
                    self.assertEqual(
                        (p.phase_id, [f.frame for f in p.frames], p.combat.damage, p.combat.hits_aerial), spec
                    )

    def test_confusion_next_keys_and_target_masks(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX)
        for motion in CONFUSION:
            for raw in range(11, 17):
                with self.subTest(motion=motion, raw=raw):
                    actor = stream.step(16, motion, raw, air=motion in AIR)
                    self.assertEqual(actor.action_frame, raw)
                    actor.facing = True
                    actor.position.y = np.float32(3 if motion in AIR else 0)
                    expected = raw + 1 if raw < 15 else 0
                    for grounded in (True, False):
                        target.on_ground = grounded
                        target.position.x = np.float32(18)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id="0:66:1"), expected)
                        outer = expected if grounded else 0
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id="1:66:1"), outer)
                        target.position.x = np.float32(37)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id="0:66:1"), 0)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id="1:66:1"), outer)
                        target.position.x = np.float32(1000)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id="1:66:1"), 0)

    def test_charge_next_keys_with_recorded_activity(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX)
        for motion in (*LOOP, *FULL):
            rows = data.framedata[melee.Character.MEWTWO][melee.Action(motion)]
            for raw in (3, 4) if motion in LOOP else (5,):
                with self.subTest(motion=motion, raw=raw):
                    actor = stream.step(16, motion, raw, air=motion in AIR)
                    key = raw + 2 if motion in LOOP else 6
                    self.assertEqual(actor.action_frame, key - 1)
                    self.assertIn(key - 1, rows)
                    self.assertTrue(rows[key]["hitbox_1_status"])
                    target.on_ground = actor.on_ground
                    target.position.y = actor.position.y = np.float32(0 if actor.on_ground else 20)
                    target.position.x = np.float32(0)
                    self.assertEqual(data.in_range(actor, target, STAGE, phase_id="0:58:2"), key)
                    self.assertEqual(data.in_range(actor, target, STAGE), key)
                    self.assertEqual(data.in_range(actor, target, STAGE, phase_id="0:58:1"), 0)
                    target.position.x = np.float32(1000)
                    self.assertEqual(data.in_range(actor, target, STAGE, phase_id="0:58:2"), 0)

    def test_charge_boundary_disagreements(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX)
        for motion, raw, selected, recorded in ((342, 2, 4, 4), (347, 2, 5, 4), (342, 5, 0, 0), (347, 5, 7, 0)):
            actor = stream.step(16, motion, raw, air=motion in AIR)
            self.assertEqual(actor.action_frame, raw + 1)
            target.on_ground = actor.on_ground
            target.position.y = actor.position.y = np.float32(0 if actor.on_ground else 20)
            self.assertEqual(data.in_range(actor, target, STAGE, phase_id="0:58:2"), selected)
            self.assertEqual(data.in_range(actor, target, STAGE), recorded)
