"""Offline checks for docs/sweetspot-roster-audit/ness-clocks.md."""

import csv
import json
import math
import unittest
from importlib.resources import files

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv
from melee.bot.hitbox_phases import HitboxPhaseError, get_hitbox_phases

NESS = melee.Character.NESS
LAUNCH = melee.Action.NESS_SPECIAL_AIR_HI
STAGE = melee.Stage.FINAL_DESTINATION
CLEAN = "0:0:1"
LATE = "0:0:2"


class NessClockTests(unittest.TestCase):
    def test_console_fresh_and_carried_air_counters(self) -> None:
        stream = CounterStream()
        self.assertEqual((NESS.value, LAUNCH.value), (8, 365))
        for raw in range(70):
            actor = stream.step(8, 365, raw, air=True)
            self.assertEqual((actor.action_frame, actor.on_ground), (raw + 1, False))
        for raw in (1, 8, 9, 35, 36):
            self.assertEqual(stream.step(8, 361, raw - 1).action_frame, raw)
            for counter in (raw, raw, raw + 1):
                self.assertEqual(stream.step(8, 365, counter, air=True).action_frame, counter + 1)

    def test_recorded_launch_identifies_the_missing_tick(self) -> None:
        raw = get_raw_framedata_csv(8, 365)
        self.assertEqual((raw.resolved_action_ids, raw.truncated, raw.row_count), ((365,), False, 69))
        with files("melee").joinpath("framedata.csv").open(encoding="utf-8") as source:
            stored = tuple(r for r in csv.DictReader(source) if (r["character"], r["action"]) == ("8", "365"))
        self.assertEqual(raw.rows, stored)
        self.assertEqual([int(r["frame"]) for r in raw.rows], list(range(1, 70)))
        first = raw.rows[0]
        x, y = float(first["hitbox_1_x"]), float(first["hitbox_1_y"])
        vertical = abs(x) / math.hypot(x, y)

        def rise(t: int) -> float:
            # Only through the first nonpositive delta; the recorder clips falls to zero.
            return max(0.0, (3.6 - 0.072 * (t + 1)) * vertical - 0.017 * max(0, t - 8))

        for row in raw.rows:
            key = int(row["frame"])
            with self.subTest(source=key):
                self.assertEqual((row["projectile"], row["iasa"], row["locomotion_x"]), ("False", "False", "0"))
                other = row["hitbox_2_status"], row["hitbox_3_status"], row["hitbox_4_status"]
                self.assertEqual(other, ("False",) * 3)
                self.assertEqual(row["hitbox_1_status"], str(key <= 35))
                if key <= 35:
                    self.assertEqual(float(row["hitbox_1_size"]), 5.6637 if key <= 8 else 3.906)
                    self.assertAlmostEqual(float(row["hitbox_1_x"]), -3.47081, delta=1e-5)
                    self.assertAlmostEqual(float(row["hitbox_1_y"]), 0.55810, delta=1e-5)
                dy = float(row["locomotion_y"])
                if key >= 42:
                    self.assertEqual(dy, 0)
                else:
                    matches = [t for t in range(43) if abs(rise(t) - dy) < 4e-6]
                    self.assertEqual(matches, [0 if key == 1 else key])
        for state, key in (("attacking", "35"), ("cooldown", "36")):
            filtered = get_raw_framedata_csv(8, 365, frame_start=35, frame_end=36, attack_state=state)
            self.assertEqual([r["frame"] for r in filtered.rows], [key])

    def test_source_and_public_body_phases(self) -> None:
        with files("melee").joinpath("hitbox_catalog.json").open(encoding="utf-8") as source:
            (stored,) = json.load(source)["actions"]["8:365"]
        result = get_framedata(8, 365)
        self.assertIsNone(result.phase_data_error)
        (group,) = result.phase_hitboxes
        self.assertEqual((group.action_id, group.hitbox_id, group.bone_id), (365, 0, 0))
        self.assertEqual((stored["hitbox_id"], stored["bone_id"]), (0, 0))
        expected = (
            (CLEAN, 1, 9, 25, "sweet", "clean PK Thunder 2", 5.6637),
            (LATE, 10, 36, 20, "sour", "late PK Thunder 2", 3.906),
        )
        for phase, source_phase, spec in zip(group.phases, stored["phases"], expected, strict=True):
            phase_id, start, end, damage, spot, label, radius = spec
            bounds = source_phase["phase_id"], source_phase["start_frame"], source_phase["end_frame"]
            self.assertEqual(bounds, (phase_id, start, end))
            self.assertEqual((phase.phase_id, phase.start_frame, phase.end_frame), (phase_id, start, end))
            self.assertEqual((phase.spot, phase.label), (spot, label))
            combat = phase.combat
            self.assertEqual((combat.damage, combat.angle, combat.element, combat.hit_group), (damage, 361, 2, 0))
            self.assertTrue(combat.hits_grounded and combat.hits_aerial)
            self.assertEqual([p.frame for p in phase.frames], list(range(start, end + 1)))
            self.assertEqual([[p.frame, p.x, p.y, p.z, p.radius] for p in phase.frames], source_phase["frames"])
            for pose in phase.frames:
                self.assertEqual((pose.x, pose.z), (0, 0))
                self.assertAlmostEqual(pose.y, 3.5154, delta=1e-6)
                self.assertAlmostEqual(pose.radius, radius, delta=1e-6)
        with self.assertRaises(HitboxPhaseError):
            get_hitbox_phases(8, 365, phase_id=CLEAN, spot="sour")

    def test_selected_next_keys_with_recorded_movement(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        rows = data.framedata[NESS][LAUNCH]
        self.assertEqual(sorted(rows), [1, *range(3, 71)])
        source = get_raw_framedata_csv(8, 365).rows
        before = set(rows)
        target = melee.PlayerState(character=melee.Character.FOX)
        size = data.characterdata[target.character]["size"]
        for phase in get_hitbox_phases(8, 365)[0].phases:
            clean = phase.phase_id == CLEAN
            selected = data.in_range_sweetspot if clean else data.in_range_sourspot
            other = LATE if clean else CLEAN
            for pose in phase.frames:
                key = pose.frame
                if key < 3:  # Entry has no predecessor; public 2 has no independent movement sample.
                    continue
                actor = stream.step(8, 365, key - 2, air=True)
                self.assertEqual(actor.action_frame, key - 1)
                actor.facing = True
                rise = float(source[key - 2]["locomotion_y"])
                for grounded in (False, True):
                    with self.subTest(key=key, grounded=grounded):
                        target.on_ground = grounded
                        target.position.y = np.float32(0 if grounded else 20)
                        target.position.x = np.float32(0)
                        edge = target.position.y + 2 * size + pose.radius - pose.y - rise
                        actor.position.y = np.float32(edge - 0.001)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), key)
                        self.assertEqual(selected(actor, target, STAGE), key)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id=other), 0)
                        actor.position.y = np.float32(edge + 0.001)
                        self.assertEqual(data.in_range(actor, target, STAGE, phase_id=phase.phase_id), 0)
                        actor.position.y = np.float32(edge - 0.001)
                        target.position.x = np.float32(1000)
                        self.assertEqual(selected(actor, target, STAGE), 0)
        self.assertEqual(set(rows), before)

    def test_entry_replacement_and_clear(self) -> None:
        stream = CounterStream()
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=False)
        target.position.y = np.float32(40 + 3.5154 - data.characterdata[target.character]["size"])
        actor = stream.step(8, 365, 0, air=True)
        actor.position.y = np.float32(40)
        self.assertEqual(data.in_range(actor, target, STAGE, phase_id=CLEAN), 3)
        self.assertEqual(data.in_range(actor, target, STAGE), 3)
        actor.action_frame = 0  # Artificial pre-entry lookup only.
        self.assertEqual(data.in_range_sweetspot(actor, target, STAGE), 1)
        for raw, sweet, sour in ((7, 9, 10), (8, 0, 10), (9, 0, 11), (34, 0, 36), (35, 0, 0), (36, 0, 0)):
            actor = stream.step(8, 365, raw, air=True)
            actor.position.y = np.float32(40)
            self.assertEqual(data.in_range_sweetspot(actor, target, STAGE), sweet)
            self.assertEqual(data.in_range_sourspot(actor, target, STAGE), sour)
            self.assertEqual(data.in_range(actor, target, STAGE, hitbox_id=0), sweet or sour)
            if raw == 34:
                self.assertEqual(data.in_range(actor, target, STAGE), 36)
