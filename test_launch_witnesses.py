"""Compare native launch and Thunder clocks with recorded and synthetic Console counters."""

import hashlib
import json
import unittest
from pathlib import Path
from typing import NamedTuple

from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv

FIXTURE = Path(__file__).with_name("test_artifacts") / "launch_passes.jsonl"
MISFIRE = "missilefull"


class Sample(NamedTuple):
    tick: int
    motion: int
    raw: int
    script: int
    recorded: int | None
    air: int
    state: int
    damage: int
    percent: int


def records():
    return map(json.loads, FIXTURE.read_bytes().splitlines())


def samples(port):
    for tick, count, motion, raw, script, parsed, air, state, damage, percent in port["spans"]:
        for i in range(count):
            recorded = None if parsed is None else parsed + i
            yield Sample(tick + i, motion, raw + i, script + i, recorded, air, state, damage, percent)


class LaunchWitnessTests(unittest.TestCase):
    def test_alignment_and_recorded_counters_through_synthetic_packets(self):
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "800c33d7729d3bd7f676db1dbf4d3ee0704ce58fce8f3af17f96ba8461ac658d",
        )
        # Fighter, samples across both ports, release + flight or Thunder attack samples, active samples.
        expected = {
            "skull": (23, 138, 80, 72),
            "pikaskull": (12, 138, 80, 72),
            "thunder": (23, 240, 66, 18),
            "pikathunder": (12, 240, 66, 18),
            "missile": (17, 138, 86, 78),
            "missilefull2": (17, 158, 88, 80),
            MISFIRE: (17, 158, 88, 80),
        }
        for run in records():
            name = run["run"]
            fighter, count, targets, active = expected.pop(name)
            self.assertEqual(run["fighter"], fighter)
            self.assertEqual(len(run["ports"]), 2)
            alignment = [count // 2 + 1, count, count, 0, count]
            self.assertEqual(run["alignment"], None if name == MISFIRE else alignment)
            for p, port in enumerate(run["ports"], 1):
                stream = CounterStream()
                motions = {port["create"][1]}
                if "charge" in port:
                    motions.add(351 if fighter == 17 else 350)
                for tick, row in zip(range(150, 150 + count // 2), samples(port), strict=True):
                    with self.subTest(run=name, port=p, tick=tick):
                        self.assertEqual(row.tick, tick)
                        player = stream.step(fighter, row.motion, row.raw, air=bool(row.air))
                        if name == MISFIRE:
                            self.assertIsNone(row.recorded)
                        else:
                            self.assertEqual(player.action_frame, row.recorded)
                        if row.motion in motions:
                            targets -= 1
                            self.assertEqual(player.action_frame, row.raw + 1)
                        active -= int(row.state != 0)
            self.assertEqual((targets, active), (0, 0), name)
        self.assertFalse(expected)

    def test_release_creates_but_flight_owns_the_first_active_pass(self):
        for run in records():
            name, fighter = run["run"], run["fighter"]
            if name in ("thunder", "pikathunder"):
                continue
            if fighter == 17:
                releases, writes = ((348, 354), [25]) if name == MISFIRE else ((347, 353), [10, 9])
                flight, first, length = 351, 172, 40
                radius = 4.6872 if name == MISFIRE else 3.5154
            else:
                releases, writes = (347, 352), [4, 7 if fighter == 23 else 9]
                flight, first, length = 350, 168, 36
                radius = 3.906
            for air, (release, port) in enumerate(zip(releases, run["ports"], strict=True)):
                with self.subTest(run=name, port=air + 1):
                    start = first + 9 * air
                    self.assertEqual(port["charge"], 20)
                    self.assertEqual(port["create"], [start, release, 4, writes])
                    self.assertAlmostEqual(port["radius"], radius, delta=1e-6)
                    self.assertAlmostEqual(port["dx"], 4 if name == MISFIRE else 26 / 15, delta=1e-6)
                    rows = {r.tick: r for r in samples(port)}
                    for i in range(4):
                        r = rows[start - 4 + i]
                        self.assertEqual((r.motion, r.raw, r.script, r.air), (release, i, i, air))
                        self.assertEqual((r.state, r.damage, r.percent), (0, 0, 0))
                    clipped = name == "missile" and air == 1
                    for i in range(38 if clipped else length):
                        r = rows[start + i]
                        self.assertEqual((r.motion, r.raw, r.script, r.air), (flight, 4 + i, 4 + i, 1))
                        self.assertEqual(
                            (r.state, r.damage, r.percent), (2 if i == 0 else 3, writes[-1], int(fighter == 23))
                        )
                    if clipped:
                        self.assertEqual((max(rows), rows[218].raw, port["disable"]), (218, 41, []))
                    else:
                        self.assertEqual(port["disable"], [[start + length, flight + 1, length + 4]])
                        end = rows[start + length]
                        self.assertEqual((end.motion, end.raw, end.script, end.state), (flight + 1, 0, 0, 0))

    def test_double_misfire_diverges_from_the_recorded_ordinary_launch(self):
        runs = {r["run"]: r for r in records()}
        ordinary, misfire = runs["missilefull2"], runs[MISFIRE]
        pairs = [
            (a, b)
            for left, right in zip(ordinary["ports"], misfire["ports"], strict=True)
            for a, b in zip(samples(left), samples(right), strict=True)
        ]
        self.assertEqual(sum(a.motion != b.motion for a, b in pairs), 13)
        self.assertEqual(sum(a.raw != b.raw for a, b in pairs), 5)
        historical = get_raw_framedata_csv(17, 351).rows
        self.assertEqual([int(r["frame"]) for r in historical], list(range(4, 44)))
        for row in historical:
            radius = float(row["hitbox_1_size"])
            self.assertAlmostEqual(radius, misfire["ports"][0]["radius"], delta=1e-6)
            self.assertGreater(radius, ordinary["ports"][0]["radius"])

    def test_thunder_wait_and_attack_wrap_without_reactivation(self):
        for run in records():
            if run["run"] not in ("thunder", "pikathunder"):
                continue
            pichu = run["fighter"] == 23
            damage, recoil = (13, 3) if pichu else (17, 0)
            for air, port in enumerate(run["ports"]):
                with self.subTest(run=run["run"], port=air + 1):
                    attack = 365 if air else 361
                    wait = 200 if air else 168
                    start = (228 if air else 189) + int(pichu)
                    self.assertEqual(port["create"], [start, attack, 0, [damage]])
                    self.assertEqual(port["clear"], start + 9)
                    self.assertEqual(port["disable"], [[start + 9, attack, 9]])
                    rows = {r.tick: r for r in samples(port)}
                    for tick in range(wait, start + 33):
                        r = rows[tick]
                        attacking = tick >= start
                        i = tick - (start if attacking else wait)
                        self.assertEqual(r.motion, attack if attacking else attack - 1)
                        self.assertEqual((r.raw, r.script, r.recorded, r.air), (i % 10, i, i % 10 + 1, air))
                        self.assertEqual(r.percent, recoil if attacking else 0)
                        if attacking and i < 9:
                            self.assertEqual((r.state, r.damage), (2 if i == 0 else 3, damage))
                        else:
                            self.assertEqual((r.state, r.damage), (0, 0))
                    end = rows[start + 33]
                    self.assertEqual((end.motion, end.raw, end.recorded, end.state), (attack + 1, 0, 1, 0))

    def test_thunder_public_two_is_active_but_has_no_recorded_movement(self):
        for run in records():
            if run["run"] not in ("thunder", "pikathunder"):
                continue
            for motion, port in zip((361, 365), run["ports"], strict=True):
                fighter = run["fighter"]
                with self.subTest(fighter=fighter, motion=motion):
                    data = get_framedata(fighter, motion)
                    movement = {k: s.locomotion_y for s in data.segments for k in range(s.start_frame, s.end_frame + 1)}
                    self.assertEqual(list(movement), [1, *range(3, 11)])
                    native = port["dy"]
                    self.assertEqual(len(native), 10)
                    self.assertAlmostEqual(native[1], 0.628 if motion == 365 else 0, delta=3e-6)
                    csv = get_raw_framedata_csv(fighter, motion).rows
                    self.assertEqual(len(csv), 9)
                    for key, source in enumerate(csv, 1):
                        self.assertEqual(int(source["frame"]), key)
                        public = 1 if key == 1 else key + 1
                        self.assertEqual(source["hitbox_1_status"], str(public <= 9))
                        self.assertAlmostEqual(float(source["locomotion_y"]), native[public - 1], delta=3e-6)
                        self.assertEqual(movement[public], float(source["locomotion_y"]))
                    (phase,) = data.phase_hitboxes[0].phases
                    self.assertEqual((phase.start_frame, phase.end_frame), (1, 9))
                    self.assertEqual(phase.combat.damage, port["create"][3][0])
                    self.assertAlmostEqual(phase.frames[1].radius, port["radius"], delta=1e-6)

    def test_archived_halo_entry_is_distinct_from_the_later_wrap(self):
        halo = {r["run"]: r["halo"] for r in records() if r["halo"]}
        luigi = [[2, 306, 12, 59, 0], [2, 366, 13, 59, 0]]
        self.assertEqual(
            halo,
            {
                "skull": [[2, 288, 12, 59, 1]],
                "pikaskull": [[2, 289, 12, 59, 1]],
                "missile": luigi,
                "missilefull2": luigi,
            },
        )
        stream = CounterStream()
        for run in records():
            for _, _, prior, raw, archived in run["halo"]:
                fighter = run["fighter"]
                self.assertEqual(archived, 0 if fighter == 17 else 1)
                self.assertEqual(stream.step(fighter, prior, raw).action_frame, 60)
                self.assertEqual(stream.step(fighter, 13, 0).action_frame, 1)
