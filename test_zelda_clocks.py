"""Offline checks for docs/sweetspot-roster-audit/zelda-clocks.md."""

import csv
import json
import unittest
from collections import defaultdict
from importlib.resources import files
from itertools import pairwise
from pathlib import Path

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv
from melee.bot.hitbox_phases import HitboxFrame

CSV_KEYS = {
    341: range(1, 60),
    342: range(2, 61),
    349: range(1, 34),
    352: range(1, 34),
    353: range(35, 55),
    354: range(2, 63),
}
AIR = (342, 352, 353, 354)
PULSES = (12, 15, 18, 21, 24, 27)
# Known discrepancies at 813b60f. Set each to zero with its corresponding correction.
AIR_N_PUBLIC_LAG = 1
REAPPEAR_CSV_LAG = 1


def recorded_slots(motion: int, key: int) -> tuple[int, ...]:
    if motion in (341, 342) and key in PULSES:
        return (1, 2, 3, 4)
    if motion in (349, 352) and key in (10, 11):
        return (1,)
    return ()


def phase_windows(motion: int, air_n_lag: int) -> list[tuple[int, int, str, int, int, int, list[int]]]:
    if motion in (341, 342):
        windows = []
        for hitbox_id in range(4):
            for index, raw in enumerate(PULSES, 1):
                key = raw + (air_n_lag if motion == 342 else 0)
                damage = (5, 5, 4, 4) if raw == 27 else (1, 1, 2, 2)
                windows.append((hitbox_id, 0, f"{hitbox_id}:0:{index}", key, key, damage[hitbox_id], [key]))
        return windows
    # 353 shares the startup script. 354 has a static time-zero create at local key 1.
    keys = [1] if motion == 354 else [10, 11]
    return [(0, 3, "0:3:1", keys[0], keys[-1], 4, keys)]


