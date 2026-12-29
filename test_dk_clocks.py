"""Offline checks for docs/sweetspot-roster-audit/dk-clocks.md."""

import csv
import struct
import unittest
from collections.abc import Iterable
from importlib.resources import files
from pathlib import Path

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata
from melee.slippstream import EventType
from melee.slpfilestreamer import SLPFileStreamer

REPLAY = Path(__file__).with_name("test_artifacts") / "test_game_2.slp"
AIR = (377, 378, 380, 382)
CSV_END = {372: 44, 373: 44, 377: 43, 378: 44, 379: 59, 380: 59, 381: 84, 382: 81}

# Ordered DAT commands at unit rate: inclusive keys, base damage in ID order.
RELEASE = ((17, 17, (12, 12)), (18, 21, (10, 10)))
WINDOWS = {
    372: RELEASE,
    373: ((17, 17, (18, 18, 18)), (18, 21, (30, 30, 30))),
    377: RELEASE,
    378: ((17, 17, (16, 16, 16)), (18, 21, (27, 27, 27))),
    379: ((20, 21, (5, 5, 5)),),
    380: ((20, 21, (10, 10)),),
    381: (
        (3, 5, (12, 12)),
        *((n, n + 7, (8, 8, 8)) for n in (19, 27)),
        *((n, n + 7, (3, 3, 3)) for n in (35, 43, 51)),
    ),
    382: (
        (2, 5, (10, 10)),
        *((n, n + 7, (5, 5, 4)) for n in (11, 19, 27, 35)),
        *((n, n + 7, (2, 2, 2)) for n in (43, 51, 59)),
    ),
}


def verified_pose_keys(motion: int, keys: Iterable[int]) -> tuple[int, ...]:
    """382:2 has independent CSV and timer evidence but lacks both catalog poses."""
    return tuple(key for key in keys if (motion, key) != (382, 2))


