"""Offline checks against observed NTSC-U 1.02 collision passes, not post-frame packets."""

import json
import math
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
        with path.with_name("entry_passes.jsonl").open(encoding="utf-8") as source:
            cls.entries = [json.loads(line) for line in source]
        with path.with_name("aerial_passes.jsonl").open(encoding="utf-8") as source:
            cls.entries.extend(json.loads(line) for line in source)
        with path.with_name("controlled_passes.jsonl").open(encoding="utf-8") as source:
            cls.entries.extend(json.loads(line) for line in source)
        with path.with_name("counter_passes.jsonl").open(encoding="utf-8") as source:
            cls.entries.extend(json.loads(line) for line in source)

    def passes(self, run, fighter, action, first_tick, frames, *, shift=0):
        rows = [
            r
            for r in (*self.rows, *self.entries)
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
            self.assertEqual(player.action_frame, row["anim"] + shift)
        return rows

    def test_rapid_jab_wrap_restarts_absolute_wait_and_public_clock(self):
        for run, fighter, start, count, period, wait in (
            ("rapid2", 1, 168, 155, 36, 2), ("rapid2", 2, 184, 142, 40, 4),
            ("sheik3", 4, 170, 155, 20, 1), ("sheik3", 7, 176, 148, 36, 2),
        ):
            with self.subTest(fighter=fighter):
                rows = self.passes(run, fighter, 48, start, [i % period for i in range(count)], shift=1)
                groups = get_hitbox_phases(fighter, 48)
                for row in rows:
                    self.assertEqual((row["air"], row["speed"]), (0, 1))
                    if not row["anim"]:
                        self.assertEqual(row["timer"], wait)
                    frame = row["anim"] + 1
                    expected = [
                        (g.hitbox_id, p.combat.damage)
                        for g in groups for p in g.phases if p.start_frame <= frame <= p.end_frame
                    ]
                    self.assertEqual([(h[0], h[2]) for h in row["hits"]], expected)

    def test_lag_reduction_changes_landing_rate_not_entry(self):
        console = melee.Console(is_dolphin=False, path="test_artifacts/test_game_1.slp")
        for run, fighter, action, tick, lag, slots, active_keys in (
            ("landing3", 9, 71, 198, 25, 0, []), ("landing5", 9, 71, 198, 12, 0, []),
            ("landing3", 4, 74, 192, 20, 2, [1, 2]), ("landing5", 4, 74, 192, 10, 2, [1]),
            ("pikaland4", 12, 72, 187, 30, 1, [1]), ("pikaland5", 12, 72, 187, 15, 1, [1]),
            ("pikaland4", 12, 74, 185, 40, 2, [1, 1]), ("pikaland5", 12, 74, 185, 20, 2, [1]),
        ):
            with self.subTest(run=run, fighter=fighter, action=action):
                rows = [r for r in self.entries if (r["run"], r["kind"], r["motion"]) == (run, fighter, action)]
                rate = 30.1 / lag
                self.assertEqual(len(rows), math.ceil(7 / rate))
                player = melee.PlayerState(character=melee.Character(fighter), action=melee.Action(action))
                state = melee.GameState(players={1: player})
                for i, row in enumerate(rows):
                    self.assertEqual((row["tick"], row["event"]), (tick + i, "collision"))
                    self.assertAlmostEqual(row["speed"], rate, delta=1e-6)
                    self.assertAlmostEqual(row["anim"], i * rate, delta=1e-6)
                    self.assertEqual(row["script"], row["anim"])
                    player.action_frame = int(row["anim"])
                    console._Console__fixframeindexing(state)
                    self.assertEqual(player.action_frame, int(i * rate) + 1)
                    if i < len(active_keys):
                        self.assertEqual(player.action_frame, active_keys[i])
                        self.assertEqual([h[0] for h in row["hits"]], list(range(slots)))
                    else:
                        self.assertFalse(row["hits"])

    def test_air_catch_clocks_do_not_make_script_clear_the_only_disable(self):
        data = melee.FrameData()
        for fighter, action, first, last, damage in ((6, 360, 10, 17, 6), (13, 357, 9, 25, 4)):
            with self.subTest(fighter=fighter):
                rows = self.passes("tether4", fighter, action, 160, range(35), shift=1)
                samples = data.framedata[melee.Character(fighter)][melee.Action(action)]
                for raw, row in enumerate(rows):
                    self.assertEqual(row["speed"], 1)
                    if not first <= raw <= last:
                        self.assertFalse(row["hits"])
                        continue
                    self.assertEqual([(h[0], h[2]) for h in row["hits"]], [(0, damage), (1, damage)])
                    sample = samples[raw + 1]
                    self.assertEqual([g[0] for g in row["geom"]], [0, 1])
                    for slot, _, _, x, y, _ in row["geom"]:
                        self.assertAlmostEqual(x - row["xy"][0], sample[f"hitbox_{slot + 1}_x"], delta=0.00003)
                        if slot == 0:
                            self.assertAlmostEqual(y - row["xy"][1], sample["hitbox_1_y"], delta=0.00003)
                if fighter == 13:
                    for frame in (27, 28):
                        self.assertTrue(samples[frame]["hitbox_1_status"])
                        self.assertFalse(rows[frame - 1]["hits"])
        self.assertEqual(
            [(r["event"], r["kind"], r["anim"], r["lr"], len(r["hits"]))
             for r in self.entries if r["run"] == "tether4" and r["event"] != "collision"],
            [
                ("grapple", 13, 1, "0x800c414c", 0), ("hook", 6, 5, "0x800c3e18", 0),
                ("clear", 6, 18, "0x8007332c", 2), ("disable", 6, 18, "0x800717f0", 2),
                ("disable", 6, 18, "0x802a771c", 0), ("disable", 13, 26, "0x802ba9e8", 2),
                ("clear", 13, 28, "0x8007332c", 0), ("disable", 13, 28, "0x800717f0", 0),
            ],
        )

    def test_samus_tether_legacy_estimate_mirrors_the_recorded_offset(self):
        rows = self.passes("tether4", 13, 357, 160, range(35), shift=1)
        before, active = rows[8:10]
        data = melee.FrameData()
        attacker = melee.PlayerState(character=melee.Character.SAMUS, action=melee.Action(357))
        attacker.action_frame = int(before["anim"]) + 1
        attacker.position.x, attacker.position.y = before["xy"]
        attacker.facing = attacker.on_ground = False
        attacker.speed_y_self = active["xy"][1] - before["xy"][1] + data.characterdata[attacker.character]["Gravity"]
        defender = melee.PlayerState(character=melee.Character.FOX)
        defender.on_ground = False
        slot, _, _, x, y, _ = active["geom"][0]
        self.assertEqual(slot, 0)
        self.assertLess(x, active["xy"][0])
        defender.position.y = y - data.characterdata[defender.character]["size"]
        defender.position.x = x
        self.assertEqual(data.in_range(attacker, defender, melee.Stage.FINAL_DESTINATION), 0)
        defender.position.x = 2 * active["xy"][0] - x
        self.assertEqual(data.in_range(attacker, defender, melee.Stage.FINAL_DESTINATION), 10)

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

    def test_first_contact_at_14_distinguishes_replaced_and_persistent_slots(self):
        for run, slot, hurt, damage, lag in (("link-a", 1, 0, 5, 4), ("link-id3-b", 3, 10, 15, 8)):
            with self.subTest(run=run):
                passes = self.passes(run, 6, 356, 233, [13, *([14] * lag), 15])
                self.assertEqual([r["lag"] for r in passes], [0, 0, *range(lag - 1, -1, -1)])
                self.assertEqual([h[2] for h in passes[0]["hits"]], [15] * 4)
                self.assertEqual([h[2] for h in passes[1]["hits"]], [5, 5, 5, 15])
                self.assertEqual(passes[1]["hits"][slot][3], damage)
                events = [
                    r
                    for r in self.entries
                    if r["run"] == run
                    and (
                        r["event"] in {"test_result", "process_result", "damage"}
                        or (r["tick"] == 234 and r["event"] == "late")
                    )
                ]
                self.assertEqual(
                    [r["event"] for r in events], ["test_result", "process_result", "damage", "late", "late"]
                )
                self.assertEqual({r["tick"] for r in events}, {234})
                seq = [passes[1]["seq"], *(r["seq"] for r in events), passes[2]["seq"]]
                self.assertEqual(seq, sorted(set(seq)))
                hit, process, apply, attacker, target = events
                for r in (hit, process):
                    self.assertEqual((r["kind"], r["motion"], r["anim"], r["result"]), (6, 356, 14, 1))
                    self.assertEqual((r["id"], r["target"], r["hurt_id"]), (slot, 2, hurt))
                self.assertEqual((hit["forced"], hit["hurt_state"]), (0, 0))
                self.assertEqual(process["opponent"]["pending"], damage)
                self.assertEqual((apply["kind"], apply["percent"], apply["pending"]), (19, 0, damage))
                self.assertEqual((attacker["kind"], attacker["lag"]), (6, lag))
                self.assertEqual((target["kind"], target["percent"], target["lag"]), (19, damage, lag))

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

    def test_zelda_close_target_overlaps_only_a_disabled_slot_projection(self):
        rows = [r for r in self.entries if r["run"] == "zelda-c"]
        self.assertFalse(any(r["event"] in {"carried", "test_result", "process_result", "damage"} for r in rows))
        tick = [r for r in rows if r["tick"] == 213]
        self.assertEqual(
            [r["event"] for r in tick],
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
                "late",
            ],
        )
        clear, collision, target = tick[6], tick[10], tick[11]
        self.assertEqual((clear["anim"], clear["hits"]), (1, [[0, 1, 4, 4]]))
        self.assertEqual(
            (collision["motion"], collision["anim"], collision["hits"], collision["geom"]), (354, 1, [], [])
        )
        before, projected = clear["projection"], collision["projection"]
        self.assertEqual((before["slot_state"], projected["slot_state"]), (1, 0))
        for name in ("radius", "offset", "masks", "fighter_enabled"):
            self.assertEqual(before[name], projected[name])
        self.assertEqual((projected["masks"], projected["hurt_id"]), (3, 0))
        self.assertTrue(projected["vulnerable"] and projected["fighter_enabled"])
        distance = math.dist(projected["center"], projected["endpoint"])
        self.assertAlmostEqual(distance, 3.04791, places=5)
        self.assertAlmostEqual(projected["radius"], 7.812, places=5)
        self.assertLess(distance, projected["radius"])
        self.assertEqual((target["kind"], target["percent"], target["lag"]), (6, 0, 0))

    def check_entry(self, run, fighter, action, first_tick, counters, shift, *, air=False, facing=1):
        rows = self.passes(run, fighter, action, first_tick, counters, shift=shift)
        poses = {
            (p.frame, g.hitbox_id): (phase.combat.damage, p)
            for g in get_hitbox_phases(fighter, action)
            for phase in g.phases
            for p in phase.frames
        }
        observed = {}
        for row in rows:
            self.assertEqual((row["speed"], row["air"]), (1, int(air)))
            frame = int(row["anim"]) + shift
            self.assertEqual([h[0] for h in row["hits"]], [g[0] for g in row["geom"]])
            self.assertEqual(
                [(h[0], h[2]) for h in row["hits"]],
                sorted((slot, damage) for (key, slot), (damage, _) in poses.items() if key == frame),
            )
            for slot, _, radius, x, y, z in row["geom"]:
                _, pose = poses[frame, slot]
                xyz = facing * (x - row["xy"][0]), y - row["xy"][1], facing * z
                observed[frame, slot] = xyz
                if (fighter, action) != (13, 66):
                    self.assert_xyz(xyz, pose)
                self.assertAlmostEqual(radius, pose.radius, delta=0.00001)
        self.assertEqual(observed.keys(), poses.keys())
        if (fighter, action) == (13, 66):
            self.check_samus_pose_discrepancy(observed, poses)
        return rows

    def assert_xyz(self, xyz, pose):
        for actual, expected in zip(xyz, (pose.x, pose.y, pose.z), strict=True):
            self.assertAlmostEqual(actual, expected, delta=0.0001)

    def check_samus_pose_discrepancy(self, observed, poses):
        # The extractor's -1 changes stored keys, not the animation time used for geometry.
        recorded = {
            frame: segment.hitboxes
            for segment in get_framedata(13, 66).segments
            for frame in range(segment.start_frame, segment.end_frame + 1)
        }
        overlaps = 0
        for (frame, slot), xyz in observed.items():
            sample = recorded[frame][slot]
            self.assertTrue(sample.active)
            self.assertAlmostEqual(xyz[0], sample.x, delta=0.0001)
            self.assertAlmostEqual(xyz[1], sample.y, delta=0.0001)
            _, pose = poses[frame, slot]
            self.assertGreater(max(abs(xyz[0] - pose.x), abs(xyz[1] - pose.y), abs(xyz[2] - pose.z)), 0.01)
            if (frame - 1, slot) in poses:
                self.assert_xyz(xyz, poses[frame - 1, slot][1])
                overlaps += 1
        self.assertEqual((len(observed), overlaps), (20, 10))

    def test_aerial_entry_dispatch_distinguishes_absolute_and_relative_waits(self):
        for fighter, mode, operand, timer in ((14, "absolute", 3, 3), (13, "relative", 5, 4)):
            entry = [r for r in self.entries if r["run"] == "air1" and r["kind"] == fighter and r["tick"] == 160]
            self.assertEqual(
                [(r["event"], r["anim"], r["timer"]) for r in entry],
                [
                    ("dispatch", 0, 0),
                    (mode, 0, -1),
                    ("advance", 0, timer),
                    ("dispatch", 1, timer),
                    ("collision", 1, timer - 1),
                ],
            )
            self.assertEqual(entry[1]["wait"], operand)
        yoshi = self.check_entry("air1", 14, 65, 160, range(1, 39), 0, air=True)
        self.assertEqual(
            [(r["anim"], [h[2] for h in r["hits"]]) for r in yoshi if r["hits"]],
            [(n, [14 if n < 7 else 10] * 3) for n in range(3, 34)],
        )
        samus = self.check_entry("air1", 13, 66, 160, range(1, 39), 0, air=True, facing=-1)
        self.assertEqual([r["anim"] for r in samus if r["hits"]], [4, 5, 11, 12, 18, 19, 25, 26, 30, 31])

    def test_peach_and_zelda_grabs_start_at_zero_without_another_packaged_shift(self):
        for fighter in (9, 19):
            for action, start, length in ((212, 151, 18), (214, 199, 20)):
                with self.subTest(fighter=fighter, action=action):
                    rows = self.check_entry(
                        "grab1", fighter, action, start, range(length), 1, facing=-1 if fighter == 19 else 1
                    )
                    self.assertEqual([r["anim"] for r in rows if r["hits"]], [6, 7] if fighter == 9 else [11, 12])

    def test_peach_jabs_share_creation_counters_not_entry_counters(self):
        first = self.check_entry("jab1", 9, 44, 151, range(1, 10), 0)
        second = self.check_entry("jab1", 9, 45, 160, range(18), 1)
        for rows in (first, second):
            self.assertEqual([r["anim"] for r in rows if r["hits"]], [2, 3])

    def test_grounded_boost_detection_precedes_fresh_entry_and_damage(self):
        rows = [r for r in self.entries if r["run"] == "boost2"]
        detectors = [r for r in rows if r["event"] == "collision" and r["motion"] == 349]
        self.assertEqual([r["anim"] for r in detectors], list(range(1, 35)))
        self.assertEqual([r["anim"] for r in detectors if r["hits"]], list(range(15, 35)))
        transition = [r for r in rows if r["tick"] == 256]
        self.assertEqual(
            [r["event"] for r in transition],
            [
                "collision",
                "test_result",
                "test_result",
                "test_result",
                "detect",
                "motion",
                "update_cmd",
                "absolute",
                "late",
            ],
        )
        self.assertEqual(transition[5]["next"], 350)
        self.assertEqual(
            [(r["motion"], r["anim"], r["timer"]) for r in transition[6:]], [(350, 0, t) for t in (0, -1, 3)]
        )
        self.assertEqual(transition[-1]["hits"], [])
        self.assertEqual([(r["anim"], r["wait"]) for r in rows if r["event"] == "absolute"], [(0, 3), (3, 8)])
        self.assertEqual(
            [(r["tick"], r["id"], r["hurt_id"], r["forced"], r["result"]) for r in rows if r["event"] == "test_result"],
            [(256, 0, 11, 0, 1), (256, 1, 0, 0, 1), (256, 2, 1, 0, 1), (259, 0, 0, 0, 1)],
        )
        (hit,) = [r for r in rows if r["event"] == "process_result"]
        self.assertEqual((hit["tick"], hit["id"], hit["hurt_id"], hit["result"]), (259, 0, 0, 1))
        self.assertEqual((hit["opponent"]["percent"], hit["opponent"]["pending"]), (0, 7))
        (target,) = [r for r in rows if r["event"] == "late" and r["kind"] == 19]
        self.assertEqual((target["tick"], target["percent"]), (259, 7))
        passes = self.check_entry("boost2", 2, 350, 257, [1, 2, *([3] * 5), *range(4, 19)], 1)
        self.assertEqual([r["tick"] for r in passes if r["hits"]], list(range(259, 268)))
        self.assertEqual([r["lag"] for r in passes if r["anim"] == 3], [0, 4, 3, 2, 1])
