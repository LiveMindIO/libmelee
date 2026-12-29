"""Offline numerical catalog, phase-selection, and query regressions."""

import csv
import dataclasses
import hashlib
import io
import json
import math
import unittest
from importlib.resources import files
from pathlib import Path
from unittest.mock import patch

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot import framedata_query as query
from melee.bot.hitbox_phases import (
    HitboxPhaseError,
    Spot,
    _action_hitboxes,
    _catalog,
    _phase_labels,
    _read_phase_labels,
    get_hitbox_phases,
    get_sourspots,
    get_sweetspots,
    select_hitbox_phases,
)

_SPOTS: tuple[Spot, Spot] = ("sweet", "sour")


# See docs/sweetspot-roster-audit/normal-frame-origins.md. Retained keys
# outside the reviewed set are not a verified mapping to live counters.
def _expected_shared_shift(character_id: int, action_id: int) -> int:
    if (character_id, action_id) == (19, 342):
        return -1
    if (character_id, action_id) in ((1, 356), (4, 354), (4, 372), (4, 390)):
        return 1
    if (character_id, action_id) in ((3, 384), (17, 264)):
        return 1
    if action_id == 45:
        return int(character_id in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14, 15, 17, 18, 20, 22))
    if action_id == 46:
        return int(character_id in (0, 2, 6, 8, 17, 20))
    if action_id == 48:
        return int(character_id in (1, 2, 4, 7, 22))
    if action_id in (212, 214):
        return int(character_id not in (6, 9, 13, 19, 20))
    if character_id in (2, 25):
        return int(action_id == 350)
    return int(character_id in (18, 26) and 349 <= action_id <= 366 and action_id not in (349, 358))


def _expected_public_shift(character_id: int, action_id: int) -> int:
    if (character_id, action_id) in ((9, 360), (22, 356)):
        return 1
    if (character_id == 17 and action_id in (347, 348, 353, 354)) or (character_id == 23 and action_id in (347, 352)):
        return 1
    return _expected_shared_shift(character_id, action_id)


def _expected_csv_key(fighter: int, motion: int, key: int) -> int:
    if fighter == 16 and motion in (343, 348):
        return key + 1
    if (fighter, motion) in ((3, 375), (4, 354), (4, 372), (4, 390), (8, 365), (16, 342), (16, 347)):
        return 1 if key == 1 else key + 1
    if (fighter, motion) in ((15, 358), (19, 354)):
        return key - 1
    if key == 1 and (
        (motion == 45 and fighter in (1, 2, 7, 13, 15, 18, 22))
        or (motion == 48 and fighter in (1, 2, 4, 7, 22))
        or (motion == 212 and fighter in (1, 2, 7, 12, 13, 15, 18, 22))
        or (motion == 214 and fighter not in (9, 19))
        or (fighter == 18 and 350 <= motion <= 366 and motion != 358)
        or (fighter == 26 and 352 <= motion <= 357)
        or (fighter, motion) in ((2, 46), (13, 357), (2, 350), (25, 350), (1, 356))
    ):
        return 1
    if fighter in (12, 23) and motion in (361, 365):
        return 1 if key == 1 else key + 1
    if (fighter, motion) in ((12, 350), (23, 350), (17, 351), (6, 360), (20, 360), (13, 357)):
        return key + 1
    if fighter in (6, 13, 20) and motion in (212, 214):
        return key + 1
    return key + _expected_shared_shift(fighter, motion)


# Independently reviewed engine IDs and inclusive phase windows, not damage ranks.
_ROSTER_SWEET_PHASES = {
    (21, 66): ((0, 18, 22),),
    (21, 65): ((0, 20, 31), (1, 20, 31)),
    (7, 63): ((0, 12, 12), (1, 12, 12)),
    (7, 67): ((3, 4, 7), (3, 8, 19)),
    (8, 341): ((3, 16, 17),),
    (9, 63): ((1, 13, 22),),
    (3, 69): ((0, 18, 23),),
    (24, 346): ((0, 13, 16), (1, 13, 16)),
    (24, 64): ((2, 15, 19), (3, 15, 19)),
    (1, 64): ((0, 6, 10), (1, 6, 10)),
    (1, 67): ((0, 4, 7), (1, 4, 7)),
    (22, 64): ((0, 6, 10), (1, 6, 10)),
    (22, 67): ((0, 4, 7), (1, 4, 7)),
    (17, 355): ((0, 5, 5),),
    (17, 356): ((0, 5, 5),),
    (18, 44): ((3, 4, 7),),
    (18, 45): ((3, 5, 9),),
    (18, 53): ((3, 7, 10),),
    (18, 56): ((3, 6, 8), (3, 9, 12)),
    (18, 57): ((3, 7, 9),),
    (18, 50): ((3, 12, 15),),
    (18, 63): ((3, 13, 16),),
    (18, 64): ((3, 5, 7), (3, 20, 22)),
    (18, 67): ((3, 7, 11),),
    (18, 68): ((0, 5, 8),),
    (18, 69): ((0, 6, 9),),
    (26, 44): ((1, 4, 7), (2, 4, 7)),
    (26, 53): ((1, 9, 13), (2, 9, 13)),
    (26, 56): ((2, 7, 9), (2, 10, 13)),
    (26, 57): ((1, 8, 10), (2, 8, 10)),
    (26, 64): ((0, 6, 8), (0, 23, 25), (1, 6, 8), (1, 23, 25), (2, 6, 8), (2, 23, 25)),
    (26, 66): ((0, 5, 7), (1, 5, 7), (2, 5, 7)),
    (26, 67): ((0, 8, 10), (1, 8, 10), (2, 8, 10)),
    (26, 68): ((1, 5, 10), (2, 5, 10), (3, 5, 10)),
    (0, 65): ((0, 3, 6), (1, 3, 6)),
    (0, 67): ((0, 6, 8), (1, 6, 8)),
    (17, 65): ((0, 3, 6), (1, 3, 6)),
    (9, 65): ((0, 3, 6), (1, 3, 6), (2, 3, 6)),
    (9, 67): ((0, 6, 9),),
    (5, 67): ((0, 9, 10),),
    (3, 65): ((0, 10, 13), (1, 10, 13), (2, 10, 13)),
    (3, 67): ((0, 7, 8), (1, 7, 8)),
    (2, 67): ((0, 10, 13), (1, 10, 13), (2, 10, 13)),
    (2, 50): ((0, 7, 9),),
    (25, 50): ((0, 7, 9),),
    (8, 65): ((0, 5, 12), (1, 5, 12), (2, 5, 12)),
    (8, 67): ((0, 10, 11), (1, 10, 11)),
    (4, 67): ((0, 6, 8), (1, 6, 8)),
    (4, 63): ((0, 13, 13), (0, 14, 15), (0, 16, 23), (1, 13, 13), (1, 14, 15), (1, 16, 23)),
    (13, 50): ((0, 7, 9),),
    (13, 65): ((0, 5, 8), (1, 5, 8)),
    (7, 65): ((0, 3, 6), (1, 3, 6), (2, 3, 6)),
    (7, 68): ((0, 5, 7), (1, 5, 7)),
    (23, 65): ((0, 3, 10), (1, 3, 10), (2, 3, 10)),
    (12, 65): ((0, 3, 10), (1, 3, 10), (2, 3, 10)),
    (12, 63): ((0, 8, 10), (1, 8, 10), (2, 8, 10)),
    (15, 65): ((0, 6, 7), (1, 6, 7)),
    (15, 66): ((0, 7, 8),),
    (16, 50): ((0, 10, 14), (1, 10, 14), (2, 10, 14)),
    (16, 60): ((1, 18, 19),),
    (6, 65): ((1, 4, 5),),
    (6, 68): ((0, 5, 7), (1, 5, 7), (2, 5, 7)),
    (20, 65): ((0, 4, 5), (1, 4, 5), (2, 4, 5)),
    (20, 68): ((0, 5, 7), (1, 5, 7), (2, 5, 7)),
    (14, 65): ((0, 3, 6), (1, 3, 6), (2, 3, 6)),
    (10, 60): ((0, 13, 14),),
    (10, 67): ((0, 8, 11),),
    (10, 68): ((0, 6, 9), (1, 6, 9)),
    (11, 60): ((0, 13, 14),),
    (11, 67): ((0, 8, 11),),
    (11, 68): ((0, 6, 9), (1, 6, 9)),
    (1, 50): ((0, 4, 7), (1, 4, 7)),
    (1, 60): ((0, 12, 16), (1, 12, 16), (2, 12, 16)),
    (1, 63): ((0, 7, 9), (1, 7, 9)),
    (1, 65): ((0, 4, 7), (1, 4, 7), (2, 4, 7)),
    (22, 50): ((1, 4, 7),),
    (22, 60): ((0, 12, 16), (1, 12, 16), (2, 12, 16)),
    (22, 63): ((0, 7, 10), (1, 7, 10)),
    (22, 65): ((0, 4, 7), (1, 4, 7), (2, 4, 7)),
    (4, 56): ((0, 4, 4), (1, 4, 4)),
    (4, 351): ((0, 9, 15),),
    (4, 58): ((0, 13, 15), (1, 13, 15), (2, 13, 15)),
    (4, 60): ((0, 13, 15), (1, 13, 15), (2, 13, 15)),
    (4, 62): ((0, 13, 15), (1, 13, 15), (2, 13, 15)),
    (4, 64): ((0, 7, 9), (1, 7, 9), (2, 7, 9), (3, 7, 9)),
    (18, 367): ((0, 5, 5),),
    (18, 368): ((0, 5, 5),),
    (21, 56): ((0, 4, 4), (1, 4, 4), (2, 4, 4)),
    (21, 63): ((0, 9, 10), (1, 9, 10)),
    (21, 67): ((0, 6, 8), (1, 6, 8)),
    (21, 50): ((0, 6, 9), (1, 6, 25)),
    (9, 53): ((0, 6, 7), (1, 6, 7), (2, 6, 7)),
    (9, 50): ((0, 6, 8), (1, 6, 8)),
    (7, 50): ((0, 6, 6), (1, 6, 6)),
    (12, 60): ((0, 16, 18),),
    (12, 67): ((0, 4, 7), (1, 4, 7)),
    (15, 56): ((0, 8, 9), (1, 8, 9)),
    (15, 60): ((0, 12, 15), (1, 12, 15)),
    (24, 66): ((0, 10, 12), (1, 10, 12)),
    (19, 50): ((0, 6, 8), (1, 6, 8)),
    (4, 65): ((0, 10, 17),),
    (25, 68): ((0, 6, 10), (1, 6, 10)),
    (8, 365): ((0, 1, 9),),
    (9, 344): ((0, 3, 6), (1, 3, 6), (2, 3, 6)),
    (9, 346): ((0, 6, 9),),
    (9, 349): ((3, 15, 18),),
    (9, 350): ((0, 15, 18),),
    (12, 68): ((0, 5, 6), (1, 5, 6)),
    (25, 347): ((2, 70, 72),),
    (25, 348): ((2, 70, 72),),
    (2, 68): ((0, 6, 10), (1, 6, 10)),
    (25, 51): ((0, 9, 11),),
    (25, 53): ((0, 9, 11),),
    (25, 55): ((0, 9, 11),),
    (3, 60): ((1, 22, 23),),
    (3, 64): ((0, 10, 13), (1, 10, 13)),
}


# B/C/E/F adjudication and accepted follow-ups: phase, frames, damage, angle, element, BKB, KBG,
# grounded/aerial target flags, spot and label. Unknown complements stay explicit.
_BCEF_PHASES = {
    (1, 56): (
        ("0:15:1", 5, 11, 12, 110, 0, 18, 140, True, False, "sweet", "ground-only foot"),
        ("1:15:1", 5, 11, 9, 84, 0, 18, 140, False, True, "sweet", "aerial-target foot"),
        ("2:13:1", 5, 11, 9, 80, 0, 18, 140, True, True, None, None),
        ("3:12:1", 5, 11, 9, 80, 0, 18, 140, True, True, None, None),
    ),
    (22, 68): (
        ("0:17:1", 8, 9, 6, 90, 3, 40, 20, True, True, None, None),
        ("1:17:1", 8, 9, 6, 90, 3, 30, 20, True, True, None, None),
        ("2:4:1", 8, 9, 6, 90, 3, 30, 20, True, True, None, None),
        ("2:4:2", 11, 14, 10, 90, 3, 30, 20, True, True, "sour", "second-hit body"),
        ("0:13:1", 11, 14, 10, 70, 0, 22, 120, True, True, None, None),
        ("1:15:1", 11, 14, 10, 70, 0, 22, 120, True, True, None, None),
    ),
    (2, 46): (
        ("0:13:1", 6, 9, 8, 361, 0, 20, 100, True, True, "sweet", "clean Gentleman"),
        ("0:13:2", 10, 12, 6, 361, 0, 0, 100, True, True, "sour", "late Gentleman"),
        ("1:4:1", 6, 9, 8, 361, 0, 20, 100, True, True, "sweet", "clean Gentleman"),
        ("1:4:2", 10, 12, 6, 361, 0, 0, 100, True, True, "sour", "late Gentleman"),
    ),
    (2, 347): (
        ("0:45:1", 52, 56, 27, 361, 1, 30, 102, True, True, "sweet", "close Falcon Punch"),
        ("1:45:1", 52, 56, 25, 361, 1, 30, 102, True, True, None, None),
        ("2:47:1", 52, 56, 23, 361, 1, 30, 102, True, True, "sour", "far punch"),
    ),
    (2, 348): (
        ("0:45:1", 52, 56, 27, 361, 1, 40, 102, True, True, "sweet", "close aerial Falcon Punch"),
        ("1:45:1", 52, 56, 25, 361, 1, 40, 102, True, True, None, None),
        ("2:47:1", 52, 56, 23, 361, 1, 40, 102, True, True, "sour", "far punch"),
    ),
    (2, 357): (
        ("0:14:1", 14, 16, 15, 361, 1, 50, 70, True, True, "sweet", "clean ground Falcon Kick"),
        ("0:14:2", 17, 24, 12, 80, 1, 50, 60, True, True, "sour", "mid ground Falcon Kick"),
        ("0:14:3", 25, 32, 9, 90, 1, 50, 50, True, True, "sour", "late ground Falcon Kick"),
        ("1:13:1", 14, 16, 15, 361, 1, 50, 70, True, True, "sweet", "clean ground Falcon Kick"),
        ("1:13:2", 17, 24, 12, 80, 1, 50, 60, True, True, "sour", "mid ground Falcon Kick"),
        ("1:13:3", 25, 32, 9, 90, 1, 50, 50, True, True, "sour", "late ground Falcon Kick"),
    ),
    (2, 359): (
        ("1:14:1", 15, 17, 15, 361, 1, 40, 70, True, True, "sweet", "clean aerial Falcon Kick"),
        ("1:14:2", 18, 25, 13, 361, 1, 40, 65, True, True, "sour", "mid aerial Falcon Kick"),
        ("1:14:3", 26, 29, 11, 361, 1, 40, 60, True, True, "sour", "late aerial Falcon Kick"),
        ("2:13:1", 15, 17, 15, 361, 1, 40, 70, True, True, "sweet", "clean aerial Falcon Kick"),
        ("2:13:2", 18, 25, 13, 361, 1, 40, 65, True, True, "sour", "mid aerial Falcon Kick"),
        ("2:13:3", 26, 29, 11, 361, 1, 40, 60, True, True, "sour", "late aerial Falcon Kick"),
    ),
    (6, 69): (
        ("0:0:1", 13, 15, 22, 65, 3, 50, 80, True, True, "sweet", "clean down stab"),
        ("0:0:2", 16, 64, 19, 65, 3, 50, 80, True, True, "sour", "late down stab"),
        ("1:0:1", 13, 15, 20, 65, 3, 40, 80, True, True, "sweet", "clean down stab"),
        ("1:0:2", 16, 64, 19, 65, 3, 40, 80, True, True, "sour", "late down stab"),
        ("2:0:1", 13, 15, 20, 65, 3, 40, 80, True, True, "sweet", "clean down stab"),
        ("2:0:2", 16, 64, 19, 65, 3, 40, 80, True, True, "sour", "late down stab"),
    ),
    (20, 66): (
        ("0:28:1", 14, 16, 12, 361, 3, 5, 100, True, True, "sweet", "clean sword spin"),
        ("0:28:2", 17, 33, 8, 76, 3, 0, 90, True, True, "sour", "late sword spin"),
        ("1:25:1", 14, 16, 11, 361, 3, 5, 100, True, True, "sweet", "clean sword spin"),
        ("1:25:2", 17, 33, 7, 76, 3, 0, 90, True, True, "sour", "late sword spin"),
        ("2:19:1", 14, 16, 9, 361, 3, 5, 100, True, True, "sweet", "clean sword spin"),
        ("2:19:2", 17, 33, 7, 76, 3, 0, 90, True, True, "sour", "late sword spin"),
        ("3:28:1", 14, 16, 9, 361, 3, 5, 100, True, True, "sweet", "clean sword spin"),
        ("3:28:2", 17, 33, 5, 76, 3, 0, 90, True, True, "sour", "late sword spin"),
    ),
    (24, 69): (
        ("0:0:1", 12, 12, 14, 270, 0, 20, 100, True, True, "sweet", "early key meteor"),
        ("0:0:2", 13, 38, 13, 60, 0, 20, 100, True, True, "sour", "late key launcher"),
        ("1:0:1", 12, 38, 13, 60, 0, 20, 100, True, True, "sour", "non-meteor key launcher"),
    ),
    (9, 57): (
        ("0:74:1", 12, 13, 12, 270, 0, 60, 100, True, False, None, None),
        ("1:74:1", 12, 13, 12, 80, 0, 15, 100, False, True, "sour", "aerial non-meteor hand"),
        ("2:72:1", 12, 13, 12, 270, 0, 60, 100, True, True, "sweet", "forearm meteor"),
        ("3:97:1", 12, 13, 12, 270, 0, 60, 100, True, True, "sweet", "inner meteor"),
    ),
}