class DonkeyKongClockTests(unittest.TestCase):
    def test_raw_and_parsed_headbutt_landing_and_aerial_spin(self) -> None:
        expected = {2755 + n: (380 if n <= 38 else 379, n, n > 38) for n in range(1, 60)}
        for start in (556, 1756, 1838, 3119, 3415):
            for n in range(1, 7):
                expected[start + n - 1] = (382, n, False)
        repeats = {11: 3, 20: 3, 27: 3, 37: 3, 45: 2, 55: 2, 60: 2}
        counters = (n for n in range(1, 85) for _ in range(1 + repeats.get(n, 0)))
        for frame, counter in enumerate(counters, 1192):
            expected[frame] = (382, counter, False)

        stream = SLPFileStreamer(str(REPLAY))
        stream.connect()
        self.addCleanup(stream.shutdown)
        raw = {}
        while event := stream.dispatch():
            packet = event["payload"]
            if not packet or packet[0] != EventType.POST_FRAME.value:
                continue
            frame, port, follower, fighter, motion = struct.unpack_from(">iBBBH", packet, 1)
            if frame in expected and (port, follower, fighter) == (1, 0, 3):
                raw[frame] = (motion, struct.unpack_from(">f", packet, 0x22)[0], not packet[0x2F])
        self.assertEqual(raw, expected)

        console = melee.Console(is_dolphin=False, allow_old_version=True, path=str(REPLAY))
        self.assertTrue(console.connect())
        self.addCleanup(console.stop)
        parsed = {}
        while (state := console.step()) is not None:
            if state.frame in expected:
                player = state.players[2]
                self.assertEqual(player.character, melee.Character.DK)
                parsed[state.frame] = (player.action.value, player.action_frame, player.on_ground)
        self.assertEqual(parsed, raw)

    def test_console_preserves_fresh_and_carried_counters(self) -> None:
        stream = CounterStream()
        for ground, air, end in ((372, 377, 44), (373, 378, 44), (379, 380, 59), (381, 382, 84)):
            for source, destination in ((ground, air), (air, ground)):
                with self.subTest(source=source, destination=destination):
                    for n in range(1, end + 1):
                        player = stream.step(3, source, n, air=source in AIR)
                        self.assertEqual(player.action_frame, n)
                    for start, last, _ in WINDOWS[destination]:
                        for n in (start, last, last + 1):
                            stream.step(3, source, n - 1, air=source in AIR)
                            player = stream.step(3, destination, n, air=destination in AIR)
                            self.assertEqual((player.action_frame, player.on_ground), (n, destination == ground))

    def test_recorded_and_parsed_slots_including_inactive_neighbors(self) -> None:
        raw: dict[int, list[tuple[int, tuple[int, ...]]]] = {motion: [] for motion in WINDOWS}
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                motion = int(row["action"])
                if row["character"] == "3" and motion in raw:
                    slots = tuple(i for i in range(1, 5) if row[f"hitbox_{i}_status"] == "True")
                    raw[motion].append((int(row["frame"]), slots))
        for motion, windows in WINDOWS.items():
            with self.subTest(motion=motion):
                active = {
                    n: tuple(range(1, len(damage) + 1))
                    for start, last, damage in windows
                    for n in range(start, last + 1)
                }
                expected = [(n, active.get(n, ())) for n in range(1, CSV_END[motion] + 1)]
                self.assertCountEqual(raw[motion], expected)
                result = get_framedata(3, motion)
                self.assertEqual(
                    [
                        (n, tuple(h.index for h in segment.hitboxes if h.active))
                        for segment in result.segments
                        for n in range(segment.start_frame, segment.end_frame + 1)
                    ],
                    expected,
                )
                self.assertFalse(any(s.iasa or s.projectile for s in result.segments))
                (summary,) = result.resolved_actions
                self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (min(active), max(active)))

    def test_phase_replacements_and_selected_predictions(self) -> None:
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        size = data.characterdata[target.character]["size"]
        for motion, windows in WINDOWS.items():
            with self.subTest(motion=motion):
                actor = melee.PlayerState(
                    character=melee.Character.DK, action=melee.Action(motion), facing=True, on_ground=motion not in AIR
                )
                if motion in AIR:
                    actor.position.y = np.float32(20)
                    actor.speed_y_self = data.characterdata[actor.character]["Gravity"]
                rows = data.framedata[actor.character][actor.action]
                groups = get_framedata(3, motion).phase_hitboxes
                self.assertCountEqual(
                    [
                        (g.hitbox_id, p.combat.damage, tuple(f.frame for f in p.frames))
                        for g in groups
                        for p in g.phases
                    ],
                    [
                        (i, value, verified_pose_keys(motion, range(start, last + 1)))
                        for start, last, damage in windows
                        for i, value in enumerate(damage)
                    ],
                )
                for group in groups:
                    for phase in group.phases:
                        self.assertEqual(
                            [f.frame for f in phase.frames], list(range(phase.start_frame, phase.end_frame + 1))
                        )
                        if motion in (373, 378) and phase.start_frame == 17:
                            self.assertEqual(phase.spot, "sour")
                        for pose in phase.frames:
                            actor.action_frame = pose.frame - 1
                            self.assertIn(pose.frame, rows)
                            row = rows[pose.frame]
                            target.position.x = np.float32(pose.x + row["locomotion_x"])
                            target.position.y = np.float32(actor.position.y + pose.y + row["locomotion_y"] - size)
                            hit = data.in_range(actor, target, stage, phase_id=phase.phase_id)
                            self.assertEqual(hit, pose.frame, (motion, phase.phase_id, pose.frame))
                        actor.action_frame = phase.end_frame
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)

    def test_aerial_spin_relative_wait_matches_recorded_second_key(self) -> None:
        # Unblended time-2 transforms for the two creates at DAT 17108 and 17128.
        poses = ((2.43421172, 6.74203971), (-0.08991118, 18.44669787))
        second = next(s for s in get_framedata(3, 382).segments if s.start_frame == 2)
        for slot, (x, y) in zip((s for s in second.hitboxes if s.active), poses, strict=True):
            self.assertAlmostEqual(slot.x, x, delta=0.00001)
            self.assertAlmostEqual(slot.y, y, delta=0.00001)
            self.assertAlmostEqual(slot.size, 6.2496, delta=0.00001)
        data = melee.FrameData()
        actor = melee.PlayerState(
            character=melee.Character.DK, action=melee.Action(382), action_frame=1, facing=True, on_ground=False
        )
        actor.position.y = np.float32(20)
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        target.position.x, target.position.y = np.float32(18), np.float32(22)
        self.assertEqual(data.in_range(actor, target, melee.Stage.FINAL_DESTINATION), 2)
        for phase in ("0:29:1", "1:51:1"):
            self.assertEqual(data.in_range(actor, target, melee.Stage.FINAL_DESTINATION, phase_id=phase), 0)
        for phase, (x, y) in zip(("0:29:1", "1:51:1"), poses, strict=True):
            target.position.x = np.float32(x)
            target.position.y = np.float32(20 + y + second.locomotion_y - data.characterdata[target.character]["size"])
            self.assertEqual(data.in_range(actor, target, melee.Stage.FINAL_DESTINATION), 2)
            self.assertEqual(data.in_range(actor, target, melee.Stage.FINAL_DESTINATION, phase_id=phase), 3)
