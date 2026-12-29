"""Archived POST clocks for fourteen observed fighter and motion pairs."""

import csv
import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path
from typing import NamedTuple

import melee
from frame_witness import CounterStream

FIXTURE = Path(__file__).parent / "test_artifacts" / "collision_clocks.jsonl"


class Run(NamedTuple):
    ordinal: int
    frame: int
    port: int
    fighter: int
    prior: int
    motion: int
    raw: list[float]


def recordings() -> list[Run]:
    result: list[Run] = []
    for line in FIXTURE.read_bytes().splitlines():
        ordinal, frame, port, fighter, prior, motion, *raw = json.loads(line)
        result.append(Run(ordinal, frame, port, fighter, prior, motion, raw))
    return result


class CollisionClockTests(unittest.TestCase):
    def test_rebound_and_ice_preserve_no_animation_predecessors(self) -> None:
        stream = CounterStream()
        for fighter, prior, motion in ((3, 237, 238), (15, 325, 326)):
            with self.subTest(fighter=fighter):
                self.assertEqual(stream.step(fighter, prior, -1).action_frame, -1)
                self.assertEqual(stream.step(fighter, motion, 0).action_frame, 1)

    def test_archived_transitions_and_rates(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "b09b4fce02b78e9e312e05829e13092fccd9794fde32108237e91d118562df70",
        )
        runs = recordings()
        self.assertEqual(sum(len(run.raw) for run in runs), 749)
        self.assertEqual(
            Counter((run.fighter, run.prior, run.motion) for run in runs),
            {
                (2, 88, 6): 1,
                (2, 6, 7): 1,
                (2, 28, 203): 2,
                (3, 237, 238): 2,
                (3, 20, 249): 1,
                (11, 361, 365): 1,
                (13, 14, 264): 1,
                (15, 325, 326): 4,
                (15, 344, 345): 1,
                (16, 88, 6): 1,
                (16, 6, 7): 1,
                (20, 26, 203): 2,
                (20, 88, 247): 2,
                (20, 20, 249): 1,
            },
        )
        for run in runs:
            raw = run.raw
            with self.subTest(entry=run[:6]):
                self.assertEqual(raw[0], 0)
                if run.motion == 6:
                    period = 29 if run.fighter == 2 else 30
                    self.assertEqual(raw, [i % period for i in range(51)])
                    self.assertIn((run.ordinal, run.frame + 51, run.port, run.fighter, 6, 7), [r[:6] for r in runs])
                elif run.motion == 7:
                    end = 50 if run.fighter == 2 else 31
                    self.assertEqual(raw, [min(i, end) for i in range(78)])
                elif run.motion == 203:
                    self.assertEqual(raw, [0] * 6 + list(range(1, 40)))
                elif run.motion == 238:
                    rate = {14: 2.2361111640930176, 10: 3.15686297416687}[len(raw)]
                    for i, value in enumerate(raw):
                        self.assertAlmostEqual(value, i * rate, delta=0.00001)
                elif run.motion == 326:
                    self.assertEqual(raw, [0] * 16)
                else:
                    self.assertEqual(raw, list(range(len(raw))))

    def test_public_counters(self) -> None:
        stream = CounterStream()
        for run in recordings():
            with self.subTest(entry=run[:6]):
                public = [stream.step(run.fighter, run.motion, value).action_frame for value in run.raw]
                self.assertEqual(public, [int(value) + 1 for value in run.raw])

    def test_no_packaged_keys(self) -> None:
        root = Path(melee.__file__).parent
        observed = {(run.fighter, run.motion) for run in recordings()}
        with (root / "framedata.csv").open(newline="") as source:
            recorded = {(int(row["character"]), int(row["action"])) for row in csv.DictReader(source)}
        self.assertFalse(observed & recorded)
        catalog = json.loads((root / "hitbox_catalog.json").read_bytes())["actions"]
        self.assertFalse({f"{fighter}:{motion}" for fighter, motion in observed}.intersection(catalog))
