"""Offline checks against observed NTSC-U 1.02 collision passes, not post-frame packets."""

import json
import unittest
from collections import Counter
from pathlib import Path

import melee
from melee.bot.framedata_query import get_framedata
from melee.bot.hitbox_phases import get_hitbox_phases


class CollisionWitnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).with_name("test_artifacts") / "collision_passes.jsonl"
        with path.open(encoding="utf-8") as source:
            cls.rows = [json.loads(line) for line in source]

    def passes(self, run, fighter, action, first_tick, frames):
        rows = [
            r
            for r in self.rows
            if r["run"] == run and r["event"] == "collision" and (r["kind"], r["motion"]) == (fighter, action)
        ]
        self.assertEqual([r["tick"] for r in rows], list(range(first_tick, first_tick + len(frames))))
        self.assertEqual([r["anim"] for r in rows], list(frames))
        console = melee.Console(is_dolphin=False, path="test_artifacts/test_game_1.slp")
        player = melee.PlayerState(character=melee.Character(fighter), action=melee.Action(action))
        state = melee.GameState(players={1: player})
        for row in rows:
            self.assertEqual(row["script"], row["anim"])
            player.action_frame = int(row["anim"])
            console._Console__fixframeindexing(state)
            self.assertEqual(player.action_frame, row["anim"])
        return rows

    def test_link_spin_replaces_three_capsules_at_14_even_after_hitlag(self):
        poses = {
            (frame.frame, group.hitbox_id): (phase.combat.damage, frame)
            for group in get_hitbox_phases(6, 356)
            for phase in group.phases
            for frame in phase.frames
        }
        self.assertEqual(len(poses), 136)
        for run, start, counters in (
            ("distant1", 151, range(1, 45)),
            ("nearL1", 221, [*range(1, 11), *([10] * 7), *range(11, 48)]),
        ):
            waits = [
                (r["anim"], r["event"], r["wait"])
                for r in self.rows
                if r["run"] == run and r["kind"] == 6 and "wait" in r
            ]
            self.assertEqual(
                waits,
                [
                    (0, "absolute", 2),
                    (2, "absolute", 8),
                    (8, "relative", 6),
                    (14, "absolute", 42),
                    (42, "absolute", 52),
                ],
            )
            passes = self.passes(run, 6, 356, start, counters)
            self.assertEqual([r["lag"] for r in passes if r["lag"]], [] if run == "distant1" else list(range(7, 0, -1)))
            for row in passes:
                f = row["anim"]
                with self.subTest(run=run, tick=row["tick"], counter=f):
                    self.assertEqual((row["air"], row["speed"]), (0, 1))
                    active = [0, 1, 2, 3] if 8 <= f <= 41 else []
                    self.assertEqual([hit[0] for hit in row["hits"]], active)
                    self.assertEqual([geom[0] for geom in row["geom"]], active)
                    for slot, status, base, damage in row["hits"]:
                        self.assertIn(status, (2, 3))
                        self.assertEqual(base, 5 if f >= 14 and slot != 3 else 15)
                        self.assertEqual(base, poses[f, slot][0])
                        self.assertAlmostEqual(damage, 4.55 if run == "nearL1" and base == 5 else base, places=5)
                    for slot, _group, radius, x, y, z in row["geom"]:
                        frame = poses[f, slot][1]
                        self.assertAlmostEqual(x - row["xy"][0], frame.x, delta=0.001)
                        self.assertAlmostEqual(y - row["xy"][1], frame.y, delta=0.001)
                        self.assertAlmostEqual(z, frame.z, delta=0.001)
                        self.assertAlmostEqual(radius, frame.radius, delta=0.00001)

    def test_link_intersection_precedes_accepted_damage(self):
        results = [r for r in self.rows if r["event"] == "test_result"]
        self.assertTrue(all(r["forced"] == r["hurt_state"] == 0 and r["target"] == 2 for r in results))
        self.assertEqual(
            Counter((r["anim"], r["result"]) for r in results), {(8, 0): 48, (9, 0): 48, (10, 0): 14, (10, 1): 1}
        )
        (hit,) = (r for r in results if r["result"])
        (process,) = (r for r in self.rows if r["event"] == "process_result")
        (late,) = (r for r in self.rows if r["event"] == "late" and r["run"] == "nearL1")
        for row in (hit, process):
            self.assertEqual((row["run"], row["tick"], row["kind"], row["motion"]), ("nearL1", 230, 6, 356))
            self.assertEqual((row["id"], row["target"], row["hurt_id"], row["result"]), (1, 2, 2, 1))
        self.assertLess(hit["seq"], process["seq"])
        self.assertLess(process["seq"], late["seq"])
        target = process["opponent"]
        self.assertEqual((target["motion"], target["percent"], target["pending"]), (29, 0, 15))
        self.assertEqual((late["tick"], late["kind"], late["motion"], late["percent"]), (230, 19, 86, 15))

    def test_stationary_sphere_estimate_is_not_a_hit_confirm(self):
        rows = [r for r in self.rows if r["run"] == "nearL1" and r["event"] == "collision"]
        before, active = rows[6:8]
        self.assertEqual((before["anim"], active["anim"]), (7, 8))
        attacker = melee.PlayerState(character=melee.Character.LINK, action=melee.Action(356))
        attacker.action_frame = int(before["anim"])
        attacker.position.x, attacker.position.y = before["xy"]
        attacker.facing = attacker.on_ground = True
        defender = melee.PlayerState(character=melee.Character.ZELDA)
        defender.position.x, defender.position.y = before["opponent"]["xy"]
        defender.on_ground = not before["opponent"]["air"]
        estimate = melee.FrameData().in_range(attacker, defender, melee.Stage.POKEMON_STADIUM, hitbox_id=2)
        self.assertEqual(estimate, 8)
        self.assertNotEqual(before["opponent"]["xy"], active["opponent"]["xy"])
        tests = [
            r
            for r in self.rows
            if r["run"] == "nearL1" and r["event"] == "test_result" and r["tick"] == active["tick"] and r["id"] == 2
        ]
        self.assertEqual([r["result"] for r in tests], [0] * 12)

    def test_zelda_air_reappearance_clears_before_first_collision_pass(self):
        self.assertFalse(any(r["event"] == "carried" for r in self.rows))
        for run, start, length in (("nearZ1", 160, 8), ("distant1", 240, 11)):
            startup = self.passes(run, 19, 352, start, range(1, 34))
            self.assertEqual([r["anim"] for r in startup if r["hits"]], [10, 11])
            travel = self.passes(run, 19, 353, start + 33, [34] * 20)
            self.assertTrue(all(not r["hits"] and r["speed"] == 0 for r in travel))
            tick = start + 53
            reappearance = self.passes(run, 19, 354, tick, range(1, length + 1))
            self.assertTrue(all(not r["hits"] and r["air"] == r["speed"] == 1 for r in reappearance))
            events = [r for r in self.rows if r["run"] == run and r["tick"] == tick and r["kind"] == 19]
            self.assertEqual(
                [r["event"] for r in events],
                [
                    "reappear",
                    "dispatch",
                    "create",
                    "relative",
                    "advance",
                    "dispatch",
                    "clear",
                    "disable",
                    "relative",
                    "position",
                    "collision",
                    "late",
                ],
            )
            self.assertEqual(
                [(r["anim"], r["timer"]) for r in events[1:8]],
                [(0, 0), (0, -1), (0, -1), (0, 1), (1, 1), (1, 0), (1, 0)],
            )
            self.assertEqual(events[3]["wait"], 2)
            self.assertTrue(all(r["hits"] == [[0, 1, 4, 4]] for r in events[3:8]))
            self.assertTrue(all(not r["hits"] for r in events[8:]))

        # Static script time, historical observations and live activation are distinct evidence.
        (group,) = get_hitbox_phases(19, 354)
        (phase,) = group.phases
        self.assertEqual((group.hitbox_id, phase.start_frame, phase.end_frame, phase.combat.damage), (0, 1, 1, 4))
        self.assertEqual(get_framedata(19, 354).segments[0].start_frame, 2)
