"""Offline checks for docs/sweetspot-roster-audit/sword-special-clocks.md."""

import struct
import unittest
from itertools import permutations
from pathlib import Path

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata
from melee.slippstream import EventType
from melee.slpfilestreamer import SLPFileStreamer

REPLAY = Path(__file__).with_name("test_artifacts") / "test_game_2.slp"

# Inclusive create/last keys and base damage by engine ID from ordered DAT commands.
DOLPHIN_SLASH = ((5, 5, (13, 10, 10)), (6, 10, (7, 7, 6)))
BLAZER = (
    (9, 9, (5, 5, 5, 3)),
    (10, 11, (2, 2, 2, 1)),
    (12, 13, (2, 2, 2, 1)),
    (14, 15, (2, 2, 2, 1)),
    (16, 17, (1, 1, 1, 1)),
    (18, 19, (1, 1, 1, 1)),
    (20, 21, (1, 1, 1, 1)),
)
WINDOWS = {
    (18, 343): ((5, 10, (7, 7, 7, 7)),),
    (18, 344): ((5, 10, (28, 28, 28, 28)),),
    (18, 347): ((5, 10, (7, 7, 7, 7)),),
    (18, 367): DOLPHIN_SLASH,
    (18, 368): DOLPHIN_SLASH,
    (26, 343): ((5, 10, (6, 6, 6, 6)),),
    (26, 344): ((9, 9, (50, 50, 50)),),
    (26, 347): ((5, 10, (6, 6, 6, 6)),),
    (26, 367): BLAZER,
    (26, 368): BLAZER,
}


def pose_error(slots, poses, fighter):
    """CSV slot order is independent of engine IDs. Roy's third X was zeroed in 062ed4f."""
    return min(
        max(
            max(
                abs(slot.y - pose.y),
                abs(slot.size - pose.radius),
                0 if fighter == 26 and slot.index == 3 else abs(slot.x - pose.x),
            )
            for slot, pose in zip(slots, order, strict=True)
        )
        for order in permutations(poses)
    )


class SwordSpecialClockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = melee.FrameData()

    def test_marth_raw_release_landing_and_up_special(self):
        expected = {
            809: (345, 11),
            **{809 + n: (347 if n < 25 else 343, n) for n in range(1, 34)},
            **{2613 + i: (368, n) for i, n in enumerate((*range(1, 9), 8, 8, 8, 8, 9, 10, 11))},
        }
        stream = SLPFileStreamer(str(REPLAY))
        stream.connect()
        self.addCleanup(stream.shutdown)
        raw = {}
        while event := stream.dispatch():
            packet = event["payload"]
            if not packet or packet[0] != EventType.POST_FRAME.value:
                continue
            frame, port, follower, fighter, action = struct.unpack_from(">iBBBH", packet, 1)
            if frame in expected and (port, follower, fighter) == (2, 0, 18):
                raw[frame] = (action, struct.unpack_from(">f", packet, 0x22)[0])
        self.assertEqual(raw, expected)

        console = melee.Console(is_dolphin=False, allow_old_version=True, path=str(REPLAY))
        self.assertTrue(console.connect())
        self.addCleanup(console.stop)
        parsed = {}
        while (state := console.step()) is not None:
            if state.frame in expected:
                player = state.players[3]
                parsed[state.frame] = (player.action.value, player.action_frame)
                self.assertEqual(player.on_ground, 834 <= state.frame <= 842)
        self.assertEqual(parsed, raw)

    def test_public_windows_and_recorded_pose_neighbors(self):
        stream = CounterStream()
        for (fighter, action), windows in WINDOWS.items():
            with self.subTest(fighter=fighter, action=action):
                result = get_framedata(fighter, action)
                first, last = windows[0][0], windows[-1][1]
                for counter in range(1, last + 2):
                    player = stream.step(fighter, action, counter, air=action in (347, 368))
                    self.assertEqual(player.action_frame, counter)
                self.assertCountEqual(
                    [(g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage)
                     for g in result.phase_hitboxes for p in g.phases],
                    [(i, start, end, value) for start, end, damage in windows for i, value in enumerate(damage)],
                )
                poses = {}
                for group in result.phase_hitboxes:
                    for phase in group.phases:
                        self.assertEqual(
                            [pose.frame for pose in phase.frames],
                            list(range(phase.start_frame, phase.end_frame + 1)),
                        )
                        for pose in phase.frames:
                            poses.setdefault(pose.frame, []).append(pose)
                self.assertEqual(set(poses), set(range(first, last + 1)))
                recorded = {
                    frame: [slot for slot in segment.hitboxes if slot.active]
                    for segment in result.segments
                    for frame in range(segment.start_frame, segment.end_frame + 1)
                }
                start = 9 if (fighter, action) == (26, 343) else 1
                self.assertEqual(min(recorded), start)
                self.assertFalse(recorded[last + 1])
                if start == 1:
                    self.assertFalse(recorded[first - 1])
                summary, = result.resolved_actions
                self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (max(start, first), last))
                self.assertEqual({n for n, slots in recorded.items() if slots}, set(range(max(start, first), last + 1)))
                for n in range(max(start, first), last + 1):
                    slots = recorded[n]
                    if fighter == 26:
                        self.assertEqual([s.x for s in slots if s.index == 3], [0])
                    tolerance = 0.000015 if fighter == 18 or action == 343 else 0.001
                    self.assertLess(pose_error(slots, poses[n], fighter), tolerance)
                    controls = poses.keys() if start == 9 else (n - 1, n + 1)
                    for neighbor in controls:
                        if neighbor != n and neighbor in poses:
                            self.assertGreater(pose_error(slots, poses[neighbor], fighter), 0.63)

    def test_selected_predictions_require_recorded_movement(self):
        stage = melee.Stage.FINAL_DESTINATION
        defender = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        size = self.data.characterdata[defender.character]["size"]
        for fighter, action in WINDOWS:
            with self.subTest(fighter=fighter, action=action):
                attacker = melee.PlayerState(
                    character=melee.Character(fighter), action=melee.Action(action), on_ground=True, facing=True
                )
                rows = self.data.framedata[attacker.character][attacker.action]
                before = set(rows)
                for group in get_framedata(fighter, action).phase_hitboxes:
                    for phase in group.phases:
                        for pose in phase.frames:
                            attacker.action_frame = pose.frame - 1
                            row = rows.get(pose.frame)
                            defender.position.x = np.float32(pose.x + (row["locomotion_x"] if row else 0))
                            defender.position.y = np.float32(pose.y - size + (row["locomotion_y"] if row else 0))
                            hit = self.data.in_range(attacker, defender, stage, phase_id=phase.phase_id)
                            if (fighter, action) == (26, 343) and pose.frame < 9:
                                self.assertIsNone(row)
                                if group.hitbox_id == 0 and pose.frame == 5:
                                    self.assertEqual(hit, 0)
                                else:
                                    self.assertIn(hit, (0, 9, 10))
                            else:
                                self.assertIsNotNone(row)
                                self.assertEqual(hit, pose.frame)
                        attacker.action_frame = phase.end_frame
                        self.assertEqual(self.data.in_range(attacker, defender, stage, phase_id=phase.phase_id), 0)
                self.assertEqual(set(rows), before)
