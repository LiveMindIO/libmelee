"""Offline checks for docs/sweetspot-roster-audit/space-animal-clocks.md."""

import csv
import struct
import unittest
from collections import defaultdict
from importlib.resources import files
from itertools import product
from pathlib import Path

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata
from melee.slippstream import EventType
from melee.slpfilestreamer import SLPFileStreamer

REPLAY = Path(__file__).with_name("test_artifacts") / "test_game_1.slp"
PULSES = tuple(range(20, 33, 2))
TRAVEL = {1: 30, 22: 22}
LAUNCH_CSV_END = {1: 29, 22: 22}
AIR = (354, 356, 365)

# XRotN height and launch bone XY at animation time zero, absent from posed_frame().
ENTRY = {
    1: (7.96800092, 3.75667136, 5.03960623),
    22: (9.13000146, 3.25906390, 7.77827752),
}


def csv_end(fighter: int, motion: int) -> int:
    if motion == 356:
        return LAUNCH_CSV_END[fighter]
    return 42 if motion in (353, 354) else 3


def recorded_keys(fighter: int, motion: int) -> tuple[int, ...]:
    if motion in (353, 354):
        return PULSES if fighter == 1 else ()
    if motion == 356:
        return tuple(range(1, LAUNCH_CSV_END[fighter] + 1))
    return (1,)


