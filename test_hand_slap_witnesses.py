"""Offline DK Hand Slap collision passes and synthetic post-frame counters."""

import csv
import json
import unittest
from importlib.resources import files
from pathlib import Path

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata

DK = melee.Character.DK
LOOP = melee.Action.DK_SPECIAL_LW_LOOP
ACTIVE = (6, 7, 17, 18)
ENTRIES = {
    151: [["motion", 14, 46, 383, "0x8010dcbc"], ["relative", 0, 2], ["advance", 383, 0]],
    164: [["advance", 383, 13], ["motion", 383, 14, 384, "0x8010dedc"]],
    191: [["advance", 384, 26], ["motion", 384, 27, 384, "0x8010dedc"]],
    218: [["advance", 384, 26], ["motion", 384, 27, 385, "0x8010e020"]],
}


def loop_events(raw: int):
    if raw == 0:
        yield ["absolute", 0, 5]
    if raw in (5, 16):
        for slot in range(4):
            yield ["create"]
            yield ["set_damage", slot, 11]
    if raw in (7, 18):
        yield ["clear"]
        yield ["disable"]
    if raw in (5, 6, 7, 16, 17):
        yield ["relative", raw, 9 if raw == 7 else 1]
    yield ["floor"]
    if raw + 1 in ACTIVE:
        for slot in range(4):
            yield ["place", slot]


class HandSlapWitnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).with_name("test_artifacts") / "hand_slap_passes.jsonl"
        with path.open(encoding="utf-8") as source:
            cls.rows = [json.loads(line) for line in source]
        cls.data = melee.FrameData()
        cls.result = get_framedata(3, 384)

    def test_entry_repeat_exit_and_callback_order(self):
        spans = [(383, 333, range(1, 14)), (384, 334, range(27)), (384, 334, range(27)), (385, 335, range(6))]
        self.assertEqual([r["tick"] for r in self.rows], list(range(151, 224)))
        self.assertEqual(
            [(r["motion"], r["dat"], r["raw"]) for r in self.rows],
            [(motion, dat, raw) for motion, dat, clock in spans for raw in clock],
        )
        previous = 0
        for row in self.rows:
            with self.subTest(tick=row["tick"]):
                events = row["events"]
                self.assertEqual(len(row["passes"]), 3)
                order = [previous, *(e[0] for e in events), *row["passes"]]
                self.assertEqual(order, sorted(set(order)))
                previous = order[-1]
                expected = list(ENTRIES.get(row["tick"], []))
                if row["motion"] == 384:
                    expected.extend(loop_events(row["raw"]))
                self.assertEqual([e[1:3] if e[1] == "place" else e[1:] for e in events], expected)
        self.assertEqual([r["tick"] for r in self.rows if r["hits"]], [169, 170, 180, 181, 196, 197, 207, 208])

    def test_synthetic_console_counters(self):
        stream = CounterStream()
        for row in self.rows:
            player = stream.step(3, row["motion"], row["raw"])
            self.assertEqual(player.action_frame, row["raw"] + int(row["motion"] != 383))

    def test_sparse_csv_and_native_slots_in_both_loops(self):
        for motion in (383, 385):
            adjacent = get_framedata(3, motion)
            self.assertFalse(adjacent.phase_hitboxes)
            self.assertFalse(any(h.active for s in adjacent.segments for h in s.hitboxes))
        (summary,) = self.result.resolved_actions
        self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (6, 18))
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as source:
            raw = [
                (int(r["frame"]), [i for i in range(4) if r[f"hitbox_{i + 1}_status"] == "True"])
                for r in csv.DictReader(source)
                if (r["character"], r["action"]) == ("3", "384")
            ]
        frames = self.data.framedata[DK][LOOP]
        self.assertEqual([key for key, _ in raw], list(range(1, 27)))
        self.assertEqual(sorted(frames), list(range(2, 28)))
        slots = {key + 1: ids for key, ids in raw}
        self.assertEqual(
            {key: [i for i in range(4) if f[f"hitbox_{i + 1}_status"]] for key, f in frames.items()},
            slots,
        )
        self.assertEqual(
            {
                t: [h.index - 1 for h in s.hitboxes if h.active]
                for s in self.result.segments
                for t in range(s.start_frame, s.end_frame + 1)
            },
            slots,
        )
        for row in self.rows:
            if row["motion"] == 384:
                frame = row["raw"] + 1
                ids = [h[0] for h in row["hits"]]
                self.assertEqual(ids, [0, 1, 2, 3] if frame in ACTIVE else [], row["tick"])
                self.assertEqual(slots.get(frame, []), ids, row["tick"])
        for frame in range(8, 17):
            self.assertEqual(self.data.attack_state(DK, LOOP, frame), melee.AttackState.ATTACKING)

    def test_floor_placement_and_static_geometry(self):
        groups = self.result.phase_hitboxes
        self.assertEqual([(g.hitbox_id, g.bone_id) for g in groups], [(i, 0) for i in range(4)])
        for group in groups:
            self.assertEqual([(p.start_frame, p.end_frame) for p in group.phases], [(6, 7), (17, 18)])
            for phase, knockback in zip(group.phases, (20, 30), strict=True):
                combat = phase.combat
                self.assertEqual((combat.damage, combat.angle, combat.base_knockback), (11, 84, knockback))
                self.assertEqual((combat.hits_grounded, combat.hits_aerial), (True, False))
                self.assertEqual([p.frame for p in phase.frames], [phase.start_frame, phase.end_frame])
        for row in self.rows:
            if not row["hits"]:
                continue
            frame = row["raw"] + 1
            sample = self.data.framedata[DK][LOOP].get(frame)
            if sample is None:
                self.fail(f"missing CSV frame {frame}")
            self.assertEqual(row["xy"], [-40, 25.0001])
            places = [e[2:] for e in row["events"] if e[1] == "place"]
            for place, hit, group, dx in zip(places, row["hits"], groups, (-11.8, 0.2, 12.2, 0), strict=True):
                slot, state, damage, radius, x, y, z = hit
                with self.subTest(tick=row["tick"], slot=slot):
                    self.assertEqual(place[0], slot)
                    self.assertEqual([round(v, 5) for v in place[1:]], [x, y, z])
                    self.assertAlmostEqual(x - row["xy"][0], dx, delta=0.0001)
                    self.assertAlmostEqual(y - row["xy"][1], 2, delta=0.0001)
                    self.assertEqual(z, 0)
                    self.assertEqual((state, damage), (2 if frame in (6, 17) else 3, 11))
                    (pose,) = (p for phase in group.phases for p in phase.frames if p.frame == frame)
                    self.assertEqual((pose.x, pose.y, pose.z), (0, 0, 0))
                    self.assertAlmostEqual(pose.radius, radius, delta=0.000005)
                    self.assertAlmostEqual(sample[f"hitbox_{slot + 1}_x"], 0 if slot == 2 else dx, delta=0.0001)

    def test_next_frame_prediction_and_ground_mask(self):
        actor = melee.PlayerState(character=DK, action=LOOP, facing=True, on_ground=True)
        target = melee.PlayerState(character=melee.Character.FOX)
        stage = melee.Stage.FINAL_DESTINATION
        for frame in range(1, 28):
            actor.action_frame = frame
            expected = next((t for t in ACTIVE if t > frame), 0)
            for grounded in (True, False):
                with self.subTest(frame=frame, grounded=grounded):
                    target.on_ground = grounded
                    self.assertEqual(self.data.in_range(actor, target, stage), expected)
                    for slot in range(4):
                        prediction = self.data.in_range(actor, target, stage, hitbox_id=slot)
                        self.assertEqual(prediction, expected if grounded else 0)
        self.assertNotIn(1, self.data.framedata[DK][LOOP])
