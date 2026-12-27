"""Replay compact POST_FRAME spans through Console; compare separate collision passes."""

import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

from frame_witness import CounterStream
from melee.bot.framedata_query import get_raw_framedata_csv

FIXTURE = Path(__file__).with_name("test_artifacts") / "rollout_passes.jsonl"


def records():
    return map(json.loads, FIXTURE.read_bytes().splitlines())


class RolloutWitnessTests(unittest.TestCase):
    def test_recording_controls_and_adjacent_frame_misses(self):
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "7e5693bd100853dd8b848ee98cb710c7a2e374ee370d72fa33579190967abef4",
        )
        rows = list(records())
        self.assertEqual([r["run"] for r in rows], ["original", "mirror", "hit", "loft", "end", "turn", "roll", "edge"])
        for r in rows:
            _, _, early, misses, late = r["alignment"]
            self.assertEqual(misses, 0)
            self.assertGreater(min(early, late), 0)
            self.assertEqual(r["comparison"][0], 1048)
        for field, totals in (("alignment", [1423, 2146, 603, 0, 595]), ("comparison", [8384, 1771, 1445])):
            self.assertEqual([sum(c) for c in zip(*(r[field] for r in rows), strict=True)], totals)

    def test_recorded_startup_freeze_and_end_through_synthetic_packets(self):
        counts = Counter()
        for row in records():
            streams = {1: CounterStream(), 2: CounterStream()}
            for port, frame, length, motion, raw, rate, public in row["post"]:
                with self.subTest(run=row["run"], port=port, frame=frame):
                    startup = motion in (346, 347, 354, 355)
                    end = motion in (352, 353, 360, 361)
                    self.assertEqual((raw, rate, public), (int(startup), int(startup or end), 1))
                    if startup or end:
                        self.assertEqual(length, 15 if startup else 32)
                    for i in range(length):
                        player = streams[port].step(15, motion, raw + rate * i, air=motion >= 354)
                        self.assertEqual(player.action_frame, public + rate * i)
                    counts[motion] += length
        self.assertEqual(
            [counts[m] for m in range(346, 363)],
            [90, 75, 383, 182, 411, 162, 32, 32, 30, 30, 130, 18, 599, 0, 32, 64, 54],
        )
        self.assertEqual(sum(counts.values()), 2324)

    def test_movement_entry_and_fall_wrap(self):
        entries = Counter()
        for row in records():
            for port, frame, previous, motion, raw in row["movement"]:
                with self.subTest(run=row["run"], port=port, frame=frame):
                    if motion == 244:
                        self.assertEqual((previous, frame, raw), (39, 31, list(range(22))))
                    else:
                        self.assertIn(previous, (360, 361))
                        self.assertEqual(raw, [i % 8 for i in range(len(raw))])
                    stream = CounterStream()
                    for counter in raw:
                        self.assertEqual(stream.step(15, motion, counter, air=True).action_frame, counter + 1)
                    entries[motion, len(raw)] += 1
        self.assertEqual(entries, {(244, 22): 6, (35, 28): 1, (35, 24): 1, (35, 1): 1})

    def test_frozen_passes_keep_distinct_slots_and_transition_before_post_frame(self):
        slots_seen = Counter()
        differences = []
        contacts = []
        for r in records():
            post = {}
            for port, frame, length, motion, _, _, _ in r["post"]:
                for t in range(frame, frame + length):
                    self.assertNotIn((port, t), post)
                    post[port, t] = motion
            for port, tick, length, motion, slots, damage in r["collision"]:
                slots_seen[motion, tuple(slots)] += length
                self.assertEqual(0 in slots, damage is not None)
                for t in range(tick, tick + length):
                    if post[port, t - 123] != motion:
                        differences.append((r["run"], port, t, motion, slots, damage, post[port, t - 123]))
            if "contact" in r:
                contacts.append((r["run"], r["contact"]))
        self.assertEqual(differences, [("hit", 1, 278, 350, [0, 1, 2], 18, 362)])
        self.assertEqual(contacts, [("hit", [278, 350, 0, 362, 18, 362, 87, 18])])
        self.assertEqual(
            slots_seen,
            {
                (350, (0,)): 62,
                (350, (0, 1, 2)): 106,
                (350, (1, 2)): 216,
                (351, ()): 162,
                (358, (0,)): 147,
                (358, (0, 1, 2)): 270,
                (362, ()): 53,
            },
        )

    def test_air_release_shape_matches_raw_key_two_at_frozen_counter_zero(self):
        (sample,) = get_raw_framedata_csv(15, 358).rows
        self.assertEqual(sample["frame"], "2")
        geometry = sample["hitbox_1_size"], sample["hitbox_1_x"], sample["hitbox_1_y"]
        total = 0
        for row in records():
            if row["air_geometry"]:
                n, *bounds = row["air_geometry"]
                total += n
                for expected, extremes in zip(geometry, bounds, strict=True):
                    for value in extremes:
                        self.assertAlmostEqual(value, float(expected), delta=2e-6)
        self.assertEqual(total, 417)