class SpaceAnimalClockTests(unittest.TestCase):
    def test_console_fresh_starts_and_carried_counters(self) -> None:
        stream = CounterStream()
        for fighter in TRAVEL:
            for motion in (353, 354, 356, 360, 365):
                with self.subTest(fighter=fighter, motion=motion):
                    last = TRAVEL[fighter] if motion == 356 else csv_end(fighter, motion)
                    for key in range(1, last + 1):
                        raw = key - 1 if motion == 356 else key
                        actor = stream.step(fighter, motion, raw, air=motion in AIR)
                        self.assertEqual((actor.action_frame, actor.on_ground), (key, motion not in AIR))
            for ground, air, raw in ((353, 354, 20), (360, 365, 2)):
                for source, dest in ((ground, air), (air, ground)):
                    stream.step(fighter, source, raw - 1, air=source == air)
                    for counter in (raw, raw, raw + 1):
                        actor = stream.step(fighter, dest, counter, air=dest == air)
                        self.assertEqual((actor.action_frame, actor.on_ground), (counter, dest == ground))
            self.assertEqual(stream.step(fighter, 355, 0).action_frame, 1)
            self.assertEqual(stream.step(fighter, 355, 5).action_frame, 6)
            self.assertEqual(stream.step(fighter, 356, 6, air=True).action_frame, 7)

    def test_fox_reflector_replay_entries_repeat_and_switch(self) -> None:
        expected = {}
        for port, start, motion in ((1, 45, 360), (1, 170, 360), (1, 248, 365), (2, 265, 365), (1, 393, 365)):
            for n in range(1, 4):
                expected[port, start + n - 1] = (motion, n, motion == 360)
        for frame, n in enumerate((1, 1, 1, 1, 2, 3), 206):
            expected[2, frame] = (360, n, True)
        expected[1, 482] = (360, 1, True)
        expected[1, 483] = (365, 2, False)
        expected[1, 484] = (365, 3, False)

        stream = SLPFileStreamer(str(REPLAY))
        stream.connect()
        self.addCleanup(stream.shutdown)
        raw = {}
        while event := stream.dispatch():
            packet = event["payload"]
            if not packet or packet[0] != EventType.POST_FRAME.value:
                continue
            frame, port, follower, fighter, motion = struct.unpack_from(">iBBBH", packet, 1)
            if not follower and fighter == 1 and motion in (360, 365):
                raw[port + 1, frame] = (motion, struct.unpack_from(">f", packet, 0x22)[0], not packet[0x2F])
        self.assertEqual(raw, expected)

        console = melee.Console(is_dolphin=False, allow_old_version=True, path=str(REPLAY))
        self.assertTrue(console.connect())
        self.addCleanup(console.stop)
        parsed = {}
        while (state := console.step()) is not None:
            for port, player in state.players.items():
                if (port, state.frame) in expected:
                    self.assertEqual(player.character, melee.Character.FOX)
                    parsed[port, state.frame] = (player.action.value, player.action_frame, player.on_ground)
        self.assertEqual(parsed, raw)

    def test_csv_slots_and_structured_windows_including_empty_falco_holds(self) -> None:
        motions = (353, 354, 356, 360, 365)
        raw: dict[tuple[int, int], list[tuple[int, tuple[int, ...]]]] = defaultdict(list)
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                fighter, motion = int(row["character"]), int(row["action"])
                if fighter in TRAVEL and motion in motions:
                    slots = tuple(i for i in range(1, 5) if row[f"hitbox_{i}_status"] == "True")
                    raw[fighter, motion].append((int(row["frame"]), slots))
        for fighter, motion in product(TRAVEL, motions):
            with self.subTest(fighter=fighter, motion=motion):
                active = recorded_keys(fighter, motion)
                last = csv_end(fighter, motion)
                expected = [(n, (1,) if n in active else ()) for n in range(1, last + 1)]
                self.assertCountEqual(raw[fighter, motion], expected)
                if (fighter, motion) == (1, 356):
                    last = TRAVEL[fighter]
                    active = (1, *range(3, last + 1))
                    expected = [(n, (1,)) for n in active]
                result = get_framedata(fighter, motion)
                self.assertIsNone(result.phase_data_error)
                self.assertFalse(any(s.iasa or s.projectile for s in result.segments))
                self.assertEqual(
                    [
                        (n, tuple(h.index for h in s.hitboxes if h.active))
                        for s in result.segments
                        for n in range(s.start_frame, s.end_frame + 1)
                    ],
                    expected,
                )
                (summary,) = result.resolved_actions
                self.assertEqual(summary.total_frames, last)
                self.assertEqual(
                    (summary.first_hitbox_frame, summary.last_hitbox_frame),
                    (min(active, default=-1), max(active, default=-1)),
                )
                if not active:
                    self.assertEqual(result.phase_hitboxes, ())

    def test_packaged_phases_and_stationary_poses(self) -> None:
        for fighter, motion in product(TRAVEL, (353, 354, 356, 360, 365)):
            if fighter == 22 and motion in (353, 354):
                continue
            with self.subTest(fighter=fighter, motion=motion):
                result = get_framedata(fighter, motion)
                (group,) = result.phase_hitboxes
                if motion in (353, 354):
                    bone, damage = 0, 2
                    windows = [(n, n) for n in PULSES]
                elif motion == 356:
                    bone, damage = (41, 14) if fighter == 1 else (39, 16)
                    windows = [(2, 30)]  # Static FigaTree times 1-29, independent of travel duration.
                else:
                    bone, damage = 3, 5 if fighter == 1 else 8
                    windows = [(1, 1)]
                self.assertEqual((group.action_id, group.hitbox_id, group.bone_id), (motion, 0, bone))
                self.assertEqual([(p.start_frame, p.end_frame) for p in group.phases], windows)
                for index, phase in enumerate(group.phases, 1):
                    self.assertEqual(phase.phase_id, f"0:{bone}:{index}")
                    self.assertEqual(phase.combat.damage, damage)
                    self.assertTrue(phase.combat.hits_grounded and phase.combat.hits_aerial)
                    self.assertEqual(
                        [p.frame for p in phase.frames], list(range(phase.start_frame, phase.end_frame + 1))
                    )
                if motion != 356:
                    poses = {p.frame: p for phase in group.phases for p in phase.frames}
                    for s in result.segments:
                        for slot in (h for h in s.hitboxes if h.active):
                            pose = poses[s.start_frame]
                            self.assertAlmostEqual(slot.x, pose.x, delta=0.000003)
                            self.assertAlmostEqual(slot.y, pose.y, delta=0.000003)
                            self.assertAlmostEqual(slot.size, pose.radius, delta=0.000001)

    def test_vertical_launch_recordings_identify_missing_fox_tick(self) -> None:
        for fighter, speed, threshold, decel in ((1, 3.8, 6, 0.1), (22, 4.2, 4, 0.17)):
            result = get_framedata(fighter, 356)
            (phase,) = result.phase_hitboxes[0].phases
            pivot, x0, y0 = ENTRY[fighter]
            rotated = {0: (pivot - y0, pivot + x0)}
            rotated.update({p.frame - 1: (pivot - p.y, pivot + p.x) for p in phase.frames})
            for segment in result.segments:
                key = segment.start_frame
                with self.subTest(fighter=fighter, public=key):
                    self.assertEqual(segment.end_frame, key)
                    raw = key - 1
                    (slot,) = (h for h in segment.hitboxes if h.active)
                    self.assertAlmostEqual(slot.size, phase.frames[0].radius, delta=0.000001)
                    self.assertEqual(segment.locomotion_x, 0)
                    dy = speed - max(0, raw + 2 - threshold) * decel
                    self.assertAlmostEqual(segment.locomotion_y, dy, delta=0.000004)
                    for candidate in (raw - 1, raw, raw + 1):
                        if 0 <= candidate < TRAVEL[fighter]:
                            x, y = rotated[candidate]
                            error = max(abs(slot.x - x), abs(slot.y - y))
                            if candidate == raw:
                                self.assertLess(error, 0.00002)
                            else:
                                self.assertGreater(error, 0.0003)

    def test_selected_pulses_and_packaged_launch_predictions(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        size = data.characterdata[target.character]["size"]
        for fighter, motion in ((1, 353), (1, 354), (1, 356), (22, 356)):
            rows = data.framedata[melee.Character(fighter)][melee.Action(motion)]
            before = set(rows)
            (group,) = get_framedata(fighter, motion).phase_hitboxes
            for phase in group.phases:
                with self.subTest(fighter=fighter, motion=motion, phase=phase.phase_id):
                    last = TRAVEL[fighter] if motion == 356 else phase.end_frame
                    for pose in phase.frames:
                        if not 1 < pose.frame <= last or (fighter, motion, pose.frame) == (1, 356, 2):
                            continue
                        raw = pose.frame - (2 if motion == 356 else 1)
                        actor = stream.step(fighter, motion, raw, air=motion in AIR)
                        self.assertEqual(actor.action_frame, pose.frame - 1)
                        actor.facing = True
                        if not actor.on_ground:
                            actor.position.y = np.float32(40)
                            actor.speed_y_self = data.characterdata[actor.character]["Gravity"]
                        target.position.x = np.float32(pose.x)
                        center = actor.position.y + pose.y + rows[pose.frame]["locomotion_y"]
                        lower_edge = center - pose.radius - 2 * size
                        target.position.y = np.float32(lower_edge + 0.001)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), pose.frame)
                        if motion == 356:
                            self.assertEqual(data.in_range(actor, target, stage), 0)
                        target.position.y = np.float32(lower_edge - 0.001)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                        target.position.x = np.float32(1000)
                        target.position.y = np.float32(center - size)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                    actor = stream.step(fighter, motion, last - int(motion == 356), air=motion in AIR)
                    self.assertEqual(actor.action_frame, last)
                    actor.facing = True
                    probe = next((p for p in phase.frames if p.frame > last), phase.frames[-1])
                    target.position.x = np.float32(probe.x)
                    target.position.y = np.float32(probe.y - size)
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
            self.assertEqual(set(rows), before)

    def test_reflector_has_no_future_hit_after_entry(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        for fighter, motion in product(TRAVEL, (360, 365)):
            with self.subTest(fighter=fighter, motion=motion):
                (phase,) = get_framedata(fighter, motion).phase_hitboxes[0].phases
                (pose,) = phase.frames
                actor = stream.step(fighter, motion, 1, air=motion == 365)
                actor.facing = True
                target.position.x = np.float32(pose.x)
                target.position.y = np.float32(pose.y - data.characterdata[target.character]["size"])
                self.assertEqual(actor.action_frame, 1)
                self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                actor.action_frame = 0  # Artificial pre-entry control only.
                self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 1)
                target.position.x = np.float32(1000)
                self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
