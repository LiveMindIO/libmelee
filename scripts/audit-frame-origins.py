"""Inventory source frame keys and optional replay counter witnesses.

Source agreement is not proof of public timing. This script does not infer
offsets, certify coverage, or modify a catalog, CSV, replay or disc.
"""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from importlib.resources import files
from pathlib import Path

from melee import Console


def describe_replay(path, catalog_ids, origins):
    zero_frames = defaultdict(list)
    negative_frames = defaultdict(list)
    console = Console(is_dolphin=False, allow_old_version=True, path=str(path))
    if not console.connect():
        raise ValueError(f"could not read replay {path.name}")
    try:
        while (state := console.step()) is not None:
            for player in state.players.values():
                for fighter in (player, player.nana):
                    if fighter is None or fighter.action_frame > 0:
                        continue
                    key = f"{fighter.character.value}:{fighter.action.value}"
                    samples = zero_frames if fighter.action_frame == 0 else negative_frames
                    samples[key].append(int(state.frame))
    finally:
        console.stop()
    return {
        "name": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "zero_frames_by_context": dict(zero_frames),
        "negative_samples_by_context": {key: len(samples) for key, samples in negative_frames.items()},
        "zero_contexts_without_origin_entry": sorted(zero_frames.keys() - origins.keys()),
        "nonpositive_contexts_with_catalog_phases": sorted(catalog_ids & (zero_frames.keys() | negative_frames.keys())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="append", type=Path, default=[])
    args = parser.parse_args()
    resource = files("melee")
    origins = {}
    with resource.joinpath("actiondata.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            key = f"{row['character']}:{row['action']}"
            origin = row["zeroindex"]
            if origin not in ("True", "False") or origins.setdefault(key, origin) != origin:
                raise ValueError(f"invalid or ambiguous Console origin: {key}")

    csv_frames = defaultdict(set)
    csv_active = defaultdict(set)
    with resource.joinpath("framedata.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            key = f"{row['character']}:{row['action']}"
            frame = int(row["frame"])
            csv_frames[key].add(frame)
            if any(row[f"hitbox_{slot}_status"] == "True" for slot in range(1, 5)):
                csv_active[key].add(frame)

    catalog = json.loads(resource.joinpath("hitbox_catalog.json").read_text())
    catalog_contexts = defaultdict(list)
    for key, groups in catalog["actions"].items():
        phase_frames = {pose[0] for group in groups for phase in group["phases"] for pose in phase["frames"]}
        agreement = "same" if csv_active.get(key, set()) == phase_frames else "different"
        catalog_contexts[f"{origins.get(key, 'missing')},active_keys_{agreement}"].append(key)
    print(json.dumps({
        "catalog_contexts_by_console_flag_and_source_key_agreement": {
            name: {"count": len(keys), "contexts": sorted(keys)}
            for name, keys in catalog_contexts.items()
        },
        "catalog_explicit_extraction_failures": sorted(catalog["unavailable"]),
        "csv_context_count": len(csv_frames),
        "csv_contexts_without_origin_entry": sorted(csv_frames.keys() - origins.keys()),
        "nonpositive_csv_keys": {key: sorted(frame for frame in frames if frame < 1)
                                 for key, frames in csv_frames.items() if min(frames) < 1},
        "replays": [describe_replay(path, set(catalog["actions"]), origins) for path in args.replay],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
