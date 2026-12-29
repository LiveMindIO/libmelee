"""Recount offline next-key probes. This is not a count of verified live paths."""

import argparse
import csv
import json
import unittest
from collections import Counter, defaultdict
from importlib.resources import files
from unittest.mock import patch

from melee import Action, Character, FrameData, PlayerState, Stage
from melee.bot.hitbox_phases import select_hitbox_phases

# Include only reviewed prediction cases, not unrelated selector or discrepancy controls.
PROBES = (
    "test_hitbox_phases.HitboxPhaseTests.test_normal_windows_against_entry_and_script_clocks",
    "test_hitbox_phases.HitboxPhaseTests.test_public_activity_and_adjacent_inactive_samples",
    "test_hitbox_phases.HitboxPhaseTests.test_rapid_jab_boundary_predictions_use_public_loop_keys",
    "test_game_watch_clocks.GameWatchClockTests.test_first_fresh_rapid_jab_next_keys",
    "test_hitbox_phases.HitboxPhaseTests.test_game_watch_fresh_special_boundary_predictions",
    "test_plumber_clocks.PlumberClockTests.test_next_key_predictions_require_recorded_rows",
    "test_sword_special_clocks.SwordSpecialClockTests.test_selected_predictions_require_recorded_movement",
    "test_falcon_clocks.FalconClockTests.test_selected_next_keys_on_uninterrupted_paths",
    "test_dk_clocks.DonkeyKongClockTests.test_phase_replacements_and_selected_predictions",
    "test_luigi_clocks.LuigiClockTests.test_next_pose_predictions",
    "test_climber_clocks.ClimberClockTests.test_packaged_predictions_require_movement_at_the_selected_key",
    "test_space_animal_clocks.SpaceAnimalClockTests.test_selected_pulses_and_packaged_launch_predictions",
    "test_pikachu_witnesses.PikachuWitnessTests.test_prediction_uses_recorded_keys_only",
    "test_zelda_clocks.ZeldaClockTests.test_predictions_from_native_counters",
    "test_link_clocks.LinkClockTests.test_selected_next_keys_against_fixed_target",
    "test_samus_clocks.SamusClockTests.test_overlapping_target_distinguishes_adjacent_phases",
    "test_sing_clocks.SingClockTests.test_ground_only_next_key_predictions",
    "test_bowser_clocks.BowserClockTests.test_selected_next_keys",
    "test_special_witnesses.SpecialWitnessTests.test_cutter_descent_predictions",
    "test_ness_clocks.NessClockTests.test_selected_next_keys_with_recorded_movement",
    "test_peach_clocks.PeachClockTests.test_selected_next_keys",
    "test_yoshi_clocks.YoshiClockTests.test_selected_next_keys",
    "test_yoshi_clocks.YoshiClockTests.test_frozen_roll_lookup_is_synthetic",
    "test_special_witnesses.SpecialWitnessTests.test_stone_second_key_is_a_package_lookup_not_a_live_advance",
    "test_inhale_clocks.InhaleClockTests.test_selected_next_keys",
    "test_sheik_clocks.SheikClockTests.test_selected_next_keys",
    "test_puff_clocks.PuffClockTests.test_selected_next_keys",
    "test_mewtwo_clocks.MewtwoClockTests.test_confusion_next_keys_and_target_masks",
    "test_mewtwo_clocks.MewtwoClockTests.test_charge_next_keys_with_recorded_activity",
)

FROZEN = frozenset(("4:397", "12:354", "12:357", "14:357", "14:362"))


def positive_pairs() -> set[str]:
    observed: set[str] = set()
    predict = FrameData.in_range

    def record(data: FrameData, attacker: PlayerState, defender: PlayerState, stage: Stage, **selectors: object) -> int:
        start = attacker.action_frame
        hit = predict(data, attacker, defender, stage, **selectors)
        if selectors.get("phase_id") is not None and start >= 1 and hit == start + 1:
            observed.add(f"{attacker.character.value}:{attacker.action.value}")
        return hit

    suite = unittest.defaultTestLoader.loadTestsFromNames(PROBES)
    with patch.object(FrameData, "in_range", record):
        result = unittest.TextTestRunner().run(suite)
    if not result.wasSuccessful() or result.skipped:
        raise SystemExit("Cannot report coverage from failed or skipped probes")
    # Recruited Nana uses 359/360. Copied 343-346 recordings test package access only.
    return observed - {f"11:{motion}" for motion in range(343, 347)}