class PhaseLabelCsvTests(unittest.TestCase):
    def setUp(self):
        self.rows = list(csv.reader(files("melee").joinpath("hitbox_phase_labels.csv").read_text().splitlines()))

    def parse(self, rows):
        source = io.StringIO()
        csv.writer(source).writerows(rows)
        source.seek(0)
        return _read_phase_labels(source)

    def test_every_reviewed_signature_matches_catalog_exactly(self):
        observed = {}
        for key in _catalog()["actions"]:
            character, action = (int(value) for value in key.split(":"))
            for group in _action_hitboxes(melee.Character(character), melee.Action(action)):
                for phase in group.phases:
                    if phase.spot is not None:
                        signature = (
                            melee.Character(character),
                            melee.Action(action),
                            group.hitbox_id,
                            group.bone_id,
                            phase.start_frame,
                            phase.end_frame,
                            phase.combat.damage,
                            phase.combat.angle,
                            phase.combat.element,
                        )
                        observed[signature] = (phase.spot, phase.label)
        self.assertEqual(len(observed), 620)
        self.assertEqual(len({signature[:2] for signature in observed}), 144)
        self.assertEqual(observed, _phase_labels())

    def test_all_phase_results_preserve_numbers_and_original_labels(self):
        # Captured from master 4743b7e before moving the 19 signatures to CSV.
        added_actions = {"0:58", "0:60", "0:62", "2:69", "13:67", "17:69", "19:67", "20:69"}
        added_actions.update(f"{character}:{action}" for character, action in _ROSTER_SWEET_PHASES)
        added_actions.update({"3:373", "3:378", "10:66", "11:66"})
        added_phases = {
            (f"{character}:{action}", phase[0])
            for (character, action), phases in _BCEF_PHASES.items()
            for phase in phases
            if phase[-2] is not None
        }
        results = {}
        for key in sorted(_catalog()["actions"]):
            character, action = (int(value) for value in key.split(":"))
            results[key] = [
                dataclasses.asdict(group)
                for group in _action_hitboxes(melee.Character(character), melee.Action(action))
            ]
            # Only these newly reviewed annotations may differ from that baseline.
            for group in results[key]:
                for phase in group["phases"]:
                    if key in added_actions or (key, phase["phase_id"]) in added_phases:
                        phase["spot"] = None
                        phase["label"] = None
        encoded = json.dumps(results, sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(len(results), 790)
        self.assertEqual(
            hashlib.sha256(encoded).hexdigest(), "4a8ab0781802081bb45be12763eb468a861d5ed01fb69c80ef892dd10568ec1a"
        )

    def test_invalid_headers_empty_data_and_duplicate_signatures_fail(self):
        for rows in (
            [],
            self.rows[:1],
            [self.rows[0][:-1], self.rows[1]],
            [list(reversed(self.rows[0])), self.rows[1]],
            [*self.rows, self.rows[1]],
            [*self.rows, [*self.rows[1][:-2], "sour", "conflicting label"]],
        ):
            with self.subTest(rows=rows[-1:] if rows else rows), self.assertRaises(HitboxPhaseError):
                self.parse(rows)

    def test_invalid_values_and_column_counts_fail(self):
        cases = [
            (0, "2"),
            (1, "999"),
            (2, "9999"),
            (3, "-1"),
            (4, "-1"),
            (5, "0"),
            (5, "17"),
            (6, "13"),
            (7, "-1"),
            (8, "-1"),
            (9, "-1"),
            (10, "strong"),
            (11, ""),
            (11, " padded "),
            (7, "18.0"),
        ]
        for column, value in cases:
            row = self.rows[1].copy()
            row[column] = value
            with self.subTest(column=column, value=value), self.assertRaisesRegex(HitboxPhaseError, "row 2"):
                self.parse([self.rows[0], row])
        for row in (self.rows[1][:-1], [*self.rows[1], "extra"]):
            with self.assertRaises(HitboxPhaseError):
                self.parse([self.rows[0], row])

    def test_quoted_labels_and_cached_resource(self):
        row = self.rows[1].copy()
        row[-1] = "reviewed, named variant"
        self.assertEqual(next(iter(self.parse([self.rows[0], row]).values())), ("sweet", "reviewed, named variant"))
        self.assertIs(_phase_labels(), _phase_labels())

    def test_mismatched_signature_remains_unlabeled(self):
        labels = _phase_labels().copy()
        original = next(iter(labels))
        label = labels.pop(original)
        labels[(*original[:6], original[6] + 1, *original[7:])] = label
        _action_hitboxes.cache_clear()
        try:
            with patch("melee.bot.hitbox_phases._phase_labels", return_value=labels):
                groups = _action_hitboxes(original[0], original[1])
                phase = next(group.phases[0] for group in groups if group.hitbox_id == original[2])
                self.assertIsNone(phase.spot)
                self.assertIsNone(phase.label)
        finally:
            _action_hitboxes.cache_clear()


class HitboxPhaseTests(unittest.TestCase):
    def test_bcef_adjudicated_phases_preserve_full_signatures_and_complements(self):
        self.assertEqual(len(_BCEF_PHASES), 11)
        self.assertEqual(sum(p[-2] is not None for phases in _BCEF_PHASES.values() for p in phases), 43)
        for (character, action), expected in _BCEF_PHASES.items():
            with self.subTest(character=character, action=action):
                groups = get_hitbox_phases(character, action)
                observed = []
                for group in groups:
                    for phase in group.phases:
                        combat = phase.combat
                        self.assertEqual(
                            (group.hitbox_id, group.bone_id),
                            tuple(int(v) for v in phase.phase_id.split(":")[:2]),
                        )
                        self.assertEqual(
                            (combat.weight_set_knockback, combat.shield_damage, combat.hit_group), (0, 0, 0)
                        )
                        observed.append(
                            (
                                phase.phase_id,
                                phase.start_frame,
                                phase.end_frame,
                                combat.damage,
                                combat.angle,
                                combat.element,
                                combat.base_knockback,
                                combat.knockback_growth,
                                combat.hits_grounded,
                                combat.hits_aerial,
                                phase.spot,
                                phase.label,
                            )
                        )
                self.assertEqual(tuple(observed), expected)

    def test_bcef_partial_and_temporal_selectors_use_only_accepted_phases(self):
        for (character, action), phases in _BCEF_PHASES.items():
            normal = query.get_framedata(character, action)
            for spot in _SPOTS:
                public = get_sweetspots if spot == "sweet" else get_sourspots
                with self.subTest(character=character, action=action, spot=spot):
                    expected = [phase[0] for phase in phases if phase[-2] == spot]
                    if not expected:
                        with self.assertRaises(HitboxPhaseError):
                            public(character, action)
                        with self.assertRaises(HitboxPhaseError):
                            get_hitbox_phases(character, action, spot=spot)
                        with self.assertRaises(HitboxPhaseError):
                            query.get_framedata(character, action, spot=spot)
                        continue
                    selected = public(character, action)
                    self.assertEqual([p.phase_id for g in selected for p in g.phases], expected)
                    self.assertEqual(get_hitbox_phases(character, action, spot=spot), selected)
                    filtered = query.get_framedata(character, action, spot=spot)
                    self.assertEqual(filtered.phase_hitboxes, selected)
                    self.assertEqual(filtered.segments, normal.segments)
                    for group in selected:
                        for phase in group.phases:
                            self.assertEqual(
                                get_hitbox_phases(character, action, phase_id=phase.phase_id, spot=spot)[0].phases,
                                (phase,),
                            )

    def test_complement_followup_keeps_fox_aerial_sweet_and_falcon_far_sour(self):
        for character, action, phase_id, expected in (
            (1, 56, "1:15:1", (1, 15, 5, 11, 9, 84, 0, 18, 140, False, True, "aerial-target foot")),
            (2, 347, "2:47:1", (2, 47, 52, 56, 23, 361, 1, 30, 102, True, True, "far punch")),
            (2, 348, "2:47:1", (2, 47, 52, 56, 23, 361, 1, 40, 102, True, True, "far punch")),
        ):
            with self.subTest(character=character, action=action):
                spot: Spot = "sweet" if character == 1 else "sour"
                selected = get_hitbox_phases(character, action, phase_id=phase_id, spot=spot)
                self.assertEqual(len(selected), 1)
                group = selected[0]
                self.assertEqual(len(group.phases), 1)
                phase = group.phases[0]
                combat = phase.combat
                self.assertEqual(
                    (
                        group.hitbox_id,
                        group.bone_id,
                        phase.start_frame,
                        phase.end_frame,
                        combat.damage,
                        combat.angle,
                        combat.element,
                        combat.base_knockback,
                        combat.knockback_growth,
                        combat.hits_grounded,
                        combat.hits_aerial,
                        phase.label,
                    ),
                    expected,
                )
                self.assertEqual((combat.weight_set_knockback, combat.shield_damage, combat.hit_group), (0, 0, 0))
                self.assertEqual(
                    query.get_framedata(character, action, phase_id=phase_id, spot=spot).phase_hitboxes, selected
                )
                with self.assertRaises(HitboxPhaseError):
                    get_hitbox_phases(character, action, phase_id=phase_id, spot="sour" if spot == "sweet" else "sweet")
                groups = get_hitbox_phases(character, action)
                if character == 1:
                    self.assertEqual([g.hitbox_id for g in get_sweetspots(character, action)], [0, 1])
                    unresolved = groups[2:]
                    with self.assertRaises(HitboxPhaseError):
                        get_sourspots(character, action)
                else:
                    self.assertEqual([g.hitbox_id for g in get_sweetspots(character, action)], [0])
                    self.assertEqual([g.hitbox_id for g in get_sourspots(character, action)], [2])
                    unresolved = (groups[1],)
                self.assertTrue(all(p.spot is None and p.label is None for g in unresolved for p in g.phases))

    def test_reviewed_roster_spatial_and_temporal_selections(self):
        for (character, action), expected in _ROSTER_SWEET_PHASES.items():
            with self.subTest(character=character, action=action):
                groups = get_hitbox_phases(character, action)
                self.assertTrue(all(p.spot is not None for g in groups for p in g.phases))
                identities = {(g.hitbox_id, p.start_frame, p.end_frame) for g in groups for p in g.phases}
                for spot in _SPOTS:
                    wanted = set(expected) if spot == "sweet" else identities - set(expected)
                    selected = get_hitbox_phases(character, action, spot=spot)
                    self.assertEqual(
                        {(g.hitbox_id, p.start_frame, p.end_frame) for g in selected for p in g.phases}, wanted
                    )
                    for group in selected:
                        for phase in group.phases:
                            self.assertEqual(phase.spot, spot)
                            self.assertTrue(phase.label)
                            self.assertEqual(
                                get_hitbox_phases(character, action, phase_id=phase.phase_id, spot=spot)[0].phases,
                                (phase,),
                            )
                    normal = query.get_framedata(character, action)
                    filtered = query.get_framedata(character, action, spot=spot)
                    self.assertEqual(filtered.phase_hitboxes, selected)
                    self.assertEqual(filtered.segments, normal.segments)

    def test_unreviewed_variants_stay_unlabeled(self):
        for character, action in (
            (18, 65),
            (26, 65),
            (24, 363),
            (24, 372),
            (14, 67),
            (19, 69),
            (16, 69),
            (3, 372),
            (3, 377),
            (7, 64),
            (6, 356),
            (6, 357),
            (26, 367),
            (26, 368),
            (14, 357),
            (14, 362),
            (9, 345),
            (9, 347),
            (9, 348),
            (9, 351),
            (5, 53),
            (5, 66),
            (23, 68),
            (16, 68),
        ):
            with self.subTest(character=character, action=action):
                groups = get_hitbox_phases(character, action)
                self.assertTrue(groups)
                self.assertTrue(all(p.spot is None for g in groups for p in g.phases))
                with self.assertRaises(HitboxPhaseError):
                    get_sweetspots(character, action)

    def test_peach_float_labels_match_independent_common_action_records(self):
        for common, floating in ((65, 344), (67, 346)):
            with self.subTest(common=common, floating=floating):
                common_groups = get_hitbox_phases("peach", common)
                float_groups = get_hitbox_phases("peach", floating)
                self.assertEqual(
                    tuple(dataclasses.replace(g, action_id=floating) for g in common_groups),
                    float_groups,
                )
                self.assertTrue(all(g.action_id == floating for g in get_sweetspots("peach", floating)))

    def test_peach_weapon_zones_keep_separate_ids_and_angles(self):
        for action, expected in (
            (349, [(0, 13, 45, "sour"), (1, 13, 45, "sour"), (2, 13, 361, "sour"), (3, 17, 45, "sweet")]),
            (350, [(0, 17, 80, "sweet"), (1, 15, 80, "sour"), (2, 15, 361, "sour")]),
        ):
            with self.subTest(action=action):
                self.assertEqual(
                    [
                        (g.hitbox_id, p.combat.damage, p.combat.angle, p.spot)
                        for g in get_hitbox_phases("peach", action)
                        for p in g.phases
                    ],
                    expected,
                )

    def test_roy_dance_branches_do_not_inherit_meteor_or_sweetspot_labels(self):
        groups = get_hitbox_phases("roy", "side-b")
        self.assertEqual({g.action_id for g in groups}, set(range(349, 367)))
        self.assertTrue(all(p.spot is None for g in groups for p in g.phases))
        with self.assertRaises(HitboxPhaseError):
            get_sweetspots("roy", "side-b")
        for action, clean_angles in ((352, (280, 280, 280, 270)), (361, (60, 60, 60, 60))):
            with self.subTest(action=action):
                branch = get_hitbox_phases("roy", action)
                self.assertEqual(
                    [(g.hitbox_id, g.phases[0].combat.angle) for g in branch],
                    list(enumerate(clean_angles)),
                )
                self.assertTrue(
                    all([(p.start_frame, p.end_frame) for p in g.phases] == [(13, 14), (15, 17)] for g in branch)
                )
        # The down branches have successive hits, not one decaying hit.
        for action, expected in (
            (354, [(16, 16), (18, 18), (20, 20), (22, 22)]),
            (363, [(16, 16), (18, 18), (20, 20), (22, 22)]),
            (357, [(13, 15), (19, 21), (25, 27), (31, 33), (37, 38)]),
            (366, [(13, 15), (19, 21), (25, 27), (31, 33), (37, 38)]),
        ):
            with self.subTest(action=action):
                self.assertTrue(
                    all(
                        [(p.start_frame, p.end_frame) for p in g.phases] == expected
                        for g in get_hitbox_phases("roy", action)
                    )
                )

    def test_dance_public_frames_keep_opener_origins_and_followup_poses(self):
        for character, third_down in ((melee.Character.MARTH, (15, 18)), (melee.Character.ROY, (16, 22))):
            self.check_dance_branches(character, third_down)

    def check_dance_branches(self, character, third_down):
        expected_bounds = (
            (6, 8), (12, 15), (14, 16), (13, 17), (11, 14),
            third_down, (20, 25), (23, 26), (13, 38),
        )
        for start_action in (349, 358):
            for branch, bounds in enumerate(expected_bounds):
                action_id = start_action + branch
                with self.subTest(character=character, action=action_id):
                    source = _action_hitboxes(character, melee.Action(action_id))
                    result = query.get_framedata(character.value, action_id)
                    summary, = result.resolved_actions
                    self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), bounds)
                    shift = int(branch != 0)
                    promoted = character == melee.Character.MARTH or 352 <= action_id <= 357
                    missing = {2 if promoted else 1} if branch else set()
                    observed = {
                        key for segment in result.segments
                        for key in range(segment.start_frame, segment.end_frame + 1)
                    }
                    self.assertEqual({1, 2, 3} - observed, missing)
                    self.assertEqual(
                        [row["frame"] for row in query.get_raw_framedata_csv(
                            character.value, action_id, frame_start=bounds[0] - shift - 1,
                            frame_end=bounds[0] - shift, attack_state="attacking",
                        ).rows],
                        [str(bounds[0] - shift)],
                    )
                    self.check_source_phases(result.phase_hitboxes, source, shift)
                    self.assertEqual(
                        {
                            frame.frame
                            for group in result.phase_hitboxes
                            for phase in group.phases
                            for frame in phase.frames
                        },
                        {
                            frame
                            for active in summary.hitbox_active_ranges
                            for frame in range(active.start_frame, active.end_frame + 1)
                        },
                    )

    def check_source_phases(self, groups, source, shift):
        for group, original in zip(groups, source, strict=True):
            restored = tuple(
                dataclasses.replace(
                    phase,
                    start_frame=phase.start_frame - shift,
                    end_frame=phase.end_frame - shift,
                    frames=tuple(dataclasses.replace(pose, frame=pose.frame - shift) for pose in phase.frames),
                )
                for phase in group.phases
            )
            self.assertEqual(dataclasses.replace(group, phases=restored), original)

    def test_dk_smashes_keep_distinct_spatial_roles_and_knockback(self):
        for action, expected in (
            (
                60,
                [
                    (0, 0, 22, 23, 20, 361, 22, 94, "sour"),
                    (1, 0, 22, 23, 21, 361, 22, 94, "sweet"),
                    (2, 0, 22, 23, 19, 361, 18, 100, "sour"),
                    (3, 0, 22, 23, 18, 361, 18, 100, "sour"),
                ],
            ),
            (
                64,
                [
                    (0, 52, 10, 13, 16, 115, 35, 100, "sweet"),
                    (1, 30, 10, 13, 16, 115, 35, 100, "sweet"),
                    (2, 51, 10, 13, 14, 98, 35, 100, "sour"),
                    (3, 29, 10, 13, 14, 98, 35, 100, "sour"),
                ],
            ),
        ):
            with self.subTest(action=action):
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            p.start_frame,
                            p.end_frame,
                            p.combat.damage,
                            p.combat.angle,
                            p.combat.base_knockback,
                            p.combat.knockback_growth,
                            p.spot,
                        )
                        for g in get_hitbox_phases("dk", action)
                        for p in g.phases
                    ],
                    expected,
                )

    def test_falcon_up_air_selects_both_clean_zones_without_inventing_late_hit(self):
        groups = get_hitbox_phases("captain_falcon", "UAIR")
        self.assertEqual(
            [
                (
                    g.hitbox_id,
                    g.bone_id,
                    [(p.start_frame, p.end_frame, p.combat.damage, p.combat.angle, p.spot) for p in g.phases],
                )
                for g in groups
            ],
            [
                (0, 7, [(6, 10, 13, 361, "sweet"), (11, 13, 12, 30, "sour")]),
                (1, 8, [(6, 10, 12, 361, "sweet"), (11, 13, 10, 30, "sour")]),
            ],
        )
        self.assertEqual(len(get_sweetspots("captain_falcon", "UAIR")), 2)

    def test_ganondorf_forward_tilt_selects_foot_independently_for_each_angle(self):
        for action, damages in ((51, (14, 13, 12)), (53, (13, 12, 11)), (55, (12, 11, 10))):
            with self.subTest(action=action):
                groups = get_hitbox_phases("ganondorf", action)
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            [(p.start_frame, p.end_frame, p.combat.damage, p.combat.angle, p.spot) for p in g.phases],
                        )
                        for g in groups
                    ],
                    [
                        (i, bone, [(9, 11, damage, 361, spot)])
                        for i, bone, damage, spot in zip(
                            (0, 1, 2), (13, 12, 4), damages, ("sweet", "sour", "sour"), strict=True
                        )
                    ],
                )

    def test_warlock_punch_keeps_ground_air_knockback_and_spatial_zones(self):
        for action, base_knockback in ((347, 30), (348, 40)):
            with self.subTest(action=action):
                groups = get_hitbox_phases("ganondorf", action)
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            [
                                (
                                    p.start_frame,
                                    p.end_frame,
                                    p.combat.damage,
                                    p.combat.angle,
                                    p.combat.element,
                                    p.combat.base_knockback,
                                    p.spot,
                                )
                                for p in g.phases
                            ],
                        )
                        for g in groups
                    ],
                    [
                        (i, bone, [(70, 72, damage, 361, 13, base_knockback, spot)])
                        for i, bone, damage, spot in ((0, 69, 30, "sour"), (1, 66, 32, "sour"), (2, 66, 34, "sweet"))
                    ],
                )
        self.assertEqual({g.action_id for g in get_sweetspots("ganondorf", "neutral-b")}, {347, 348})

    def test_koopa_klaw_does_not_rank_close_and_far_roles_by_damage(self):
        for action in (347, 353):
            with self.subTest(action=action):
                groups = get_hitbox_phases("bowser", action)
                self.assertEqual(
                    [
                        (g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage, p.combat.angle)
                        for g in groups
                        for p in g.phases
                    ],
                    [(0, 16, 18, 8, 0), (1, 16, 18, 8, 0), (2, 16, 18, 12, 80), (3, 16, 18, 10, 80)],
                )
                self.assertTrue(all(p.spot is None for g in groups for p in g.phases))
                with self.assertRaises(HitboxPhaseError):
                    get_sweetspots("bowser", action)

    def test_unresolved_trajectory_landing_and_combo_roles_keep_exact_values(self):
        cases = (
            (
                "dk",
                66,
                [
                    (i, bone, [(25, 26, 16, 361, 20, 100, 0, True, shield), (27, 29, 16, 270, 50, 80, 0, True, shield)])
                    for i, bone, shield in ((0, 52, 0), (1, 30, 0), (2, 51, 1), (3, 29, 1))
                ],
            ),
            (
                "bowser",
                63,
                [
                    (i, 1, [(16, 21, damage, 90, 40, 86, 3, True, 0), (30, 30, 12, 74, 60, 100, 0, False, 0)])
                    for i, damage in ((0, 20), (1, 17))
                ],
            ),
            (
                "peach",
                68,
                [
                    (i, bone, [(7, 11, damage, angle, 0, 120, 0, True, 0)])
                    for i, bone, damage, angle in ((0, 9, 14, 80), (1, 7, 12, 80), (2, 4, 11, 361))
                ],
            ),
        )
        for character, action, expected in cases:
            with self.subTest(character=character, action=action):
                groups = get_hitbox_phases(character, action)
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            [
                                (
                                    p.start_frame,
                                    p.end_frame,
                                    p.combat.damage,
                                    p.combat.angle,
                                    p.combat.base_knockback,
                                    p.combat.knockback_growth,
                                    p.combat.element,
                                    p.combat.hits_aerial,
                                    p.combat.shield_damage,
                                )
                                for p in g.phases
                            ],
                        )
                        for g in groups
                    ],
                    expected,
                )
                self.assertTrue(all(p.spot is None for g in groups for p in g.phases))
                with self.assertRaises(HitboxPhaseError):
                    get_sweetspots(character, action)

    def test_mewtwo_spatial_gradients_do_not_imply_a_shared_tail_sweetspot(self):
        cases = [(action, 6, 8, (21, 23, 25), (10, 8, 5), 361, (20, 10, 0), 100) for action in (51, 53, 55)] + [
            (57, 5, 7, (21, 23, 25), (9, 8, 5), 80, (40, 40, 40), 80),
            (67, 12, 15, (25, 23, 21), (9, 11, 13), 361, (0, 0, 0), 100),
            (68, 9, 11, (21, 23, 25), (10, 12, 14), 55, (0, 0, 0), 100),
            (69, 18, 21, (5, 14, 18), (14, 15, 16), 270, (10, 10, 10), 100),
        ]
        for action, start, end, bones, damages, angle, bases, growth in cases:
            with self.subTest(action=action):
                groups = get_hitbox_phases("mewtwo", action)
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            [
                                (
                                    p.start_frame,
                                    p.end_frame,
                                    p.combat.damage,
                                    p.combat.angle,
                                    p.combat.base_knockback,
                                    p.combat.knockback_growth,
                                )
                                for p in g.phases
                            ],
                        )
                        for g in groups
                    ],
                    [
                        (i, bone, [(start, end, damage, angle, base, growth)])
                        for i, (bone, damage, base) in enumerate(zip(bones, damages, bases, strict=True))
                    ],
                )
                self.assertTrue(all(p.spot is None for g in groups for p in g.phases))
                with self.assertRaises(HitboxPhaseError):
                    get_sweetspots("mewtwo", action)

    def test_mewtwo_up_tilt_changes_knockback_without_damage_decay(self):
        groups = get_hitbox_phases("mewtwo", 56)
        self.assertEqual(
            [
                (
                    g.hitbox_id,
                    g.bone_id,
                    [
                        (
                            p.start_frame,
                            p.end_frame,
                            p.combat.damage,
                            p.combat.angle,
                            p.combat.base_knockback,
                            p.combat.knockback_growth,
                        )
                        for p in g.phases
                    ],
                )
                for g in groups
            ],
            [
                (0, 5, [(6, 6, 10, 110, 0, 115), (7, 11, 10, 78, 60, 114)]),
                (1, 21, [(6, 6, 8, 110, 70, 114), (7, 11, 8, 78, 60, 114)]),
                (2, 23, [(6, 6, 6, 110, 70, 114), (7, 11, 6, 78, 50, 114)]),
                (3, 25, [(6, 6, 5, 361, 0, 80), (7, 11, 5, 78, 40, 114)]),
            ],
        )
        self.assertTrue(all(p.spot is None for g in groups for p in g.phases))
        with self.assertRaises(HitboxPhaseError):
            get_sweetspots("mewtwo", 56)

    def test_unresolved_kick_and_claw_zones_preserve_ntsc_combat_values(self):
        for character, action, start, end, angle, growth, zones in (
            ("captain_falcon", 51, 9, 11, 361, 100, ((14, 12, 10), (13, 12, 10), (4, 11, 10))),
            ("captain_falcon", 53, 9, 11, 361, 100, ((14, 11, 10), (13, 11, 10), (4, 11, 10))),
            ("captain_falcon", 55, 9, 11, 361, 100, ((14, 10, 0), (13, 10, 0), (4, 11, 10))),
            ("bowser", 66, 8, 11, 361, 80, ((38, 14, 50), (34, 12, 50), (60, 11, 50))),
            ("yoshi", 63, 11, 15, 75, 108, ((38, 14, 26), (37, 14, 26))),
        ):
            with self.subTest(character=character, action=action):
                groups = get_hitbox_phases(character, action)
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            [
                                (
                                    p.start_frame,
                                    p.end_frame,
                                    p.combat.damage,
                                    p.combat.angle,
                                    p.combat.base_knockback,
                                    p.combat.knockback_growth,
                                )
                                for p in g.phases
                            ],
                        )
                        for g in groups
                    ],
                    [
                        (i, bone, [(start, end, damage, angle, base, growth)])
                        for i, (bone, damage, base) in enumerate(zones)
                    ],
                )
                self.assertTrue(all(p.spot is None for g in groups for p in g.phases))
                with self.assertRaises(HitboxPhaseError):
                    get_sweetspots(character, action)

    def test_zelda_target_filters_do_not_imply_sweetspot_roles(self):
        for action, start, end, expected in (
            (
                57,
                5,
                7,
                [
                    (0, 16, 7, 270, 20, 80, True, False),
                    (1, 16, 7, 80, 20, 80, False, True),
                    (2, 13, 8, 270, 20, 80, True, True),
                    (3, 4, 8, 270, 20, 80, True, True),
                ],
            ),
            (69, 14, 17, [(0, 7, 8, 275, 5, 100, True, True), (1, 10, 7, 275, 0, 80, True, True)]),
        ):
            with self.subTest(action=action):
                groups = get_hitbox_phases("zelda", action)
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            p.combat.damage,
                            p.combat.angle,
                            p.combat.base_knockback,
                            p.combat.knockback_growth,
                            p.combat.hits_grounded,
                            p.combat.hits_aerial,
                        )
                        for g in groups
                        for p in g.phases
                    ],
                    expected,
                )
                self.assertTrue(
                    all((p.start_frame, p.end_frame, p.spot) == (start, end, None) for g in groups for p in g.phases)
                )
                with self.assertRaises(HitboxPhaseError):
                    get_sweetspots("zelda", action)

    def test_zelda_nair_preserves_trapping_pulses_and_separate_finisher(self):
        groups = get_hitbox_phases("zelda", 65)
        self.assertEqual([(g.hitbox_id, g.bone_id) for g in groups], [(0, 0), (1, 0), (2, 4), (3, 89)])
        for group, (damage, angle, growth, weight_set, end_growth) in zip(
            groups,
            ((2, 130, 100, 70, 130), (2, 130, 100, 70, 130), (3, 90, 90, 120, 120), (3, 90, 90, 50, 120)),
            strict=True,
        ):
            self.assertEqual(
                [
                    (
                        p.start_frame,
                        p.end_frame,
                        p.combat.damage,
                        p.combat.angle,
                        p.combat.base_knockback,
                        p.combat.knockback_growth,
                        p.combat.weight_set_knockback,
                    )
                    for p in group.phases
                ],
                [(start, start + 1, damage, angle, 0, growth, weight_set) for start in (6, 10, 14, 18, 22)]
                + [(26, 27, 5, 361, 40, end_growth, 0)],
            )
            self.assertTrue(all(p.spot is None for p in group.phases))
        with self.assertRaises(HitboxPhaseError):
            get_sweetspots("zelda", 65)

    def test_two_sided_down_smashes_are_not_clean_and_late_variants(self):
        for character, bones, strikes in (
            ("samus", (14, 14), ((6, 8, 16, 120, 110, (50, 50)), (14, 16, 15, 120, 90, (40, 40)))),
            ("yoshi", (20, 21, 21), ((6, 8, 14, 30, 50, (75, 75, 60)), (21, 22, 12, 30, 50, (75, 75, 80)))),
        ):
            with self.subTest(character=character):
                groups = get_hitbox_phases(character, 64)
                self.assertEqual([(g.hitbox_id, g.bone_id) for g in groups], list(enumerate(bones)))
                for group in groups:
                    self.assertEqual(
                        [
                            (
                                p.start_frame,
                                p.end_frame,
                                p.combat.damage,
                                p.combat.angle,
                                p.combat.base_knockback,
                                p.combat.knockback_growth,
                            )
                            for p in group.phases
                        ],
                        [
                            (start, end, damage, angle, base, growths[group.hitbox_id])
                            for start, end, damage, angle, base, growths in strikes
                        ],
                    )
                    self.assertTrue(all(p.spot is None for p in group.phases))
                with self.assertRaises(HitboxPhaseError):
                    get_sweetspots(character, 64)

    def test_multihit_and_partner_zones_keep_exact_script_values(self):
        for character, action, expected in (
            (
                "roy",
                65,
                [
                    (0, 78, [(7, 8, 4, 100), (17, 20, 8, 361)]),
                    (1, 73, [(7, 8, 4, 100), (17, 20, 8, 361)]),
                    (2, 27, [(7, 8, 4, 100), (17, 20, 8, 361)]),
                    (3, 78, [(7, 8, 4, 90), (17, 20, 6, 361)]),
                ],
            ),
            (
                "popo",
                66,
                [
                    (0, 15, [(19, 22, 11, 270)]),
                    (1, 15, [(19, 22, 10, 70)]),
                    (2, 11, [(19, 22, 9, 70)]),
                ],
            ),
            (
                "nana",
                66,
                [
                    (0, 15, [(19, 22, 11, 270)]),
                    (1, 15, [(19, 22, 10, 70)]),
                    (2, 11, [(19, 22, 9, 70)]),
                ],
            ),
        ):
            with self.subTest(character=character, action=action):
                groups = get_hitbox_phases(character, action)
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            [(p.start_frame, p.end_frame, p.combat.damage, p.combat.angle) for p in g.phases],
                        )
                        for g in groups
                    ],
                    expected,
                )
                if character == "roy":
                    self.assertTrue(all(p.spot is None for g in groups for p in g.phases))
                    with self.assertRaises(HitboxPhaseError):
                        get_sweetspots(character, action)
                else:
                    self.assertEqual([g.hitbox_id for g in get_sweetspots(character, action)], [0])
                    self.assertTrue(all(p.spot is None and p.label is None for g in groups[1:] for p in g.phases))

    def test_full_charge_giant_punch_labels_only_named_rear_sourspot(self):
        for action, rear_damage, later_damage in ((373, 18, 30), (378, 16, 27)):
            with self.subTest(action=action):
                groups = get_hitbox_phases("dk", action)
                self.assertEqual([(g.hitbox_id, g.bone_id) for g in groups], [(0, 30), (1, 31), (2, 4)])
                for group in groups:
                    self.assertEqual(
                        [
                            (p.phase_id, p.start_frame, p.end_frame, dataclasses.asdict(p.combat), p.spot, p.label)
                            for p in group.phases
                        ],
                        [
                            (
                                f"{group.hitbox_id}:{group.bone_id}:{index}",
                                start,
                                end,
                                dict(
                                    damage=damage,
                                    angle=angle,
                                    knockback_growth=90,
                                    weight_set_knockback=0,
                                    base_knockback=base,
                                    element=0,
                                    shield_damage=0,
                                    hits_grounded=True,
                                    hits_aerial=True,
                                    hit_group=0,
                                ),
                                spot,
                                label,
                            )
                            for index, start, end, damage, angle, base, spot, label in (
                                (1, 17, 17, rear_damage, 80, 40, "sour", "full-charge rear vertical sourspot"),
                                (2, 18, 21, later_damage, 361, 10, None, None),
                            )
                        ],
                    )
                selected = get_sourspots("dk", action)
                self.assertEqual(selected, get_hitbox_phases("dk", action, spot="sour"))
                self.assertEqual([g.phases for g in selected], [(g.phases[0],) for g in groups])
                self.assertEqual(query.get_framedata("dk", action, spot="sour").phase_hitboxes, selected)
                for select in (
                    get_sweetspots,
                    lambda c, a: get_hitbox_phases(c, a, spot="sweet"),
                    lambda c, a: query.get_framedata(c, a, spot="sweet"),
                ):
                    with self.assertRaises(HitboxPhaseError):
                        select("dk", action)
        for action in (372, 377):
            with self.subTest(partial_charge=action):
                groups = get_hitbox_phases("dk", action)
                self.assertTrue(all(p.spot is None and p.label is None for g in groups for p in g.phases))
                for select in (get_sweetspots, get_sourspots):
                    with self.assertRaises(HitboxPhaseError):
                        select("dk", action)

    def test_climbers_forward_air_selects_only_aerial_target_meteor_signature(self):
        for character in (10, 11):
            with self.subTest(character=character):
                groups = get_hitbox_phases(character, 66)
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            p.phase_id,
                            p.start_frame,
                            p.end_frame,
                            dataclasses.asdict(p.combat),
                            p.spot,
                            p.label,
                        )
                        for g in groups
                        for p in g.phases
                    ],
                    [
                        (
                            hitbox,
                            bone,
                            f"{hitbox}:{bone}:1",
                            19,
                            22,
                            dict(
                                damage=damage,
                                angle=angle,
                                knockback_growth=100,
                                weight_set_knockback=0,
                                base_knockback=40,
                                element=0,
                                shield_damage=0,
                                hits_grounded=grounded,
                                hits_aerial=True,
                                hit_group=0,
                            ),
                            spot,
                            label,
                        )
                        for hitbox, bone, damage, angle, grounded, spot, label in (
                            (0, 15, 11, 270, False, "sweet", "aerial-target meteor variant"),
                            (1, 15, 10, 70, True, None, None),
                            (2, 11, 9, 70, True, None, None),
                        )
                    ],
                )
                selected = get_sweetspots(character, 66)
                self.assertEqual(selected, (groups[0],))
                self.assertEqual(get_hitbox_phases(character, 66, spot="sweet"), selected)
                self.assertEqual(query.get_framedata(character, 66, spot="sweet").phase_hitboxes, selected)
                for select in (
                    get_sourspots,
                    lambda c, a: get_hitbox_phases(c, a, spot="sour"),
                    lambda c, a: query.get_framedata(c, a, spot="sour"),
                ):
                    with self.assertRaises(HitboxPhaseError):
                        select(character, 66)

    def test_pikachu_mid_tail_selection_is_not_damage_or_earliest_ranking(self):
        for group in get_hitbox_phases("pikachu", "UAIR"):
            self.assertEqual(
                [(p.combat.damage, p.combat.angle, p.spot) for p in group.phases],
                [(4, 80, "sour"), (4, 0, "sweet"), (4, 130, "sour")],
            )
        clone = get_hitbox_phases("pichu", "UAIR")
        self.assertTrue(clone)
        self.assertTrue(all(p.combat.angle == 80 and p.spot is None for g in clone for p in g.phases))

    def test_temporal_labels_do_not_reduce_to_global_damage_ranks(self):
        # The entire clean Pikachu tail window is sweet, including 17%/18% zones.
        sweet = get_sweetspots("pikachu", "USMASH")
        self.assertEqual({p.combat.damage for g in sweet for p in g.phases}, {17, 18, 19})
        # Kirby's late foot and clean inner leg both deal 13%; only the foot is sweet.
        groups = get_hitbox_phases("kirby", "USMASH")
        equal_damage = [p for g in groups for p in g.phases if p.combat.damage == 13]
        self.assertEqual({p.spot for p in equal_damage}, {"sweet", "sour"})
        self.assertEqual(
            {
                (g.hitbox_id, p.start_frame, p.end_frame)
                for g in groups
                for p in g.phases
                if p.combat.damage == 13 and p.spot == "sweet"
            },
            {(0, 16, 23), (1, 16, 23)},
        )

    def test_dolphin_slash_alias_retains_ground_and_air_identity(self):
        groups = get_sweetspots("marth", "up-b")
        self.assertEqual(
            [
                (g.action_id, g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage, p.label)
                for g in groups
                for p in g.phases
            ],
            [(367, 0, 5, 5, 13, "startup tip"), (368, 0, 5, 5, 13, "startup tip")],
        )
        # Charge levels are not positional/temporal sweetspots.
        for action in (343, 344, 347):
            with self.subTest(action=action):
                groups = get_hitbox_phases("marth", action)
                self.assertTrue(groups)
                self.assertTrue(all(p.spot is None for g in groups for p in g.phases))

    def test_doctor_slide_retains_sustained_strong_hitbox(self):
        groups = get_hitbox_phases("doc", "DASH_ATTACK")
        self.assertEqual(
            [(g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage, p.spot) for g in groups for p in g.phases],
            [(0, 6, 9, 9, "sweet"), (0, 10, 25, 8, "sour"), (1, 6, 25, 9, "sweet")],
        )
        # ID 1 remains strong after ID 0 weakens; do not split or shorten it.
        sustained = get_sweetspots("doc", "DASH_ATTACK")[1].phases[0]
        self.assertEqual(len(sustained.frames), 20)

    def test_kirby_spin_does_not_invent_unobserved_early_hit(self):
        groups = get_hitbox_phases("kirby", "NAIR")
        self.assertEqual(
            [(g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage, p.spot) for g in groups for p in g.phases],
            [(0, 10, 17, 10, "sweet"), (0, 18, 29, 8, "sour"), (0, 30, 34, 6, "sour")],
        )

    def test_ganondorf_sour_kicks_preserve_useful_semi_spikes(self):
        groups = get_hitbox_phases("ganondorf", "UAIR", spot="sour")
        self.assertEqual(
            [
                (g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage, p.combat.angle, p.label)
                for g in groups
                for p in g.phases
            ],
            [
                (0, 11, 13, 12, 30, "mid semi-spike"),
                (0, 14, 16, 8, 0, "late semi-spike"),
                (1, 11, 13, 10, 30, "mid semi-spike"),
                (1, 14, 16, 6, 0, "late semi-spike"),
            ],
        )

    def test_knee_groups_two_phases_per_physical_hitbox(self):
        groups = get_hitbox_phases("captain_falcon", "FAIR")
        self.assertEqual([(g.hitbox_id, g.bone_id) for g in groups], [(0, 7), (1, 4)])
        for group in groups:
            self.assertEqual(
                [(p.start_frame, p.end_frame, p.combat.damage, p.spot) for p in group.phases],
                [(14, 16, 18, "sweet"), (17, 30, 6, "sour")],
            )

    def test_exact_phase_and_spot_filters_intersect(self):
        sweet = get_sweetspots("captain_falcon", "FAIR")
        phase_id = sweet[0].phases[0].phase_id
        selected = get_hitbox_phases("captain_falcon", "FAIR", phase_id=phase_id, hitbox_id=0, spot="sweet")
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0].phases, sweet[0].phases)
        with self.assertRaises(HitboxPhaseError):
            get_hitbox_phases("captain_falcon", "FAIR", phase_id=phase_id, spot="sour")

    def test_spatial_curated_labels(self):
        cases = [
            ("marth", "FSMASH_MID", [3], [0, 1, 2]),
            ("marth", "FAIR", [3], [0, 1, 2]),
            ("roy", "FSMASH_MID", [0, 1, 2], [3]),
            ("zelda", "FAIR", [2], [0, 1]),
            ("zelda", "BAIR", [2], [0, 1]),
            ("samus", "BAIR", [2], [0, 1]),
            ("mario", "FSMASH_HIGH", [0], [1, 2]),
            ("mario", "FSMASH_MID", [0], [1, 2]),
            ("mario", "FSMASH_LOW", [0], [1, 2]),
            ("young_link", "DAIR", [2], [0, 1]),
            ("luigi", "DAIR", [2], [0, 1]),
            ("captain_falcon", "DAIR", [2], [0, 1]),
        ]
        for character, action, sweet, sour in cases:
            with self.subTest(character=character, action=action):
                self.assertEqual([g.hitbox_id for g in get_sweetspots(character, action)], sweet)
                self.assertEqual([g.hitbox_id for g in get_sourspots(character, action)], sour)

    def test_new_spatial_labels_match_reviewed_signatures(self):
        cases = [
            (
                "zelda",
                "BAIR",
                [
                    (0, 13, 5, 8, 10, 361, 0, "sour", "non-lightning kick"),
                    (1, 4, 5, 8, 10, 361, 0, "sour", "non-lightning kick"),
                    (2, 16, 5, 8, 20, 361, 2, "sweet", "lightning kick"),
                ],
            ),
            (
                "samus",
                "BAIR",
                [
                    (0, 14, 9, 12, 10, 361, 0, "sour", "leg"),
                    (1, 14, 9, 12, 10, 361, 0, "sour", "leg"),
                    (2, 18, 9, 12, 14, 361, 0, "sweet", "foot"),
                ],
            ),
            (
                "mario",
                "FSMASH_HIGH",
                [
                    (0, 0, 12, 16, 19, 361, 1, "sweet", "fire blast"),
                    (1, 0, 12, 16, 15, 361, 0, "sour", "arm"),
                    (2, 29, 12, 16, 15, 361, 0, "sour", "arm"),
                ],
            ),
            (
                "mario",
                "FSMASH_MID",
                [
                    (0, 0, 12, 16, 18, 361, 1, "sweet", "fire blast"),
                    (1, 0, 12, 16, 11, 361, 0, "sour", "arm"),
                    (2, 29, 12, 16, 10, 361, 0, "sour", "arm"),
                ],
            ),
            (
                "mario",
                "FSMASH_LOW",
                [
                    (0, 0, 12, 16, 17, 361, 1, "sweet", "fire blast"),
                    (1, 0, 12, 16, 13, 361, 0, "sour", "arm"),
                    (2, 29, 12, 16, 13, 361, 0, "sour", "arm"),
                ],
            ),
            (
                "luigi",
                "DAIR",
                [
                    (0, 4, 10, 14, 16, 361, 0, "sour", "non-meteor"),
                    (1, 55, 10, 14, 16, 361, 0, "sour", "non-meteor"),
                    (2, 54, 10, 14, 16, 270, 0, "sweet", "meteor"),
                ],
            ),
            (
                "captain_falcon",
                "DAIR",
                [
                    (0, 14, 16, 20, 16, 270, 0, "sour", "meteor"),
                    (1, 13, 16, 20, 16, 270, 0, "sour", "meteor"),
                    (2, 4, 16, 20, 16, 290, 0, "sweet", "nipple spike"),
                ],
            ),
            (
                "young_link",
                "DAIR",
                [
                    (0, 0, 13, 15, 14, 70, 3, "sour", "early non-meteor"),
                    (0, 0, 16, 64, 17, 70, 3, "sour", "late non-meteor"),
                    (1, 0, 13, 15, 14, 70, 3, "sour", "early non-meteor"),
                    (1, 0, 16, 64, 17, 70, 3, "sour", "late non-meteor"),
                    (2, 0, 13, 15, 16, 270, 1, "sweet", "early fire meteor"),
                    (2, 0, 16, 64, 21, 270, 1, "sweet", "late fire meteor"),
                ],
            ),
        ]
        for character, action, expected in cases:
            with self.subTest(character=character, action=action):
                groups = get_hitbox_phases(character, action)
                self.assertEqual(
                    [
                        (
                            g.hitbox_id,
                            g.bone_id,
                            p.start_frame,
                            p.end_frame,
                            p.combat.damage,
                            p.combat.angle,
                            p.combat.element,
                            p.spot,
                            p.label,
                        )
                        for g in groups
                        for p in g.phases
                    ],
                    expected,
                )
                for spot in ("sweet", "sour"):
                    normal = query.get_framedata(character, action)
                    filtered = query.get_framedata(character, action, spot=spot)
                    self.assertEqual(filtered.segments, normal.segments)
                    self.assertEqual(filtered.phase_hitboxes, get_hitbox_phases(character, action, spot=spot))
                    selected = filtered.phase_hitboxes[0].phases[0]
                    self.assertEqual(
                        get_hitbox_phases(character, action, phase_id=selected.phase_id, spot=spot)[0].phases,
                        (selected,),
                    )

    def test_unclassified_is_not_inferred_from_damage(self):
        groups = get_hitbox_phases("fox", "FAIR")
        self.assertTrue(groups)
        self.assertTrue(all(p.spot is None for g in groups for p in g.phases))
        with self.assertRaises(HitboxPhaseError):
            get_sweetspots("fox", "FAIR")

    def test_catalog_integrity(self):
        catalog = _catalog()
        self.assertEqual(catalog["build"]["version"], "1.02")
        self.assertEqual(catalog["extractor_commit"], "d255abefd162cfb63aabe875fb99aec4b62726ef")
        self.assertEqual(
            catalog["csv_sha256"],
            hashlib.sha256(files("melee").joinpath("framedata.csv").read_bytes()).hexdigest(),
        )
        self.assertNotIn("iso_path", catalog["build"])
        for key, groups in catalog["actions"].items():
            ids = set()
            for group in groups:
                previous = 0
                for phase in group["phases"]:
                    self.assertNotIn(phase["phase_id"], ids, key)
                    ids.add(phase["phase_id"])
                    self.assertGreater(phase["start_frame"], previous, key)
                    self.assertEqual(
                        [f[0] for f in phase["frames"]], list(range(phase["start_frame"], phase["end_frame"] + 1)), key
                    )
                    self.assertTrue(all(math.isfinite(v) for f in phase["frames"] for v in f), key)
                    self.assertTrue(all(f[4] >= 0 for f in phase["frames"]), key)
                    previous = phase["end_frame"]

    def test_filtered_result_keeps_csv_segments_separate(self):
        normal = query.get_framedata("captain_falcon", "FAIR")
        sweet = query.get_framedata("captain_falcon", "FAIR", spot="sweet")
        self.assertEqual(sweet.segments, normal.segments)
        self.assertEqual(sweet.phase_hitboxes, get_sweetspots("captain_falcon", "FAIR"))

    def test_marth_jab_two_public_frame_boundary(self):
        character, action = melee.Character.MARTH, melee.Action.NEUTRAL_ATTACK_2
        source = _action_hitboxes(character, action)
        public = get_hitbox_phases(character.value, action.value)
        self.assertEqual(len(public), 4)
        result = query.get_framedata(character.value, action.value)
        self.assertEqual(result.phase_hitboxes, public)
        summary, = result.resolved_actions
        self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (5, 9))
        self.assertEqual(
            {
                frame
                for segment in result.segments
                if segment.attack_state is melee.AttackState.ATTACKING
                for frame in range(segment.start_frame, segment.end_frame + 1)
            },
            {5, 6, 7, 8, 9},
        )
        rows = query.get_raw_framedata_csv(
            character.value, action.value, frame_start=3, frame_end=9, attack_state="attacking"
        ).rows
        self.assertEqual([row["frame"] for row in rows], ["4", "5", "6", "7", "8"])
        for raw_group, group in zip(source, public, strict=True):
            raw, = raw_group.phases
            phase, = group.phases
            self.assertEqual((raw.start_frame, raw.end_frame), (4, 8))
            self.assertEqual((phase.start_frame, phase.end_frame), (5, 9))
            self.assertEqual(tuple(frame.frame for frame in phase.frames), (5, 6, 7, 8, 9))
            self.assertEqual(
                dataclasses.replace(
                    phase, start_frame=4, end_frame=8,
                    frames=tuple(dataclasses.replace(frame, frame=frame.frame - 1) for frame in phase.frames),
                ),
                raw,
            )

        data = melee.FrameData()
        attacker, defender = melee.PlayerState(), melee.PlayerState()
        attacker.character, attacker.action = character, action
        attacker.on_ground = attacker.facing = defender.on_ground = True
        defender.character = melee.Character.FOX
        stage = melee.Stage.FINAL_DESTINATION
        phase = get_sweetspots(character.value, action.value)[0].phases[0]
        for current, contact in ((3, 5), (4, 5), (8, 9), (9, 0)):
            with self.subTest(current=current):
                attacker.action_frame = current
                sample = phase.frames[-1] if current >= 8 else phase.frames[0]
                defender.position.x = np.float32(sample.x)
                defender.position.y = sample.y - data.characterdata[defender.character]["size"]
                self.assertEqual(data.in_range_sweetspot(attacker, defender, stage), contact)
                self.assertEqual(data.in_range(attacker, defender, stage), contact)
        self.assertEqual(data.first_hitbox_frame(character, action), 5)
        self.assertEqual(data.last_hitbox_frame(character, action), 9)

    def test_reviewed_grabs_and_jabs_keep_raw_keys_and_public_activity(self):
        # Inclusive public windows from the common entry and script commands.
        windows = (
            (45, 3, 4, (0, 1, 4, 9, 17, 22)),
            (45, 3, 5, (7,)), (45, 4, 5, (8,)), (45, 4, 6, (14,)),
            (45, 5, 7, (2, 10, 11, 13)), (45, 5, 9, (18,)), (45, 5, 11, (3,)),
            (45, 6, 7, (15,)), (45, 7, 8, (6, 20)), (45, 9, 11, (5,)),
            (46, 5, 6, (17,)), (46, 5, 9, (0,)), (46, 6, 12, (2,)),
            (46, 7, 10, (8,)), (46, 7, 11, (6, 20)),
            (212, 7, 8, (0, 1, 2, 4, 7, 9, 10, 11, 12, 15, 16, 17, 18, 21, 22, 23, 24, 25, 26)),
            (212, 8, 9, (3, 8)), (212, 9, 10, (5,)), (212, 12, 13, (19,)), (212, 18, 23, (14,)),
            (214, 7, 8, (9, 10, 11)), (214, 8, 9, (7,)), (214, 9, 10, (16,)),
            (214, 10, 11, (3, 8, 18, 26)), (214, 10, 12, (5,)),
            (214, 11, 12, (0, 2, 4, 12, 15, 17, 21, 23, 24)),
            (214, 11, 13, (25,)), (214, 11, 16, (14,)), (214, 12, 13, (1, 19, 22)),
        )
        for action, first, last, fighters in windows:
            for fighter in fighters:
                with self.subTest(fighter=fighter, action=action):
                    adjusted = (fighter, action) in {(9, 45), (9, 212), (9, 214), (19, 212), (19, 214)}
                    self.check_contiguous_window(fighter, action, first, last, shift=0 if adjusted else 1)

    def check_contiguous_window(self, fighter, action, first, last, *, shift):
        raw = query.get_raw_framedata_csv(fighter, action, attack_state="attacking")
        self.assertEqual([int(row["frame"]) for row in raw.rows], list(range(first - shift, last + 1 - shift)))
        result = query.get_framedata(fighter, action)
        summary, = result.resolved_actions
        self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (first, last))
        promoted = (
            (action == 45 and fighter in (1, 2, 7, 13, 15, 18, 22)) or (action == 46 and fighter == 2)
            or (action == 212 and fighter in (1, 2, 7, 12, 15, 18, 22))
            or action in (214, 350)
        )
        self.assertEqual(result.segments[0].start_frame, 1 if promoted else 1 + shift)
        if action == 214:
            opening = {
                key for segment in result.segments
                for key in range(segment.start_frame, min(segment.end_frame, 3) + 1)
            }
            self.assertEqual(opening, {1, 3} if shift else {1, 2, 3})
        active = set(range(first, last + 1))
        self.assertEqual(
            {pose.frame for g in result.phase_hitboxes for phase in g.phases for pose in phase.frames}, active
        )
        source = _action_hitboxes(melee.Character(fighter), melee.Action(action))
        self.check_source_phases(result.phase_hitboxes, source, shift)
        if (fighter, action) == (2, 46):
            self.assertEqual(result.segments[-1].end_frame, last)
        else:
            self.assertGreater(result.segments[-1].end_frame, last)
        self.assertEqual(
            {
                frame for segment in result.segments if any(box.active for box in segment.hitboxes)
                for frame in range(segment.start_frame, segment.end_frame + 1)
            },
            active,
        )

    def test_hand_slap_and_taunt_keep_raw_samples_and_project_each_pulse(self):
        data = melee.FrameData()
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        for fighter, action, keys in ((3, 384, (6, 7, 17, 18)), (17, 264, (46,))):
            with self.subTest(fighter=fighter, action=action):
                character, move = melee.Character(fighter), melee.Action(action)
                result = query.get_framedata(fighter, action)
                self.check_source_phases(result.phase_hitboxes, _action_hitboxes(character, move), 1)
                slots = range(4) if fighter == 3 else range(1)
                self.assertEqual(
                    [(g.hitbox_id, p.frame) for g in result.phase_hitboxes for phase in g.phases for p in phase.frames],
                    [(slot, key) for slot in slots for key in keys],
                )
                raw = query.get_raw_framedata_csv(fighter, action)
                self.assertEqual([int(row["frame"]) for row in raw.rows if row["hitbox_1_status"] == "True"],
                                 [key - 1 for key in keys])
                observed = {
                    frame: sum(h.active for h in segment.hitboxes)
                    for segment in result.segments for frame in range(segment.start_frame, segment.end_frame + 1)
                }
                self.assertEqual(observed, {n: len(slots) if n in keys else 0 for n in range(2, len(raw.rows) + 2)})
                attacker = melee.PlayerState(character=character, action=move, on_ground=True, facing=True)
                for current in range(keys[0] - 1, keys[-1] + 1):
                    attacker.action_frame = current
                    expected = next((key for key in keys if key > current), 0)
                    self.assertEqual(data.in_range(attacker, target, melee.Stage.FINAL_DESTINATION), expected)
                    self.assertEqual(data.in_range(attacker, target, melee.Stage.FINAL_DESTINATION, hitbox_id=0),
                                     expected)

    def test_ground_side_special_activation_preserves_search_and_missing_air_hit(self):
        for fighter, air_end, damage in ((2, 74, 7), (25, 75, 17)):
            with self.subTest(fighter=fighter):
                for action in (349, 351):
                    startup = query.get_framedata(fighter, action)
                    self.assertEqual(startup.segments[0].start_frame, 1)
                    source = _action_hitboxes(melee.Character(fighter), melee.Action(action))
                    self.assertEqual(startup.phase_hitboxes, source)
                self.assertFalse(get_hitbox_phases(fighter, 352))
                with self.assertRaises(query.FramedataQueryError):
                    query.get_framedata(fighter, 352)
                self.check_contiguous_window(fighter, 350, 4, 8, shift=1)
                actions = query.get_framedata(fighter, "side-special").resolved_actions
                self.assertEqual(
                    [(a.action_id, a.first_hitbox_frame, a.last_hitbox_frame) for a in actions],
                    [(349, 15, 34), (350, 4, 8), (351, 18, air_end)],
                )
                self.assertEqual((actions[1].total_frames, actions[1].iasa_frame), (25, 25))
                group, = get_hitbox_phases(fighter, 350, phase_id="0:25:1")
                phase, = group.phases
                self.assertEqual((phase.start_frame, phase.end_frame, phase.combat.damage), (4, 8, damage))
                self.assertEqual([pose.frame for pose in phase.frames], [4, 5, 6, 7, 8])

    def test_ground_side_special_predictions_use_activated_frames(self):
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        defender = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        for character in (melee.Character.CPTFALCON, melee.Character.GANONDORF):
            action = melee.Action(350)
            attacker = melee.PlayerState(character=character, action=action, on_ground=True, facing=True)
            phase = _action_hitboxes(character, action)[0].phases[0]
            for current, contact in ((2, 4), (3, 4), (7, 8), (8, 0)):
                with self.subTest(character=character, current=current):
                    attacker.action_frame = current
                    sample = phase.frames[0] if current < 4 else phase.frames[-1]
                    defender.position.x = np.float32(sample.x)
                    defender.position.y = sample.y - data.characterdata[defender.character]["size"]
                    self.assertEqual(data.in_range(attacker, defender, stage, phase_id=phase.phase_id), contact)
                    # Ganondorf's historical CSV captured the opposite facing.
                    if character is melee.Character.GANONDORF:
                        defender.position.x = np.float32(-sample.x)
                    self.assertEqual(data.in_range(attacker, defender, stage), contact)
                    self.assertEqual(data.range_forward(character, action, current, hitbox_id=0) > 0, contact > 0)

    def test_ground_tether_marker_precedes_recorded_grab_slots(self):
        data = melee.FrameData()
        for fighter, action, slots in (
            (6, 212, range(11, 18)), (6, 214, range(12, 18)),
            (13, 212, range(18, 38)), (13, 214, (*range(18, 29), *range(30, 34))),
            (20, 212, range(11, 15)), (20, 214, range(14, 18)),
        ):
            with self.subTest(fighter=fighter, action=action):
                result = query.get_framedata(fighter, action)
                self.assertFalse(result.phase_hitboxes)
                self.assertEqual(result.segments[0].start_frame, 1 if action == 214 or fighter == 13 else 2)
                self.assertEqual([s.start_frame for s in result.segments if s.projectile], [8])
                self.assertEqual(result.resolved_actions[0].first_hitbox_frame, 8)
                active = {
                    f: any(h.active for h in s.hitboxes)
                    for s in result.segments for f in range(s.start_frame, s.end_frame + 1)
                }
                self.assertEqual([f for f, enabled in active.items() if enabled], list(slots))
                self.assertFalse(active[slots[0] - 1])
                self.assertFalse(active[slots[-1] + 1])
                if (fighter, action) == (13, 214):
                    self.assertFalse(active[29])
                raw = query.get_raw_framedata_csv(fighter, action, frame_start=7, frame_end=slots[0] - 1)
                self.assertEqual(raw.rows[0]["projectile"], "True")
                self.assertEqual(raw.rows[-1]["hitbox_1_status"], "True")
                attacker = melee.PlayerState(
                    character=melee.Character(fighter), action=melee.Action(action),
                    action_frame=slots[0] - 1, on_ground=True, facing=True,
                )
                target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
                target.position.x = np.float32(raw.rows[-1]["hitbox_1_x"])
                self.assertEqual(data.in_range(attacker, target, melee.Stage.FINAL_DESTINATION), slots[0])

    def test_rapid_jab_pulses_use_the_loop_counter_not_elapsed_time(self):
        for fighter, starts in (
            (1, (3, 10, 17, 24, 31)), (22, (3, 10, 17, 24, 31)),
            (2, (5, 13, 21, 29, 36)), (4, (2, 6, 10, 14, 18)),
            (7, (3, 9, 15, 21, 27, 33)),
        ):
            with self.subTest(fighter=fighter):
                result = query.get_framedata(fighter, 48)
                source = _action_hitboxes(melee.Character(fighter), melee.Action.LOOPING_ATTACK_MIDDLE)
                self.check_source_phases(result.phase_hitboxes, source, 1)
                expected = {frame for start in starts for frame in (start, start + 1)}
                self.assertEqual(
                    {p.frame for group in result.phase_hitboxes for phase in group.phases for p in phase.frames},
                    expected,
                )
                self.assertEqual((result.segments[0].start_frame, result.segments[0].end_frame), (1, 1))
                self.assertEqual(result.segments[1].start_frame, 3)
                recorded = {
                    f for s in result.segments if any(h.active for h in s.hitboxes)
                    for f in range(s.start_frame, s.end_frame + 1)
                }
                self.assertEqual(recorded, expected - {2} if fighter == 4 else expected)
                self.assertFalse(any(s.projectile for s in result.segments))
        for fighter, action in ((16, 48), (24, 343)):
            result = query.get_framedata(fighter, action)
            self.assertEqual(result.segments[0].start_frame, 1)
            self.assertEqual(result.phase_hitboxes, _action_hitboxes(melee.Character(fighter), melee.Action(action)))

    def test_air_catch_translates_recorded_slots_not_script_duration(self):
        for fighter, action, first, last, markers in (
            (6, 360, 11, 18, [6]), (20, 360, 11, 15, [6]), (13, 357, 10, 28, []),
        ):
            with self.subTest(fighter=fighter):
                result = query.get_framedata(fighter, action)
                self.assertFalse(result.phase_hitboxes)
                self.assertEqual(result.segments[0].start_frame, 1 if fighter == 13 else 2)
                self.assertEqual([s.start_frame for s in result.segments if s.projectile], markers)
                recorded = {
                    f: any(h.active for h in s.hitboxes)
                    for s in result.segments for f in range(s.start_frame, s.end_frame + 1)
                }
                self.assertEqual([f for f, active in recorded.items() if active], list(range(first, last + 1)))
                self.assertFalse(recorded[first - 1])
                self.assertFalse(recorded[last + 1])
                raw = query.get_raw_framedata_csv(fighter, action, frame_start=first - 1, frame_end=first - 1)
                self.assertEqual([row["frame"] for row in raw.rows], [str(first - 1)])
                self.assertEqual(raw.rows[0]["hitbox_1_status"], "True")

    def test_launch_pose_time_is_distinct_from_recorded_travel(self):
        data = melee.FrameData()
        for fighter, last in ((1, 30), (22, 22)):
            with self.subTest(fighter=fighter):
                result = query.get_framedata(fighter, 356)
                character, action = melee.Character(fighter), melee.Action(356)
                self.check_source_phases(result.phase_hitboxes, _action_hitboxes(character, action), 1)
                phase, = result.phase_hitboxes[0].phases
                self.assertEqual([p.frame for p in phase.frames], list(range(2, 31)))
                summary, = result.resolved_actions
                self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (1, last))
                self.assertEqual(data.hitbox_count(character, action), 1)
                observed = set(range(1, last + 1))
                if fighter == 1:
                    observed.remove(2)
                self.assertEqual(set(data.framedata[character][action]), observed)
                raw = query.get_raw_framedata_csv(fighter, 356, frame_start=2, frame_end=2)
                self.assertEqual([r["frame"] for r in raw.rows], ["2"])
                second = result.segments[1]
                self.assertEqual(second.start_frame, 3 if fighter == 1 else 2)
                self.assertEqual(second.hitboxes[0].x, float(raw.rows[0]["hitbox_1_x"]))

    def test_giant_punch_air_loop_preserves_entry_and_skips_the_second_delta(self):
        result = query.get_framedata(3, 375)
        observed = {n: s.locomotion_y for s in result.segments for n in range(s.start_frame, s.end_frame + 1)}
        self.assertEqual(sorted(observed), [1, *range(3, 13)])
        self.assertEqual([observed[n] for n in (1, 3, 4, 5)], [0.45700073, 0.25700378, 0.15699768, 0.056999207])
        raw = query.get_raw_framedata_csv(3, 375, frame_start=2, frame_end=2)
        self.assertEqual([row["frame"] for row in raw.rows], ["2"])
        self.assertEqual(float(raw.rows[0]["locomotion_y"]), observed[3])
        self.assertEqual(query.get_framedata(3, 370).segments[-1].end_frame, 11)

    def test_final_cutter_opener_has_distinct_recorded_and_catalog_samples(self):
        data = melee.FrameData()
        character, action = melee.Character.KIRBY, melee.Action.KIRBY_SPECIAL_AIR_HI2
        result = query.get_framedata(4, 390)
        self.check_source_phases(result.phase_hitboxes, _action_hitboxes(character, action), 1)
        poses = {p.frame for group in result.phase_hitboxes for phase in group.phases for p in phase.frames}
        self.assertEqual(poses, {2, *range(25, 35)})
        recorded = data.framedata[character][action]
        self.assertEqual(sorted(recorded), [1, *range(3, 35)])
        self.assertEqual([n for n, row in recorded.items() if row["hitbox_1_status"]], [1, *range(25, 35)])
        self.assertEqual(data.hitbox_count(character, action), 2)
        raw = query.get_raw_framedata_csv(4, 390, frame_start=2, frame_end=2)
        self.assertEqual([row["frame"] for row in raw.rows], ["2"])
        self.assertEqual(float(raw.rows[0]["locomotion_y"]), recorded[3]["locomotion_y"])
        actor = melee.PlayerState(character=character, action=action, action_frame=1, on_ground=False, facing=True)
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        target.position.x = np.float32(6.127)
        self.assertEqual(data.in_range(actor, target, melee.Stage.FINAL_DESTINATION, phase_id="0:0:1"), 0)
        self.assertNotIn(2, recorded)

    def test_inhale_loop_records_entry_but_samples_the_first_static_pose_one_tick_later(self):
        data = melee.FrameData()
        character = melee.Character.KIRBY
        for motion, ids in ((354, [0, 1]), (372, [1])):
            with self.subTest(motion=motion):
                action = melee.Action(motion)
                result = query.get_framedata(4, motion)
                self.check_source_phases(result.phase_hitboxes, _action_hitboxes(character, action), 1)
                self.assertEqual([g.hitbox_id for g in result.phase_hitboxes], ids)
                recorded = data.framedata[character][action]
                self.assertEqual(sorted(recorded), [1, *range(3, 19)])
                self.assertEqual(data.hitbox_count(character, action), 1)
                samples = {k: s for s in result.segments for k in range(s.start_frame, s.end_frame + 1)}
                self.assertEqual(sorted(samples), sorted(recorded))
                raw = query.get_raw_framedata_csv(4, motion, frame_start=2, frame_end=2, attack_state="attacking")
                self.assertEqual([row["frame"] for row in raw.rows], ["2"])
                for group in result.phase_hitboxes:
                    phase, = group.phases
                    slot = group.hitbox_id
                    self.assertEqual((phase.phase_id, phase.start_frame, phase.end_frame), (f"{slot}:57:1", 2, 18))
                    self.assertGreater(samples[1].hitboxes[slot].y - phase.frames[0].y, 0.00006)
                    height = raw.rows[0]["hitbox_1_y"] if slot == 0 else raw.rows[0]["hitbox_2_y"]
                    self.assertEqual(float(height), samples[3].hitboxes[slot].y)
                    for pose in phase.frames[1:]:
                        self.assertAlmostEqual(samples[pose.frame].hitboxes[slot].y, pose.y, delta=0.000005)

    def test_peach_bomber_search_has_a_recorded_entry_before_the_first_static_pose(self):
        character, action = melee.Character.PEACH, melee.Action.PEACH_SPECIAL_AIR_S_JUMP
        result = query.get_framedata(9, 360)
        self.check_source_phases(result.phase_hitboxes, _action_hitboxes(character, action), 1)
        group, = result.phase_hitboxes
        phase, = group.phases
        self.assertEqual((phase.phase_id, phase.start_frame, phase.end_frame, phase.combat.damage), ("0:4:1", 2, 10, 0))
        samples = {k: s for s in result.segments for k in range(s.start_frame, s.end_frame + 1)}
        self.assertEqual(sorted(samples), list(range(1, 26)))
        self.assertEqual([k for k, s in samples.items() if s.hitboxes[0].active], list(range(1, 11)))
        self.assertGreater(abs(phase.frames[0].y - samples[1].hitboxes[0].y), 0.1)
        for pose in phase.frames:
            self.assertAlmostEqual(pose.y, samples[pose.frame].hitboxes[0].y, delta=0.000002)

    def test_rollout_release_has_one_recorded_sample_not_59_ticks_of_movement(self):
        data = melee.FrameData()
        fighter = melee.Character.JIGGLYPUFF
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        for motion, source, slots in ((350, 1, 3), (358, 2, 1)):
            with self.subTest(motion=motion):
                action = melee.Action(motion)
                result = query.get_framedata(15, motion)
                summary, = result.resolved_actions
                bounds = summary.first_hitbox_frame, summary.last_hitbox_frame, summary.total_frames
                self.assertEqual(bounds, (1, 1, 1))
                segment, = result.segments
                self.assertEqual((segment.start_frame, segment.end_frame), (1, 1))
                self.assertEqual(sum(h.active for h in segment.hitboxes), slots)
                self.assertEqual(data.attack_state(fighter, action, 1), melee.AttackState.ATTACKING)
                raw = query.get_raw_framedata_csv(
                    15, motion, frame_start=source, frame_end=source, attack_state="attacking",
                )
                self.assertEqual([r["frame"] for r in raw.rows], [str(source)])
                other = 3 - source
                self.assertFalse(query.get_raw_framedata_csv(15, motion, frame_start=other, frame_end=other).rows)
                group, = result.phase_hitboxes
                phase, = group.phases
                self.assertEqual((group.hitbox_id, phase.combat.damage), (0, 10))
                self.assertEqual([pose.frame for pose in phase.frames], list(range(1, 60)))
                actor = melee.PlayerState(character=fighter, action=action, action_frame=1, on_ground=motion == 350)
                stage = melee.Stage.FINAL_DESTINATION
                for extent in (data.range_forward, data.range_backward):
                    self.assertEqual(extent(fighter, action, 1), 0)
                    self.assertAlmostEqual(extent(fighter, action, 1, phase_id=phase.phase_id), 1.953, places=6)
                    self.assertEqual(extent(fighter, action, 59, phase_id=phase.phase_id), 0)
                self.assertEqual(data.in_range(actor, target, stage), 0)
                self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                self.assertEqual(set(data.framedata[fighter][action]), {1})

    def test_shadow_ball_charge_projects_recorded_keys_but_not_static_poses(self):
        data = melee.FrameData()
        for motion in (342, 347, 343, 348):
            with self.subTest(motion=motion):
                charging = motion in (342, 347)
                action = melee.Action(motion)
                result = query.get_framedata(16, motion)
                samples = {k: s for s in result.segments for k in range(s.start_frame, s.end_frame + 1)}
                self.assertEqual(sorted(samples), [1, *range(3, 9)] if charging else list(range(2, 9)))
                self.assertEqual(set(data.framedata[melee.Character.MEWTWO][action]), set(samples))
                self.assertEqual(
                    [k for k, s in samples.items() if s.hitboxes[0].active],
                    [1, 5, 6, 7] if charging else [2, 4, 7],
                )
                summary, = result.resolved_actions
                self.assertEqual(
                    [(r.start_frame, r.end_frame) for r in summary.hitbox_active_ranges],
                    [(1, 1), (5, 7)] if charging else [(2, 2), (4, 4), (7, 7)],
                )
                self.assertEqual(result.phase_hitboxes, _action_hitboxes(melee.Character.MEWTWO, action))
                raw = query.get_raw_framedata_csv(16, motion, attack_state="attacking")
                self.assertEqual(
                    [r["frame"] for r in raw.rows if r["hitbox_1_status"] == "True"],
                    ["1", "4", "5", "6"] if charging else ["1", "3", "6"],
                )

    def test_pk_thunder_body_recording_omits_one_rise_not_a_hitbox_clear(self):
        result = query.get_framedata(8, 365)
        summary, = result.resolved_actions
        self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame, summary.total_frames), (1, 36, 70))
        self.assertEqual([(r.start_frame, r.end_frame) for r in summary.hitbox_active_ranges], [(1, 1), (3, 36)])
        group, = result.phase_hitboxes
        self.assertEqual([(p.start_frame, p.end_frame, p.spot) for p in group.phases],
                         [(1, 9, "sweet"), (10, 36, "sour")])
        frames = {k: s for s in result.segments for k in range(s.start_frame, s.end_frame + 1)}
        self.assertEqual(sorted(frames), [1, *range(3, 71)])
        self.assertEqual([frames[n].hitboxes[0].size for n in (9, 10)], [5.6637, 3.906])
        self.assertEqual(melee.FrameData().hitbox_count(melee.Character.NESS, melee.Action.NESS_SPECIAL_AIR_HI), 1)
        raw = query.get_raw_framedata_csv(8, 365, frame_start=35, frame_end=36, attack_state="attacking")
        self.assertEqual([r["frame"] for r in raw.rows], ["35"])

    def test_kirby_rapid_jab_prediction_skips_the_unrecorded_active_pose(self):
        data = melee.FrameData()
        actor = melee.PlayerState(
            character=melee.Character.KIRBY, action=melee.Action(48), on_ground=True, facing=True, action_frame=1,
        )
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        phase = get_hitbox_phases(4, 48)[0].phases[0]
        self.assertEqual(phase.start_frame, 2)
        target.position.x = np.float32(phase.frames[0].x)
        target.position.y = np.float32(phase.frames[0].y - data.characterdata[target.character]["size"])
        stage = melee.Stage.FINAL_DESTINATION
        self.assertEqual(data.in_range(actor, target, stage), 3)
        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 3)
        self.assertNotIn(2, data.framedata[actor.character][actor.action])

    def test_launch_scripts_and_flight_rows_keep_separate_action_ownership(self):
        data = melee.FrameData()
        for fighter, releases, flight, last in (
            (12, (), 350, 40), (23, (347, 352), 350, 40), (17, (347, 348, 353, 354), 351, 44),
        ):
            with self.subTest(fighter=fighter):
                character = melee.Character(fighter)
                for release in releases:
                    action = melee.Action(release)
                    result = query.get_framedata(fighter, release)
                    self.check_source_phases(result.phase_hitboxes, _action_hitboxes(character, action), 1)
                    self.assertEqual(
                        [(p.start_frame, p.end_frame) for g in result.phase_hitboxes for p in g.phases], [(5, last)]
                    )
                    self.assertEqual(result.resolved_actions[0].first_hitbox_frame, -1)
                    self.assertEqual(set(data.framedata[character][action]), {1, 2, 3})
                result = query.get_framedata(fighter, flight)
                self.assertFalse(result.phase_hitboxes)
                summary, = result.resolved_actions
                self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (5, last))
                self.assertEqual(sorted(data.framedata[character][melee.Action(flight)]), list(range(5, last + 1)))
                raw = query.get_raw_framedata_csv(fighter, flight, attack_state="attacking", frame_end=4)
                self.assertEqual([r["frame"] for r in raw.rows], ["4"])

    def test_thunder_preserves_first_sample_and_missing_second_without_an_extra_hit(self):
        data = melee.FrameData()
        for character in (melee.Character.PIKACHU, melee.Character.PICHU):
            for motion in (361, 365):
                with self.subTest(character=character, motion=motion):
                    action = melee.Action(motion)
                    result = query.get_framedata(character.value, motion)
                    summary, = result.resolved_actions
                    self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (1, 9))
                    self.assertEqual(summary.total_frames, 10)
                    self.assertEqual(
                        [(r.hitbox_index, r.start_frame, r.end_frame) for r in summary.hitbox_active_ranges],
                        [(1, 1, 1), (1, 3, 9)],
                    )
                    self.assertEqual(data.hitbox_count(character, action), 1)
                    samples = {
                        n: segment for segment in result.segments
                        for n in range(segment.start_frame, segment.end_frame + 1)
                    }
                    self.assertEqual(list(samples), [1, *range(3, 11)])
                    self.assertEqual(set(data.framedata[character][action]), set(samples))
                    self.assertEqual([n for n, s in samples.items() if s.hitboxes[0].active], [1, *range(3, 10)])
                    if motion == 365:
                        for n, s in samples.items():
                            self.assertAlmostEqual(s.locomotion_y, 0.644 - (n - 1) * 0.016, places=5)
                    self.assertEqual(result.phase_hitboxes, _action_hitboxes(character, action))
                    self.assertEqual(
                        [p.frame for g in result.phase_hitboxes for phase in g.phases for p in phase.frames],
                        list(range(1, 10)),
                    )
                    raw = query.get_raw_framedata_csv(character.value, motion, attack_state="attacking")
                    self.assertEqual([row["frame"] for row in raw.rows], list(map(str, range(1, 9))))
                    clear = query.get_raw_framedata_csv(character.value, motion, frame_start=9, attack_state="cooldown")
                    self.assertEqual([row["frame"] for row in clear.rows], ["9"])

    def test_zelda_air_neutral_removes_the_extra_tick_only_from_public_keys(self):
        data = melee.FrameData()
        pulses = [12, 15, 18, 21, 24, 27]
        for motion, lag in ((341, 0), (342, 1)):
            with self.subTest(motion=motion):
                action = melee.Action(motion)
                rows = data.framedata[melee.Character.ZELDA][action]
                self.assertEqual(sorted(rows), list(range(1, 60)))
                self.assertEqual([n for n, row in rows.items() if row["hitbox_1_status"]], pulses)
                self.assertEqual(data.hitbox_count(melee.Character.ZELDA, action), 6)
                result = query.get_framedata(19, motion)
                self.assertEqual([p.start_frame for p in result.phase_hitboxes[0].phases], pulses)
                self.check_source_phases(result.phase_hitboxes, _action_hitboxes(melee.Character.ZELDA, action), -lag)
                raw = query.get_raw_framedata_csv(19, motion, frame_start=11 + lag, frame_end=12 + lag,
                                                  attack_state="attacking")
                self.assertEqual([r["frame"] for r in raw.rows], [str(12 + lag)])

    def test_zelda_reappearance_movement_is_not_a_fighter_hit(self):
        travel = query.get_framedata(19, 353)
        self.assertEqual((travel.segments[0].start_frame, travel.segments[-1].end_frame), (35, 54))
        result = query.get_framedata(19, 354)
        self.assertEqual((result.segments[0].start_frame, result.segments[-1].end_frame), (1, 61))
        self.assertEqual(result.resolved_actions[0].first_hitbox_frame, -1)
        self.assertFalse(any(h.active for s in result.segments for h in s.hitboxes))
        self.assertEqual(result.phase_hitboxes, _action_hitboxes(melee.Character.ZELDA, melee.Action(354)))
        self.assertEqual(result.phase_hitboxes[0].phases[0].start_frame, 1)
        raw = query.get_raw_framedata_csv(19, 354, frame_end=2)
        self.assertEqual([r["frame"] for r in raw.rows], ["2"])
        self.assertEqual(result.segments[0].locomotion_y, float(raw.rows[0]["locomotion_y"]))

    def test_roll_prediction_does_not_extend_a_short_bounce_or_create_wait_rows(self):
        data = melee.FrameData()
        fighter = melee.Character.SAMUS
        bounce = melee.Action.TECH_MISS_DOWN
        wait = melee.Action.LYING_GROUND_DOWN
        player = melee.PlayerState(character=fighter, action=bounce, action_frame=26)
        player.position.x = np.float32(-12.5)
        frames = data.framedata[fighter]
        self.assertEqual(set(frames[bounce]), set(range(1, 26)))
        self.assertNotIn(wait, frames)
        for action, last in ((bounce, 25), (wait, -1)):
            player.action = action
            for _ in range(2):
                self.assertEqual(data.roll_end_position(player, melee.Stage.FINAL_DESTINATION), -12.5)
                self.assertEqual(data.last_roll_frame(fighter, action), last)
                self.assertEqual(data.frame_count(fighter, action), last)
                self.assertFalse(data.is_attack(fighter, action))
                self.assertEqual(data.first_hitbox_frame(fighter, action), -1)
                self.assertEqual(data.last_hitbox_frame(fighter, action), -1)
                self.assertEqual(data.iasa(fighter, action), -1)
        self.assertNotIn(26, frames[bounce])
        self.assertNotIn(wait, frames)
        player.action, player.action_frame, player.facing = melee.Action.ROLL_FORWARD, 1, True
        self.assertAlmostEqual(float(data.roll_end_position(player, melee.Stage.FINAL_DESTINATION)), 25.30623, places=4)

    def test_predictions_do_not_fill_missing_samples(self):
        from melee._frame_origins import CSV_FRAME_OFFSETS

        data = melee.FrameData()
        attacker, defender = melee.PlayerState(), melee.PlayerState()
        attacker.action_frame = 0
        attacker.on_ground = defender.on_ground = True
        defender.character = melee.Character.FOX
        for character, action in CSV_FRAME_OFFSETS:
            with self.subTest(character=character, action=action):
                attacker.character, attacker.action = character, action
                frames = data.framedata[character][action]
                before = set(frames)
                self.assertEqual({1, 2} <= before, (character.value, action.value) in ((19, 342), (19, 354)))
                for _ in range(2):
                    data.range_forward(character, action, 0)
                    data.range_backward(character, action, 0)
                    data.in_range(attacker, defender, melee.Stage.FINAL_DESTINATION)
                    self.assertEqual(set(frames), before)
                    self.assertTrue(all("projectile" in row for row in frames.values()))

    def test_public_projection_does_not_shift_other_frame_origins(self):
        # Peach jab 2 is also flagged zeroindex in Console, but its catalog
        # already includes an extractor offset. Yoshi has no Console shift.
        for character, action, starts in ((9, 45, {3}), (14, 65, {3, 7}), (11, 66, {19})):
            with self.subTest(character=character, action=action):
                groups = get_hitbox_phases(character, action)
                self.assertEqual({p.start_frame for g in groups for p in g.phases}, starts)
                self.assertEqual(groups, _action_hitboxes(melee.Character(character), melee.Action(action)))

    def test_public_catalog_projection_changes_only_reviewed_frame_keys(self):
        catalog = json.loads(files("melee").joinpath("hitbox_catalog.json").read_text())
        with files("melee").joinpath("hitbox_phase_labels.csv").open("r", encoding="utf-8") as source:
            labels = {
                tuple(map(int, row[1:10])): tuple(row[10:]) for row in list(csv.reader(source))[1:]
            }
        self.assertEqual(len(labels), 620)
        self.assertEqual(len(catalog["actions"]), 790)
        for key, groups in catalog["actions"].items():
            character_id, action_id = map(int, key.split(":"))
            character, action = melee.Character(character_id), melee.Action(action_id)
            shift = _expected_public_shift(character_id, action_id)
            with self.subTest(character=character, action=action):
                result = select_hitbox_phases(character, action)
                for group, raw in zip(result, groups, strict=True):
                    self.assertEqual((group.action_id, group.hitbox_id, group.bone_id),
                                     (action_id, raw["hitbox_id"], raw["bone_id"]))
                    for phase, original in zip(group.phases, raw["phases"], strict=True):
                        start, end = original["start_frame"], original["end_frame"]
                        self.assertEqual(phase.phase_id, original["phase_id"])
                        self.assertEqual((phase.start_frame, phase.end_frame), (start + shift, end + shift))
                        self.assertEqual(
                            [(pose.frame - shift, pose.x, pose.y, pose.z, pose.radius) for pose in phase.frames],
                            [tuple(pose) for pose in original["frames"]],
                        )
                        combat = original["combat"]
                        for field in dataclasses.fields(phase.combat):
                            self.assertEqual(getattr(phase.combat, field.name), combat[field.name])
                        signature = (
                            character_id, action_id, raw["hitbox_id"], raw["bone_id"], start, end,
                            combat["damage"], combat["angle"], combat["element"],
                        )
                        self.assertEqual((phase.spot, phase.label), labels.pop(signature, (None, None)))
        self.assertFalse(labels)

    def test_packaged_csv_projection_preserves_all_observed_rows(self):
        frame_data = melee.FrameData()
        expected = {}
        duplicates = changed = 0
        with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                character_id, action_id, source_frame = (int(row.pop(key)) for key in ("character", "action", "frame"))
                character, action = melee.Character(character_id), melee.Action(action_id)
                frame = _expected_csv_key(character_id, action_id, source_frame)
                values = {
                    key: value == "True" if value in ("True", "False") else float(value) for key, value in row.items()
                }
                frames = expected.setdefault((character, action), {})
                if frame in frames:
                    duplicates += 1
                    changed += frames[frame] != values
                frames[frame] = values
        self.assertEqual((len(expected), duplicates, changed), (1592, 49, 6))
        actual = frame_data.framedata
        self.assertEqual({(c, a) for c, actions in actual.items() for a in actions}, set(expected))
        for (character, action), frames in expected.items():
            with self.subTest(character=character, action=action):
                self.assertEqual(actual[character][action], frames)

    def test_exact_phase_ranges_exclude_the_current_key_at_every_boundary(self):
        data = melee.FrameData()
        checked = 0
        for key, groups in _catalog()["actions"].items():
            fighter, motion = map(int, key.split(":"))
            character, action = melee.Character(fighter), melee.Action(motion)
            shift = _expected_public_shift(fighter, motion)
            for group in groups:
                for phase in group["phases"]:
                    phase_id = phase["phase_id"]
                    first = phase["start_frame"] + shift
                    last = phase["end_frame"] + shift
                    with self.subTest(key=key, phase=phase_id):
                        (selected,) = select_hitbox_phases(character, action, phase_id=phase_id)
                        (match,) = selected.phases
                        self.assertEqual((selected.hitbox_id, match.phase_id), (group["hitbox_id"], phase_id))
                        for current in (first - 1, first, last - 1, last, last + 1):
                            future = [(x, r) for t, x, _, _, r in phase["frames"] if t + shift > current]
                            for direction, query_range in ((1, data.range_forward), (-1, data.range_backward)):
                                expected = max([0.0, *(r + direction * x for x, r in future)])
                                self.assertEqual(query_range(character, action, current, phase_id=phase_id), expected)
                    checked += 1
        self.assertEqual(checked, 3916)

    def test_every_segment_preserves_csv_slot_geometry_and_missing_keys(self):
        expected = {}
        with files("melee").joinpath("framedata.csv").open(encoding="utf-8") as source:
            for row in csv.DictReader(source):
                fighter, motion, raw = (int(row[name]) for name in ("character", "action", "frame"))
                frame = _expected_csv_key(fighter, motion, raw)
                frames = expected.setdefault((fighter, motion), {})
                if frame < 1:
                    self.assertEqual((fighter, motion, raw), (14, 342, -1))
                    continue
                frames[frame] = tuple(
                    (
                        i,
                        row[f"hitbox_{i}_status"] == "True",
                        *(float(row[f"hitbox_{i}_{k}"]) for k in ("size", "x", "y")),
                    )
                    for i in range(1, 5)
                )
        self.assertEqual(len(expected), 1592)
        for (fighter, motion), frames in expected.items():
            with self.subTest(fighter=fighter, motion=motion):
                segments = query._action_segments(melee.Character(fighter), melee.Action(motion))
                actual = {}
                for segment in segments:
                    slots = tuple((h.index, h.active, h.size, h.x, h.y) for h in segment.hitboxes)
                    for frame in range(segment.start_frame, segment.end_frame + 1):
                        self.assertNotIn(frame, actual)
                        actual[frame] = slots
                self.assertEqual(actual, frames)

    def test_public_activity_and_adjacent_inactive_samples(self):
        cases = {
            (1, 44): [(2, 3)], (1, 45): [(3, 4)], (22, 45): [(3, 4)],
            (2, 45): [(5, 7)], (2, 46): [(6, 9), (10, 12)],
            (18, 212): [(7, 8)], (18, 214): [(10, 11)], (3, 212): [(8, 9)], (3, 214): [(10, 11)],
            (18, 45): [(5, 9)], (9, 45): [(3, 4)], (14, 65): [(3, 6), (7, 33)],
            (10, 66): [(19, 22)], (11, 66): [(19, 22)], (6, 356): [(8, 41)],
            (4, 65): [(10, 17), (18, 29), (30, 34)], (2, 68): [(6, 10), (11, 13)],
            (2, 350): [(4, 8)], (25, 350): [(4, 8)],
            (3, 384): [(6, 7), (17, 18)], (17, 264): [(46, 46)],
        }
        for fighter in (18, 26):
            third_down = [(15, 18)] if fighter == 18 else [(n, n) for n in (16, 18, 20, 22)]
            for opener in (349, 358):
                for branch, windows in enumerate((
                    [(6, 8)], [(12, 15)], [(14, 16)], [(13, 17)], [(11, 14)], third_down,
                    [(20, 25)], [(23, 26)], [(13, 15), (19, 21), (25, 27), (31, 33), (37, 38)],
                )):
                    cases[fighter, opener + branch] = windows
        data = melee.FrameData()
        stream = CounterStream()
        for (fighter, action), windows in cases.items():
            with self.subTest(fighter=fighter, action=action):
                result = query.get_framedata(fighter, action)
                expected = {f for start, end in windows for f in range(start, end + 1)}
                observed = {
                    f: any(slot.active for slot in segment.hitboxes)
                    for segment in result.segments for f in range(segment.start_frame, segment.end_frame + 1)
                }
                self.assertEqual({f for f, active in observed.items() if active}, expected)
                self.assertEqual(min(observed), _expected_csv_key(fighter, action, 1))
                groups = result.phase_hitboxes
                self.assertEqual({p.frame for g in groups for phase in g.phases for p in phase.frames}, expected)
                if fighter in (2, 25) and action == 350:
                    self.assertEqual([(g.hitbox_id, p.combat.damage) for g in groups for p in g.phases],
                                     [(0, 7 if fighter == 2 else 17)])
                if (fighter, action) in ((14, 65), (4, 65), (2, 68), (2, 46)):
                    self.assertEqual({(p.start_frame, p.end_frame) for g in groups for p in g.phases}, set(windows))
                zero_start = (fighter, action) == (9, 45) or _expected_public_shift(fighter, action) == 1
                check_through = max(expected) + 1
                if (fighter, action) == (2, 46):
                    self.assertEqual(max(observed), 12)
                    check_through = 12
                for frame in range(min(expected) - 1, check_through + 1):
                    player = stream.step(fighter, action, frame - int(zero_start))
                    self.assertEqual(player.action_frame, frame)
                    if frame == 2 and min(observed) == 1 and _expected_csv_key(fighter, action, 2) == 3:
                        self.assertNotIn(frame, observed)
                    else:
                        self.assertEqual(observed[frame], frame in expected)
                self.check_boundary_predictions(data, melee.Character(fighter), melee.Action(action), groups)
                if (fighter, action) == (2, 46):
                    self.assertNotIn(13, data.framedata[melee.Character(fighter)][melee.Action(action)])

    def test_normal_windows_against_entry_and_script_clocks(self):
        path = Path(__file__).with_name("test_artifacts") / "normal_windows.csv"
        with path.open(newline="") as source:
            rows = list(csv.DictReader(source))
        pairs = {(int(r["fighter"]), int(r["action"])) for r in rows}
        self.assertEqual(len(rows), 581)
        self.assertEqual(len(pairs), len(rows))
        self.assertNotIn((18, 256), pairs)
        self.assertNotIn((26, 69), pairs)
        stream = CounterStream()
        data = melee.FrameData()
        for row in rows:
            fighter, action = int(row["fighter"]), int(row["action"])
            with self.subTest(fighter=fighter, action=action):
                windows = [tuple(map(int, interval.split("-"))) for interval in row["public_active"].split()]
                expected = {frame for start, end in windows for frame in range(start, end + 1)}
                first_raw = int(row["first_raw"])
                character, move = melee.Character(fighter), melee.Action(action)
                for frame in range(1, max(expected) + 2):
                    player = stream.step(fighter, action, first_raw + frame - 1)
                    self.assertEqual(player.action_frame, frame)

                result = query.get_framedata(fighter, action)
                summary, = result.resolved_actions
                yoyo = fighter == 8 and action in (342, 345)
                if yoyo:
                    self.assertEqual([s.start_frame for s in result.segments if s.projectile], [2])
                    self.assertEqual(min(expected), 12)
                self.assertEqual(summary.first_hitbox_frame, 2 if yoyo else min(expected))
                self.assertEqual(summary.last_hitbox_frame, max(expected))
                recorded = {
                    frame: {i for i, slot in enumerate(segment.hitboxes) if slot.active}
                    for segment in result.segments
                    for frame in range(segment.start_frame, segment.end_frame + 1)
                }
                self.assertEqual({frame for frame, active in recorded.items() if active}, expected)
                first = _expected_csv_key(fighter, action, 1)
                self.assertEqual(min(recorded), first)
                missing_second = first == 1 and first_raw == 0 and row["extractor_offset"] == "0"
                self.assertEqual(2 not in recorded, missing_second)
                self.assertEqual(
                    {
                        (pose.frame, group.hitbox_id)
                        for group in result.phase_hitboxes
                        for phase in group.phases
                        for pose in phase.frames
                    },
                    {(frame, slot) for frame, slots in recorded.items() for slot in slots},
                )
                samples = data.framedata[character][move]
                self.assertEqual(recorded.keys(), samples.keys())
                for start, end in windows:
                    if start == 3 and missing_second:
                        self.assertFalse(recorded[1])
                    else:
                        self.assertFalse(recorded[start - 1])
                    if (fighter, action) in ((2, 46), (6, 65), (24, 56)) and end == max(expected):
                        self.assertNotIn(end + 1, recorded)
                    else:
                        self.assertFalse(recorded[end + 1])
                self.check_boundary_predictions(data, character, move, result.phase_hitboxes)
                self.assertEqual(recorded.keys(), samples.keys())

    def check_boundary_predictions(self, data, character, action, groups):
        attacker, defender = melee.PlayerState(), melee.PlayerState()
        attacker.character, attacker.action = character, action
        attacker.on_ground = attacker.facing = True
        defender.character = melee.Character.FOX
        defender_size = data.characterdata[defender.character]["size"]
        stage = melee.Stage.FINAL_DESTINATION
        for group in groups:
            for phase in group.phases:
                defender.on_ground = phase.combat.hits_grounded
                for sample in (phase.frames[0], phase.frames[-1]):
                    row = data.framedata[character][action].get(sample.frame)
                    if (character.value, action.value, sample.frame) == (4, 48, 2):
                        self.assertIsNone(row)
                        attacker.action_frame = 1
                        defender.position.x = np.float32(sample.x)
                        defender.position.y = np.float32(sample.y - defender_size)
                        self.assertEqual(data.in_range(attacker, defender, stage, phase_id=phase.phase_id), 3)
                        continue
                    self.assertIsNotNone(row)
                    attacker.action_frame = sample.frame - 1
                    defender.position.x = row["locomotion_x"] + sample.x
                    defender.position.y = row["locomotion_y"] + sample.y - defender_size
                    contact = data.in_range(attacker, defender, stage, phase_id=phase.phase_id)
                    self.assertEqual(contact, sample.frame)
                attacker.action_frame = phase.end_frame
                self.assertEqual(data.in_range(attacker, defender, stage, phase_id=phase.phase_id), 0)

    def test_game_watch_fresh_special_boundary_predictions(self):
        data = melee.FrameData()
        for motion in range(353, 375):
            with self.subTest(motion=motion):
                self.check_boundary_predictions(
                    data, melee.Character.GAMEANDWATCH, melee.Action(motion), get_hitbox_phases(24, motion)
                )

    def test_landing_entry_keeps_sparse_samples_separate_from_static_slots(self):
        stream = CounterStream()
        for fighter, action, second_key, csv_end, phase_end in (
            (4, 74, 3, 1, 2), (12, 72, 2, 1, 1), (12, 74, 2, 2, 1), (24, 351, 3, 1, 1),
        ):
            with self.subTest(fighter=fighter, action=action):
                player = stream.step(fighter, action, 0)
                self.assertEqual(player.action_frame, 1)
                result = query.get_framedata(fighter, action)
                recorded = {
                    key: any(slot.active for slot in s.hitboxes)
                    for s in result.segments for key in range(s.start_frame, s.end_frame + 1)
                }
                self.assertEqual(sorted(recorded)[:2], [1, second_key])
                self.assertEqual({key for key, active in recorded.items() if active}, set(range(1, csv_end + 1)))
                self.assertFalse(any(s.projectile for s in result.segments))
                self.assertEqual(
                    {p.frame for group in result.phase_hitboxes for phase in group.phases for p in phase.frames},
                    set(range(1, phase_end + 1)),
                )

    def test_rapid_jab_boundary_predictions_use_public_loop_keys(self):
        data = melee.FrameData()
        stream = CounterStream()
        for fighter, period in ((1, 36), (2, 40), (4, 20), (7, 36), (22, 36)):
            with self.subTest(fighter=fighter):
                char, action = melee.Character(fighter), melee.Action.LOOPING_ATTACK_MIDDLE
                for counter in range(period + 1):
                    player = stream.step(fighter, action.value, counter % period)
                    self.assertEqual(player.action_frame, counter % period + 1)
                self.check_boundary_predictions(data, char, action, get_hitbox_phases(fighter, 48))

    def test_historical_yoshi_shield_sentinel_is_not_a_public_frame(self):
        raw = query.get_raw_framedata_csv("yoshi", 342)
        self.assertEqual([row["frame"] for row in raw.rows], ["-1"])
        parsed = query.get_framedata("yoshi", 342)
        self.assertEqual(parsed.segments, ())
        self.assertEqual(parsed.resolved_actions[0].hitbox_active_ranges, ())
        self.assertEqual(parsed.resolved_actions[0].total_frames, -1)

    def test_grounded_spin_attack_preserves_relative_wait_and_persistent_hit(self):
        groups = get_hitbox_phases("link", 356)
        self.assertEqual(
            {
                group.hitbox_id: [
                    (phase.start_frame, phase.end_frame, phase.combat.damage) for phase in group.phases
                ]
                for group in groups
            },
            {0: [(8, 13, 15), (14, 41, 5)], 1: [(8, 13, 15), (14, 41, 5)],
             2: [(8, 13, 15), (14, 41, 5)], 3: [(8, 41, 15)]},
        )

    def test_multi_action_segments_retain_action_id(self):
        result = query.get_framedata("fox", "side-special")
        self.assertEqual({s.action_id for s in result.segments}, {a.action_id for a in result.resolved_actions})

    def test_gaps_never_generate_unobserved_segments_or_active_ranges(self):
        data = query._frame_data()
        for char, action in [
            (melee.Character.SAMUS, melee.Action(355)),
            (melee.Character.GAMEANDWATCH, melee.Action(351)),
        ]:
            observed = set(data.framedata[char][action])
            for segment in query._action_segments(char, action):
                self.assertLessEqual(set(range(segment.start_frame, segment.end_frame + 1)), observed)
            for active in query._hitbox_active_ranges(char, action):
                self.assertLessEqual(set(range(active.start_frame, active.end_frame + 1)), observed)

    def test_truncation_requires_one_more_matching_row(self):
        for limit, truncated in [(2, True), (3, False), (4, False)]:
            result = query.get_raw_framedata_csv("fox", 347, frame_start=1, frame_end=3, max_rows=limit)
            self.assertEqual(result.truncated, truncated)
            self.assertEqual(result.row_count, min(limit, 3))

    def test_selected_prediction_and_facing(self):
        data = melee.FrameData()
        attacker, defender = melee.PlayerState(), melee.PlayerState()
        attacker.character = melee.Character.CPTFALCON
        attacker.action = melee.Action.FAIR
        attacker.action_frame = 13
        attacker.on_ground = True
        defender.character = melee.Character.FOX
        defender.on_ground = True
        frame = get_sweetspots("captain_falcon", "FAIR")[0].phases[0].frames[0]
        defender.position.x = np.float32(frame.x)
        defender.position.y = frame.y - data.characterdata[defender.character]["size"]
        self.assertEqual(data.in_range_sweetspot(attacker, defender, melee.Stage.FINAL_DESTINATION), 14)
        attacker.action_frame = 16
        self.assertEqual(data.in_range_sweetspot(attacker, defender, melee.Stage.FINAL_DESTINATION), 0)
        self.assertGreater(data.in_range_sourspot(attacker, defender, melee.Stage.FINAL_DESTINATION), 16)
        attacker.action_frame = 13
        attacker.facing = False
        defender.position.x = np.float32(-frame.x)
        self.assertEqual(data.in_range(attacker, defender, melee.Stage.FINAL_DESTINATION, phase_id="0:7:1"), 14)

    def test_inactive_slot_cannot_hit(self):
        data = melee.FrameData()
        attacker, defender = melee.PlayerState(), melee.PlayerState()
        attacker.character = defender.character = melee.Character.FOX
        attacker.action = melee.Action.FAIR
        attacker.on_ground = True
        defender.position.y = -data.characterdata[defender.character]["size"]
        frame = {"locomotion_x": 0, "locomotion_y": 0}
        for slot in range(1, 5):
            frame.update(
                {
                    f"hitbox_{slot}_status": slot == 1,
                    f"hitbox_{slot}_size": 1,
                    f"hitbox_{slot}_x": 100 if slot == 1 else 0,
                    f"hitbox_{slot}_y": 0,
                }
            )
        with (
            patch.object(data, "last_hitbox_frame", return_value=1),
            patch.object(data, "_getframe", return_value=frame),
        ):
            self.assertEqual(data.in_range(attacker, defender, melee.Stage.FINAL_DESTINATION), 0)


if __name__ == "__main__":
    unittest.main()
