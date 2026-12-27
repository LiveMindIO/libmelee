"""Inventory source frame keys and optional replay counter witnesses.

Source agreement is not proof of public timing. This script does not infer
offsets, certify coverage, or modify a catalog, CSV, replay or disc.
"""

import argparse
import csv
import hashlib
import json
import struct
from collections import defaultdict
from importlib.resources import files
from pathlib import Path

from melee import Action, Character, Console
from melee._frame_origins import (
    CSV_FRAME_OFFSETS,
    PACKAGED_FRAME_OFFSETS,
    POST_FRAME_ONE_STARTS,
    POST_FRAME_ZERO_STARTS,
    csv_public_frame,
)
from melee.slippstream import EventType
from melee.slpfilestreamer import SLPFileStreamer


def raw_witnesses(path):
    """Read packet order separately from Console's accepted snapshots, before integer conversion."""
    stream = SLPFileStreamer(str(path))
    stream.connect()
    previous = {}
    witnesses = defaultdict(list)
    try:
        while event := stream.dispatch():
            packet = event["payload"]
            if not packet or packet[0] != EventType.POST_FRAME.value:
                continue
            frame, port, follower, fighter, action = struct.unpack_from(">iBBBH", packet, 1)
            (counter,) = struct.unpack_from(">f", packet, 0x22)
            key = f"{fighter}:{action}"
            last = previous.get((port, follower))
            previous[port, follower] = (frame, key, counter)
            if last is None or last[0] != frame - 1:
                continue
            if key != last[1] or (counter == 0 and last[2] > 0):
                witnesses[key].append(
                    {
                        "frame": frame,
                        "port": port + 1,
                        "follower": bool(follower),
                        "previous_context": last[1],
                        "previous_counter": last[2],
                        "raw_counter": counter,
                    }
                )
    finally:
        stream.shutdown()
    return witnesses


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
        "raw_context_changes_and_returns_to_zero": raw_witnesses(path),
        "zero_frames_by_context": dict(zero_frames),
        "negative_samples_by_context": {key: len(samples) for key, samples in negative_frames.items()},
        "zero_contexts_without_origin_entry": sorted(zero_frames.keys() - origins.keys()),
        "nonpositive_contexts_with_catalog_phases": sorted(catalog_ids & (zero_frames.keys() | negative_frames.keys())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="append", type=Path, default=[])
    parser.add_argument("--disc-report", type=Path, help="Optional output of audit-disc-frame-origins.py")
    args = parser.parse_args()
    resource = files("melee")
    origins = {}
    with resource.joinpath("actiondata.csv").open("r", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            key = f"{row['character']}:{row['action']}"
            origin = row["zeroindex"]
            if origin not in ("True", "False") or origins.setdefault(key, origin) != origin:
                raise ValueError(f"invalid or ambiguous Console origin: {key}")

    csv_frames = defaultdict(set)
    csv_active = defaultdict(set)
    csv_iasa = defaultdict(set)
    with resource.joinpath("framedata.csv").open("r", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            key = f"{row['character']}:{row['action']}"
            frame = int(row["frame"])
            csv_frames[key].add(frame)
            # Duplicate keys in the historical CSV use the final observation in FrameData.
            csv_iasa[key].discard(frame)
            csv_active[key].discard(frame)
            if row["iasa"] == "True":
                csv_iasa[key].add(frame)
            if any(row[f"hitbox_{slot}_status"] == "True" for slot in range(1, 5)):
                csv_active[key].add(frame)

    catalog = json.loads(resource.joinpath("hitbox_catalog.json").read_text())
    if hashlib.sha256(resource.joinpath("framedata.csv").read_bytes()).hexdigest() != catalog["csv_sha256"]:
        raise ValueError("historical CSV differs from the catalog input")
    offsets = {f"{c.value}:{a.value}": shift for (c, a), shift in PACKAGED_FRAME_OFFSETS.items()}
    csv_offsets = {f"{c.value}:{a.value}": shift for (c, a), shift in CSV_FRAME_OFFSETS.items()}
    disc = {}
    if args.disc_report:
        report = json.loads(args.disc_report.read_text())
        if (
            report["extractor_commit"] != catalog["extractor_commit"]
            or report["csv_sha256"] != catalog["csv_sha256"]
            or report["build"] != catalog["build"]
            or report["contexts"].keys() != csv_frames.keys()
        ):
            raise ValueError("disc report does not match the packaged catalog or CSV contexts")
        disc = report["contexts"]
    catalog_contexts = defaultdict(list)
    table = {}
    for key, frames in csv_frames.items():
        groups = catalog["actions"].get(key, [])
        phase_frames = {pose[0] for group in groups for phase in group["phases"] for pose in phase["frames"]}
        record = disc.get(key)
        if disc and key not in catalog["unavailable"]:
            extracted = set()
            if record is not None:
                offset = record["extractor_hitbox_offset"]
                extracted = {f + offset for f in record["local_active_before_pose_check"] if f + offset >= 1}
            if extracted != phase_frames:
                raise ValueError(f"{key}: script activity does not reproduce the catalog")
        if groups:
            agreement = "same" if csv_active[key] == phase_frames else "different"
            catalog_contexts[f"{origins.get(key, 'missing')},active_keys_{agreement}"].append(key)
        shift = offsets.get(key, 0)
        csv_shift = csv_offsets.get(key, 0)
        fighter, motion = map(int, key.split(":"))
        parsed = {f: csv_public_frame(Character(fighter), Action(motion), f) for f in frames}
        exceptions = {str(f): public for f, public in parsed.items() if public != f + csv_shift}
        if len(set(parsed.values())) != len(frames):
            raise ValueError(f"{key}: public projection lost a recorded key")
        table[key] = {
            "console_zeroindex": origins[key] == "True" if key in origins else None,
            "csv_key_bounds": [min(frames), max(frames)],
            "csv_active": sorted(csv_active[key]),
            "csv_first_iasa_flag": min(csv_iasa[key], default=None),
            "catalog_active": sorted(phase_frames),
            "extraction_failure": catalog["unavailable"].get(key),
            "packaged_shift": shift,
            **({"csv_only_shift": csv_shift} if csv_shift != shift else {}),
            **({"csv_key_overrides": exceptions} if exceptions else {}),
            "parsed_csv_active": sorted(parsed[f] for f in csv_active[key]),
            "parsed_first_positive_key": min((f for f in parsed.values() if f > 0), default=None),
            "public_catalog_active": sorted(f + shift for f in phase_frames),
            "disc": disc.get(key),
        }
    print(
        json.dumps(
            {
                "contexts": table,
                "console_supplements": sorted(
                    f"{c.value}:{a}" for c, actions in POST_FRAME_ZERO_STARTS for a in actions
                ),
                "console_removed_increments": sorted(f"{c.value}:{a.value}" for c, a in POST_FRAME_ONE_STARTS),
                "catalog_contexts_by_console_flag_and_source_key_agreement": {
                    name: {"count": len(keys), "contexts": sorted(keys)} for name, keys in catalog_contexts.items()
                },
                "catalog_explicit_extraction_failures": sorted(catalog["unavailable"]),
                "csv_context_count": len(csv_frames),
                "csv_contexts_without_origin_entry": sorted(csv_frames.keys() - origins.keys()),
                "nonpositive_csv_keys": {
                    key: sorted(frame for frame in frames if frame < 1)
                    for key, frames in csv_frames.items()
                    if min(frames) < 1
                },
                "replays": [describe_replay(path, set(catalog["actions"]), origins) for path in args.replay],
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
