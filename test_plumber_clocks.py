"""Offline checks for docs/sweetspot-roster-audit/plumber-clocks.md."""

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


def script_windows(fighter: int, action: int) -> Iterator[tuple[int, int, tuple[int, ...]]]:
    """Inclusive keys and base damage in ID order, retaining same-tick replacements."""
    if action in (345, 346):
        yield 12, 14, (12, 10, 10) if fighter == 21 else (10, 8) if action == 345 else (9, 7)
    elif action in (347, 348):
        first, final, period, damage = (7, 23, 2, 1) if fighter == 0 else (4, 20, 4, 2)
        yield 3, first - 1, (5, 5)
        for start in range(first, final, period):
            yield start, start + period - 1, (damage, damage)
        yield final, final + 1, (3, 3)
    elif fighter == 0:
        yield 8, 9, (2, 2)
        for start in range(12, 28, 3):
            yield start, start + 1, (1, 1) if action == 349 else (1, 1, 1, 1)
        yield 38, 39, (5,) if action == 349 else (3,)
    else:
        yield 8, 8, (3, 3)
        yield 14, 14, (2,)
        yield 21, 21, (2,)
        yield 28, 29, (3,) if action == 349 else (1,)
        yield 38, 39, (4,)


class PlumberClockTests(unittest.TestCase):
    def test_public_windows_and_recorded_neighbors(self) -> None:
        stream = CounterStream()
        self.assertEqual(stream.step(2, 350, 0).action_frame, 1)
        raw: dict[tuple[int, int], dict[int, int]] = defaultdict(dict)
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                key = int(row["character"]), int(row["action"])
                if key[0] in (0, 21) and 345 <= key[1] <= 350:
                    frame = int(row["frame"])
                    self.assertNotIn(frame, raw[key])
                    raw[key][frame] = sum(row[f"hitbox_{i}_status"] == "True" for i in range(1, 5))
        for fighter in (0, 21):
            for action in range(345, 351):
                with self.subTest(fighter=fighter, action=action):
                    windows = tuple(script_windows(fighter, action))
                    result = get_framedata(fighter, action)
                    self.assertCountEqual(
                        [
                            (g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage)
                            for g in result.phase_hitboxes
                            for p in g.phases
                        ],
                        [(i, start, end, value) for start, end, damage in windows for i, value in enumerate(damage)],
                    )
                    first = 10 if action == 349 else 1
                    last = (35, 35, 37, 37, 79, 79)[action - 345]
                    for counter in range(1, last + 1):
                        motion = 350 if action == 349 and counter < first else action
                        player = stream.step(fighter, motion, counter, air=motion in (346, 348, 350))
                        self.assertEqual(player.action_frame, counter)
                    counts = {t: len(damage) for start, end, damage in windows for t in range(start, end + 1)}
                    expected = {t: counts.get(t, 0) for t in range(first, last + 1)}
                    self.assertEqual(raw[fighter, action], expected)
                    self.assertEqual(
                        {
                            t: sum(h.active for h in s.hitboxes)
                            for s in result.segments
                            for t in range(s.start_frame, s.end_frame + 1)
                        },
                        expected,
                    )
                    (summary,) = result.resolved_actions
                    active = [t for t, count in expected.items() if count]
                    self.assertEqual(
                        (summary.first_hitbox_frame, summary.last_hitbox_frame), (min(active), max(active))
                    )

    def test_next_key_predictions_require_recorded_rows(self) -> None:
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        size = data.characterdata[target.character]["size"]
        for fighter, action in product((0, 21), range(345, 351)):
            actor = melee.PlayerState(
                character=melee.Character(fighter), action=melee.Action(action), facing=True, on_ground=True
            )
            rows = data.framedata[actor.character][actor.action]
            keys = set(rows)
            for group in get_framedata(fighter, action).phase_hitboxes:
                for phase in group.phases:
                    with self.subTest(fighter=fighter, action=action, phase=phase.phase_id):
                        self.assertEqual(
                            [p.frame for p in phase.frames], list(range(phase.start_frame, phase.end_frame + 1))
                        )
                        for pose in phase.frames:
                            actor.action_frame = pose.frame - 1
                            row = rows.get(pose.frame)
                            target.position.x = np.float32(pose.x + (row["locomotion_x"] if row else 0))
                            target.position.y = np.float32(pose.y + (row["locomotion_y"] if row else 0) - size)
                            missing = action == 349 and pose.frame < 10
                            self.assertEqual(row is None, missing)
                            contact = data.in_range(actor, target, stage, phase_id=phase.phase_id)
                            self.assertEqual(contact, 0 if missing else pose.frame)
                        actor.action_frame = phase.end_frame
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                        actor.action_frame = phase.start_frame - 1
                        target.position.x = np.float32(1000)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
            self.assertEqual(set(rows), keys)

    def test_doc_third_cape_pose_is_independent_of_zeroed_csv_x(self) -> None:
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        target.position.x, target.position.y = np.float32(20), np.float32(14)
        for motion in (345, 346):
            actor = melee.PlayerState(
                character=melee.Character.DOC,
                action=melee.Action(motion),
                action_frame=11,
                facing=True,
                on_ground=motion == 345,
            )
            self.assertEqual(data.in_range(actor, target, stage), 0)
            self.assertEqual([data.in_range(actor, target, stage, hitbox_id=i) for i in range(3)], [0, 0, 12])