def unavailable_pairs(keys: set[str]) -> tuple[set[str], set[str]]:
    """A prediction from public 1 or later needs both movement and a pose at some key >= 2."""
    data = FrameData()
    entry_only: set[str] = set()
    no_movement: set[str] = set()
    for key in keys:
        fighter, motion = map(int, key.split(":"))
        character, action = Character(fighter), Action(motion)
        groups = select_hitbox_phases(character, action)
        if not groups:
            raise ValueError(f"No public phases for catalog action {key}")
        future = {f.frame for g in groups for p in g.phases for f in p.frames if f.frame > 1}
        if not future:
            entry_only.add(key)
        elif future.isdisjoint(data.framedata.get(character, {}).get(action, {})):
            no_movement.add(key)
    return entry_only, no_movement


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    catalog = json.loads(files("melee").joinpath("hitbox_catalog.json").read_text())["actions"]
    rows: Counter[str] = Counter()
    active: dict[str, set[int]] = defaultdict(set)
    with files("melee").joinpath("framedata.csv").open("r", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            key = f"{row['character']}:{row['action']}"
            rows[key] += 1
            frame = int(row["frame"])
            # Count all source rows, but only the last sample at a duplicate key survives parsing.
            if any(row[f"hitbox_{slot}_status"] == "True" for slot in range(1, 5)):
                active[key].add(frame)
            else:
                active[key].discard(frame)
    if not catalog.keys() <= rows.keys():
        raise SystemExit("Catalog context outside the packaged CSV")
    covered = positive_pairs()
    if not covered <= catalog.keys():
        raise SystemExit("Positive probe outside the catalog")
    remaining: dict[int, tuple[list[int], list[int]]] = {}
    missing = catalog.keys() - covered
    entry_only, no_movement = unavailable_pairs(set(catalog))
    if (entry_only | no_movement) & covered:
        raise SystemExit("Positive probe without a future public pose and movement row at the same key")
    phases = [phase for key in missing for group in catalog[key] for phase in group["phases"]]
    poses = sum(len(p["frames"]) for p in phases)
    recordings = sum(rows[key] for key in missing)
    empty = sum(not active[key] for key in missing)
    for key in missing:
        fighter, motion = map(int, key.split(":"))
        different, same = remaining.setdefault(fighter, ([], []))
        keys = {pose[0] for group in catalog[key] for phase in group["phases"] for pose in phase["frames"]}
        (same if active[key] == keys else different).append(motion)

    if FROZEN - covered:
        raise SystemExit("Missing frozen-counter control")
    print(
        f"Positive pairs: {len(covered)}/{len(catalog)} "
        f"(includes {len(FROZEN)} frozen clocks; partial coverage for DK and Game & Watch)"
    )
    print(f"Excluding frozen clocks: {len(covered - FROZEN)}")
    print(
        f"Remaining {len(missing)}: {len(phases)} phases, {poses} poses, "
        f"{recordings} rows, {empty} without active CSV slots"
    )
    for reason, pairs in (
        ("No pose after 1", entry_only),
        ("No movement at any future pose", no_movement),
        ("Shared future keys but not counted", missing - entry_only - no_movement),
    ):
        print(f"{reason} ({len(pairs)}): {', '.join(sorted(pairs))}")
    print("| Fighter | Different source keys | Same source keys |\n| ---: | --- | --- |")
    for fighter, columns in sorted(remaining.items()):
        values = [", ".join(map(str, sorted(column))) or "—" for column in columns]
        print(f"| {fighter} | {values[0]} | {values[1]} |")


if __name__ == "__main__":
    main()
