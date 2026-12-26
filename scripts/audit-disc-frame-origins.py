"""Emit timing metadata using the catalog's pinned extractor, not the installed runtime."""

import argparse
import csv
import hashlib
import json
import subprocess
from dataclasses import asdict
from pathlib import Path

from melee.disc_framedata import DiscFrameData

import melee
from melee.enums import Action, Character
from melee.framedata import FrameData

EXTRACTOR = "d255abefd162cfb63aabe875fb99aec4b62726ef"


def describe(disc, facade, fighter, action):
    record = disc.action_for_state(fighter, action)
    if record is None:
        return None
    timeline = record.timeline
    offset = facade._disc_hitbox_frame_offset(fighter, action)
    eligible = [
        frame.local_frame
        for frame in timeline.frames
        if any(
            box.fighter_interaction
            and not box.bugged_only_hit_grabbed_fighter_flag
            and not box.requires_thrown_hitbox_owner
            for box in frame.active_hitboxes
        )
    ]
    return {
        "dat_action_index": record.dat_action_index,
        "extractor_hitbox_offset": offset,
        "local_active_before_pose_check": eligible,
        "script_iasa": timeline.iasa_frame,
        "animation_loop": record.animation_loops,
        "animation_timer": timeline.animation_timer_encountered,
        "script_loop": timeline.script_loop_encountered,
        "frame_guard": timeline.frame_guard_encountered,
        "events": [
            [
                event.local_frame,
                event.animation_time,
                event.change.value,
                event.hitbox_id,
                event.command.dat_offset,
                event.hitbox.damage if event.hitbox is not None else event.raw_value,
            ]
            for event in timeline.hitbox_events
        ],
        "waits": [
            [
                item.local_frame,
                item.command.dat_offset,
                "relative" if item.command.opcode == 1 else "absolute",
                item.command.parameter("frame"),
            ]
            for item in timeline.commands
            if item.command.opcode in (1, 2)
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    checkout = Path(melee.__file__).resolve().parents[1]
    git = ["git", "-C", str(checkout)]
    if subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != EXTRACTOR or subprocess.check_output(
        [*git, "status", "--porcelain"]
    ):
        raise ValueError("use a clean d255abe extractor checkout on PYTHONPATH")
    disc = DiscFrameData(args.iso)
    facade = FrameData(iso_path=args.iso, _warn_deprecated=False)
    with args.csv.open(newline="") as source:
        pairs = {(int(r["character"]), int(r["action"])) for r in csv.DictReader(source)}
    build = asdict(disc.build)
    build.pop("iso_path")
    report = {
        "extractor_commit": EXTRACTOR,
        "csv_sha256": hashlib.sha256(args.csv.read_bytes()).hexdigest(),
        "build": build,
        "contexts": {f"{c}:{a}": describe(disc, facade, Character(c), Action(a)) for c, a in sorted(pairs)},
    }
    print(json.dumps(report, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
