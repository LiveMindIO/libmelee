"""Offline Ice Shot and Squall Hammer checks. See docs/sweetspot-roster-audit/climber-clocks.md."""

import csv
import unittest
from collections import defaultdict
from collections.abc import Iterator
from importlib.resources import files
from itertools import product

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata
from melee.bot.hitbox_phases import HitboxFrame

CSV_BOUNDS = {341: (1, 59), 342: (1, 50), 343: (79, 89), 344: (1, 69), 345: (1, 78), 346: (1, 69)}
SOLO = (12, 14, 17, 20, 23, 27, 31, 35, 41, 47, 55)
PULSES = {
    343: SOLO,
    344: (10, 14, 18, 23, 28, 34, 41, 52),
    345: SOLO,
    346: (10, 14, 18, 23, 28, 35, 42, 52),
}


def windows(action: int) -> Iterator[tuple[int, int, int, int]]:
    """Engine ID, inclusive bounds and base damage from the ordered waits."""
    if action in (341, 342):
        yield 0, 15, 20, 9
    else:
        for index, key in enumerate(PULSES[action]):
            for slot in (0, 1):
                yield slot, key, key, 2 if index % 2 == 0 else 4


class ClimberClockTests(unittest.TestCase):
    def test_console_fresh_entries_and_carried_counters(self) -> None:
        stream = CounterStream()
        for fighter, actions in ((10, range(341, 347)), (11, (341, 342, 359, 360))):
            for action in actions:
                with self.subTest(fighter=fighter, action=action):
                    air = action in (342, 345, 346, 360)
                    last = 53 if action in (359, 360) else max(end for _, _, end, _ in windows(action)) + 1
                    for raw in range(1, last + 1):
                        self.assertEqual(stream.step(fighter, action, raw, air=air).action_frame, raw)

        for fighter, ground, air in ((10, 343, 345), (10, 344, 346), (11, 359, 360)):
            for motion, raw in ((ground, 33), (air, 34), (air, 34), (air, 35), (ground, 36)):
                player = stream.step(fighter, motion, raw, air=motion == air)
                self.assertEqual((player.action_frame, player.on_ground), (raw, motion == ground))
        self.assertEqual(stream.step(10, 345, 78, air=True).action_frame, 78)
        self.assertEqual(stream.step(10, 343, 79).action_frame, 79)

    def test_csv_slots_and_projectile_markers(self) -> None:
        raw: dict[tuple[int, int], list[tuple[int, tuple[int, ...], bool]]] = defaultdict(list)
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                fighter, action = int(row["character"]), int(row["action"])
                if fighter in (10, 11) and action in CSV_BOUNDS:
                    slots = tuple(i for i in range(1, 5) if row[f"hitbox_{i}_status"] == "True")
                    raw[fighter, action].append((int(row["frame"]), slots, row["projectile"] == "True"))

        for fighter, action in product((10, 11), CSV_BOUNDS):
            with self.subTest(fighter=fighter, action=action):
                result = get_framedata(fighter, action)
                first, last = CSV_BOUNDS[action]
                ice = action in (341, 342)
                active = range(15, 21) if ice else PULSES[action]
                indices = (1,) if ice else (1, 2)
                expected = [(n, indices if n in active else (), ice and n == 7) for n in range(first, last + 1)]
                self.assertCountEqual(raw[fighter, action], expected)
                self.assertCountEqual(
                    [
                        (n, tuple(h.index for h in s.hitboxes if h.active), s.projectile)
                        for s in result.segments
                        for n in range(s.start_frame, s.end_frame + 1)
                    ],
                    expected,
                )
                (summary,) = result.resolved_actions
                keys = [n for n, enabled, marker in expected if enabled or marker]
                self.assertEqual(
                    (summary.first_hitbox_frame, summary.last_hitbox_frame),
                    (min(keys, default=-1), max(keys, default=-1)),
                )

    def test_packaged_phase_windows_and_recorded_poses(self) -> None:
        for fighter, action in product((10, 11), CSV_BOUNDS):
            with self.subTest(fighter=fighter, action=action):
                result = get_framedata(fighter, action)
                self.assertCountEqual(
                    [
                        (g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage)
                        for g in result.phase_hitboxes
                        for p in g.phases
                    ],
                    list(windows(action)),
                )
                poses: dict[int, list[HitboxFrame]] = defaultdict(list)
                for group in result.phase_hitboxes:
                    for phase in group.phases:
                        self.assertEqual(
                            [p.frame for p in phase.frames], list(range(phase.start_frame, phase.end_frame + 1))
                        )
                        for pose in phase.frames:
                            poses[pose.frame].append(pose)
                tolerance = 0.000004 if action in PULSES else {10: 0.0002, 11: 0.011}[fighter]
                for segment in result.segments:
                    recorded = sorted((h.size, h.x, h.y) for h in segment.hitboxes if h.active)
                    for n in range(segment.start_frame, segment.end_frame + 1):
                        static = sorted((p.radius, p.x, p.y) for p in poses.get(n, ()))
                        for slot, pose in zip(recorded, static, strict=True):
                            for observed, modeled in zip(slot, pose, strict=True):
                                self.assertAlmostEqual(observed, modeled, delta=tolerance)

    def test_packaged_predictions_require_movement_at_the_selected_key(self) -> None:
        """Nana 343-346 exercise package lookup only; recruited Nana uses 359/360."""
        data = melee.FrameData()
        stream = CounterStream()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        size = data.characterdata[target.character]["size"]
        for fighter, action in product((10, 11), CSV_BOUNDS):
            rows = data.framedata[melee.Character(fighter)][melee.Action(action)]
            before = set(rows)
            for group in get_framedata(fighter, action).phase_hitboxes:
                for phase in group.phases:
                    with self.subTest(fighter=fighter, action=action, phase=phase.phase_id):
                        for pose in phase.frames:
                            actor = stream.step(fighter, action, pose.frame - 1)
                            self.assertEqual(actor.action_frame, pose.frame - 1)
                            row = rows.get(pose.frame)
                            self.assertEqual(row is None, action == 343)
                            target.position.x = np.float32((row["locomotion_x"] if row else 0) - pose.x)
                            target.position.y = np.float32(pose.y + (row["locomotion_y"] if row else 0) - size)
                            expected = 0 if action == 343 else pose.frame
                            self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), expected)
                            self.assertEqual(data.in_range(actor, target, stage), expected)
                        actor = stream.step(fighter, action, phase.end_frame)
                        self.assertEqual(actor.action_frame, phase.end_frame)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
            self.assertEqual(set(rows), before)
