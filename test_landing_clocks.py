"""Offline landing checks for docs/sweetspot-roster-audit/landing-clocks.md."""

import json
import unittest
from pathlib import Path

import numpy as np

import frame_witness
import melee
from melee.bot.hitbox_phases import get_hitbox_phases


class LandingClockTests(unittest.TestCase):
    def test_slot_ids_and_damage_at_collision_counters(self) -> None:
        path = Path(frame_witness.__file__).with_name("test_artifacts") / "counter_passes.jsonl"
        with path.open(encoding="utf-8") as source:
            rows = [row for row in map(json.loads, source) if row["event"] == "collision"]
        stream = frame_witness.CounterStream()
        for fighter, motion, passes, earlier, later in ((4, 74, 8, 2, 1), (12, 72, 11, 3, 2), (12, 74, 15, 5, 3)):
            trace = [r for r in rows if (r["kind"], r["motion"]) == (fighter, motion)]
            self.assertEqual(len(trace), passes)
            groups = get_hitbox_phases(fighter, motion)
            mismatches = [0, 0, 0]
            for row in trace:
                with self.subTest(run=row["run"], motion=motion, tick=row["tick"]):
                    key = stream.step(fighter, motion, row["anim"]).action_frame
                    slots = [(h[0], h[2]) for h in row["hits"]]
                    self.assertEqual(bool(slots), row["script"] < (2 if fighter == 4 else 1))
                    for index, candidate in enumerate((key - 1, key, key + 1)):
                        expected = [
                            (g.hitbox_id, p.combat.damage)
                            for g in groups
                            for p in g.phases
                            if p.start_frame <= candidate <= p.end_frame
                        ]
                        mismatches[index] += int(expected != slots)
                        if candidate == key:
                            self.assertEqual(expected, slots)
            self.assertEqual(mismatches, [earlier, 0, later])

    def test_no_future_pose_with_recorded_movement(self) -> None:
        stream = frame_witness.CounterStream()
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        for fighter, motion, damage, count in ((4, 74, 2, 2), (12, 72, 4, 1), (12, 74, 4, 2), (24, 351, 3, 2)):
            actor = stream.step(fighter, motion, 0)
            self.assertEqual(actor.action_frame, 1)
            actor.facing = True
            samples = data.framedata[actor.character][actor.action]
            keys = set(samples)
            groups = get_hitbox_phases(fighter, motion)
            self.assertEqual([g.hitbox_id for g in groups], list(range(count)))
            for group in groups:
                (phase,) = group.phases
                with self.subTest(fighter=fighter, motion=motion, phase=phase.phase_id):
                    self.assertEqual(phase.combat.damage, damage)
                    future = {p.frame for p in phase.frames if p.frame > actor.action_frame}
                    self.assertEqual(future, {2} if fighter == 4 else set())
                    self.assertTrue(future.isdisjoint(keys))
                    reach = data.range_forward(actor.character, actor.action, 1, phase_id=phase.phase_id)
                    self.assertEqual(reach > 0, fighter == 4)
                    target.position.x = np.float32(phase.frames[-1].x)
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                    self.assertEqual(data.in_range(actor, target, stage), 2 if (fighter, motion) == (12, 74) else 0)
                    target.position.x = np.float32(1000)
                    self.assertEqual(data.in_range(actor, target, stage), 0)
            self.assertEqual(set(samples), keys)