class ZeldaClockTests(unittest.TestCase):
    def test_fresh_and_carried_counters(self) -> None:
        stream = CounterStream()
        for motion, last in ((341, 59), (342, 59), (349, 33), (352, 33)):
            for raw in range(1, last + 1):
                actor = stream.step(19, motion, raw, air=motion in AIR)
                self.assertEqual((actor.action_frame, actor.on_ground), (raw, motion not in AIR))
        for ground, air, keys in ((341, 342, PULSES), (349, 352, (10, 11))):
            for source, dest in ((ground, air), (air, ground)):
                for key in keys:
                    with self.subTest(source=source, dest=dest, key=key):
                        stream.step(19, source, key - 1, air=source == air)
                        for raw in (key, key, key + 1):
                            actor = stream.step(19, dest, raw, air=dest == air)
                            self.assertEqual((actor.action_frame, actor.on_ground), (raw, dest == ground))

    def test_travel_switches_and_ground_loss_during_reappearance(self) -> None:
        stream = CounterStream()
        for motion in (350, 353, 353, 350):
            self.assertEqual(stream.step(19, motion, 34, air=motion == 353).action_frame, 34)
        # Wall contact after losing the floor goes straight from 350 to a fresh 354.
        self.assertEqual(stream.step(19, 354, 1, air=True).action_frame, 1)
        for switch_at in (2, 3, 8):
            stream.step(19, 350, 34)
            for raw in range(1, switch_at):
                self.assertEqual(stream.step(19, 351, raw).action_frame, raw)
            for raw in (switch_at, switch_at, switch_at + 1):
                self.assertEqual(stream.step(19, 354, raw, air=True).action_frame, raw)

    def test_csv_keys_and_public_slots(self) -> None:
        rows: dict[int, list[dict[str, str]]] = defaultdict(list)
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                if row["character"] == "19" and 341 <= int(row["action"]) <= 354:
                    rows[int(row["action"])].append(row)
        for motion in (350, 351):
            self.assertNotIn(motion, rows)
        for motion, keys in CSV_KEYS.items():
            with self.subTest(motion=motion):
                historical_lag = int(motion in (342, 354))
                public_lag = {342: AIR_N_PUBLIC_LAG, 354: REAPPEAR_CSV_LAG}.get(motion, 0)
                self.assertEqual([int(row["frame"]) for row in rows[motion]], list(keys))
                expected = []
                for key, row in zip(keys, rows[motion], strict=True):
                    slots = tuple(i for i in range(1, 5) if row[f"hitbox_{i}_status"] == "True")
                    self.assertEqual(slots, recorded_slots(motion, key - historical_lag))
                    self.assertEqual((row["iasa"], row["projectile"]), ("False", "False"))
                    if motion == 353:
                        self.assertAlmostEqual(float(row["locomotion_y"]), 4.2, delta=0.000004)
                    expected.append((key - historical_lag + public_lag, slots))
                result = get_framedata(19, motion)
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
                active = [key for key, slots in expected if slots]
                self.assertEqual(summary.total_frames, expected[-1][0])
                self.assertEqual(
                    (summary.first_hitbox_frame, summary.last_hitbox_frame),
                    (min(active, default=-1), max(active, default=-1)),
                )

        for ground, air in zip(rows[341], rows[342], strict=True):
            for name in ground.keys() - {"action", "frame"}:
                if name.startswith("hitbox_") and name.endswith("_y"):
                    self.assertAlmostEqual(float(ground[name]), float(air[name]), delta=0.00000014)
                else:
                    self.assertEqual(ground[name], air[name])
        raw = get_raw_framedata_csv(19, 342, frame_start=12, frame_end=13)
        self.assertEqual([(r["frame"], r["hitbox_1_status"]) for r in raw.rows], [("12", "False"), ("13", "True")])

    def test_vertical_reappearance_recording_matches_previous_counter(self) -> None:
        # The published collision tests cover slot lifetime. Here only the change in height identifies a CSV row.
        path = Path(__file__).with_name("test_artifacts") / "collision_passes.jsonl"
        with path.open(encoding="utf-8") as source:
            passes = [
                r
                for r in map(json.loads, source)
                if (r["run"], r["kind"], r["event"]) == ("distant1", 19, "collision") and 292 <= r["tick"] <= 303
            ]
        self.assertEqual([r["tick"] for r in passes], list(range(292, 304)))
        raw = get_raw_framedata_csv(19, 354)
        dy = {int(row["frame"]): float(row["locomotion_y"]) for row in raw.rows}
        self.assertEqual(list(dy), list(CSV_KEYS[354]))
        parsed = get_framedata(19, 354)
        public = {n: s.locomotion_y for s in parsed.segments for n in range(s.start_frame, s.end_frame + 1)}
        for key, (before, after) in enumerate(pairwise(passes), 1):
            self.assertEqual((after["motion"], after["anim"]), (354, key))
            delta = after["xy"][1] - before["xy"][1]
            self.assertEqual([k for k, y in dy.items() if abs(y - delta) < 0.0001], [key + 1])
            self.assertEqual(public[key + REAPPEAR_CSV_LAG], dy[key + 1])
        for key in range(3, 63):
            expected = dy[key - 1] * 0.9 if key <= 9 else max(0, dy[key - 1] - 0.073)
            self.assertAlmostEqual(dy[key], expected, delta=0.000006)

    def test_source_and_public_phases_and_recorded_geometry(self) -> None:
        with files("melee").joinpath("hitbox_catalog.json").open("r", encoding="utf-8") as source:
            catalog = json.load(source)["actions"]
        for motion in (350, 351):
            self.assertNotIn(f"19:{motion}", catalog)
        for motion in CSV_KEYS:
            with self.subTest(motion=motion):
                self.assertEqual(
                    [
                        (
                            g["hitbox_id"],
                            g["bone_id"],
                            p["phase_id"],
                            p["start_frame"],
                            p["end_frame"],
                            p["combat"]["damage"],
                            [f[0] for f in p["frames"]],
                        )
                        for g in catalog[f"19:{motion}"]
                        for p in g["phases"]
                    ],
                    phase_windows(motion, air_n_lag=1),
                )
                result = get_framedata(19, motion)
                self.assertIsNone(result.phase_data_error)
                windows = []
                poses: dict[int, list[HitboxFrame]] = defaultdict(list)
                for group in result.phase_hitboxes:
                    for phase in group.phases:
                        self.assertTrue(phase.combat.hits_grounded and phase.combat.hits_aerial)
                        windows.append(
                            (
                                group.hitbox_id,
                                group.bone_id,
                                phase.phase_id,
                                phase.start_frame,
                                phase.end_frame,
                                phase.combat.damage,
                                [p.frame for p in phase.frames],
                            )
                        )
                        for pose in phase.frames:
                            poses[pose.frame].append(pose)
                self.assertEqual(windows, phase_windows(motion, AIR_N_PUBLIC_LAG))
                if motion in (353, 354):
                    continue
                for segment in result.segments:
                    slots = sorted((h for h in segment.hitboxes if h.active), key=lambda h: h.x)
                    for key in range(segment.start_frame, segment.end_frame + 1):
                        samples = sorted(poses.get(key, []), key=lambda p: p.x)
                        for slot, pose in zip(slots, samples, strict=True):
                            self.assertAlmostEqual(slot.x, pose.x, delta=0.000002)
                            self.assertAlmostEqual(slot.y, pose.y, delta=0.000002)
                            self.assertAlmostEqual(slot.size, pose.radius, delta=0.000002)

    def test_predictions_from_native_counters_including_air_n_discrepancy(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        size = data.characterdata[target.character]["size"]
        for motion in (341, 342, 349, 352):
            lag = AIR_N_PUBLIC_LAG if motion == 342 else 0
            native_keys = PULSES if motion in (341, 342) else (10, 11)
            for group in get_framedata(19, motion).phase_hitboxes:
                samples = ((phase, pose) for phase in group.phases for pose in phase.frames)
                for native, (phase, pose) in zip(native_keys, samples, strict=True):
                    with self.subTest(motion=motion, phase=phase.phase_id, native=native):
                        actor = stream.step(19, motion, native - 1, air=motion in AIR)
                        actor.facing = True
                        row = data.framedata[actor.character][actor.action][pose.frame]
                        target.position.x = np.float32(pose.x + row["locomotion_x"])
                        target.position.y = np.float32(pose.y + row["locomotion_y"] - size)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), native + lag)
                        self.assertEqual(data.in_range(actor, target, stage), native + lag)
                        target.position.x = np.float32(1000)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                for phase in group.phases:
                    with self.subTest(motion=motion, phase=phase.phase_id):
                        actor = stream.step(19, motion, phase.end_frame, air=motion in AIR)
                        actor.facing = True
                        target.position.x = np.float32(phase.frames[-1].x)
                        target.position.y = np.float32(phase.frames[-1].y - size)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)

    def test_static_teleport_poses_and_sparse_movement(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        for motion, counter in ((353, 34), (354, 8)):
            actor = stream.step(19, motion, counter, air=True)
            actor.facing = True
            rows = data.framedata[actor.character][actor.action]
            expected = set(CSV_KEYS[353]) if motion == 353 else set(range(1 + REAPPEAR_CSV_LAG, 62 + REAPPEAR_CSV_LAG))
            self.assertEqual(set(rows), expected)
            (group,) = get_framedata(19, motion).phase_hitboxes
            (phase,) = group.phases
            for pose in phase.frames:
                with self.subTest(motion=motion, key=pose.frame):
                    target.position.x = np.float32(pose.x)
                    target.position.y = np.float32(pose.y - data.characterdata[target.character]["size"])
                    probes = [counter]
                    if pose.frame not in expected:
                        probes.append(pose.frame - 1)  # Artificial lookup just before a missing movement row.
                    for key in probes:
                        actor.action_frame = key
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                        self.assertEqual(data.in_range(actor, target, stage), 0)
            self.assertEqual(set(rows), expected)
