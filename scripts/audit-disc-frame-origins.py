"""Emit timing metadata using the catalog's pinned extractor, not the installed runtime."""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from dataclasses import asdict
from itertools import groupby
from pathlib import Path

from melee.disc_framedata import DiscFrameData

import melee
from melee.enums import Action, Character
from melee.framedata import FrameData

EXTRACTOR = "d255abefd162cfb63aabe875fb99aec4b62726ef"

FRESH_NORMAL_DAT = {
    4: {351: 52},
    6: {341: 295},
    8: {341: 62, 342: 66, 345: 67},
    9: {344: 68, 345: 69, 346: 70, 347: 71, 348: 72, 349: 298, 350: 299, 351: 300},
    20: {341: 295},
    24: {341: 46, 345: 59, 346: 62, 347: 68, 348: 70, 349: 71},
}


def normal_entry(fighter, action):
    """DAT index and first raw counter for the entry paths in normal-frame-origins.md."""
    if action in FRESH_NORMAL_DAT.get(fighter, {}):
        return FRESH_NORMAL_DAT[fighter][action], 1
    if action in (212, 214) and fighter not in (6, 13, 20):
        return (242 if action == 212 else 243), 0
    if action in (187, 195):
        return action, 1
    if action in (256, 257):
        return action - 35, 1
    if action in (44, 45, 46):
        return action + 2, int(action == 44)
    if 50 <= action <= 69:
        return action + (2 if action <= 62 else 3), 1
    return None


def normal_slots(record, first_raw, key):
    """Replay waits in execution order, without using extractor times or frame snapshots."""
    timeline = record.timeline
    if (
        record.animation_loops
        or timeline.animation_timer_encountered
        or timeline.frame_guard_encountered
        or timeline.script_loop_encountered
    ):
        raise ValueError("expected a finite unit-rate normal")
    active = {}
    slots = {}
    # Entry dispatch subtracts speed before executing the first command, even at raw zero.
    raw, timer = 0, -1
    for step in timeline.commands:
        cmd = step.command
        if cmd.opcode in (1, 2):
            wait = cmd.parameter("frame")
            timer = timer + wait if cmd.opcode == 1 else wait - raw
            while timer > 0:
                if raw >= first_raw:
                    for slot, damage in active.items():
                        slots[raw + 1 - first_raw, slot] = damage
                raw += 1
                timer -= 1
        elif cmd.opcode == 11:
            if cmd.parameter("requires_thrown_hitbox_owner") or cmd.parameter("bugged_only_hit_grabbed_fighter_flag"):
                raise ValueError("conditional hitbox in normal")
            active[cmd.parameter("hitbox_id")] = cmd.parameter("damage")
        elif cmd.opcode == 12:
            slot = cmd.parameter("hitbox_id")
            if slot in active:
                active[slot] = cmd.parameter("value")
        elif cmd.opcode == 14:
            raise ValueError("conditional interaction in normal")
        elif cmd.opcode == 15:
            del active[cmd.parameter("value")]
        elif cmd.opcode == 16:
            active.clear()
    if active:
        # Link's neutral aerial ends without a clear. Bound samples by the animation, not an invented clear.
        if key != "6:65":
            raise ValueError(f"{key}: unexpected active slots at script end")
        for counter in range(raw, int(record.animation_frame_count)):
            for slot, damage in active.items():
                slots[counter + 1 - first_raw, slot] = damage
    return slots


def check_landing_animations(disc):
    for fighter in range(27):
        actions = (350, 71, 351, 352, 74) if fighter == 24 else range(70, 75)
        for index, action in enumerate(actions, 73):
            record = disc.action_for_state(Character(fighter), Action(action))
            if record is None or record.dat_action_index != index or not record.animation_frame_count > 0:
                raise ValueError(f"{fighter}:{action}: missing or unexpected landing animation")


def check_movement_animations(disc):
    """Cross-check common dispatches independently of the Console origin flags."""
    for fighter in range(27):
        for motion, index in (
            (21, 13),
            (24, 15),
            (25, 16),
            (26, 17),
            (27, 18),
            (28, 19),
            (32, 23),
            (38, 29),
            (253, 217),
        ):
            record = disc.action_for_state(Character(fighter), Action(motion))
            present = record is not None and (record.animation_frame_count or 0) > 0
            if (motion in (27, 28) and fighter in (4, 15)) or (motion == 28 and fighter == 14):
                if present:
                    raise ValueError(f"{fighter}:{motion}: unexpected common aerial jump")
            elif record is None or not present or record.dat_action_index != index:
                raise ValueError(f"{fighter}:{motion}: missing or unexpected movement animation")


def normal_windows(disc, facade, pairs, catalog):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("fighter", "action", "dat_index", "first_raw", "extractor_offset", "public_active"))
    for fighter, action in sorted(pairs):
        entry = normal_entry(fighter, action)
        if entry is None:
            continue
        dat_index, first_raw = entry
        character, motion = Character(fighter), Action(action)
        key = f"{fighter}:{action}"
        record = disc.action_for_state(character, motion)
        if record is None or record.dat_action_index != dat_index:
            raise ValueError(f"{key}: unexpected motion mapping")
        slots = normal_slots(record, first_raw, key)
        offset = facade._disc_hitbox_frame_offset(character, motion)
        # Only these reviewed generator adjustments apply to this group.
        if offset != {"9:45": 1, "9:212": 1, "9:214": 1, "19:212": 1, "19:214": 1, "13:66": -1}.get(key, 0):
            raise ValueError(f"{key}: unexpected generator adjustment")
        shift = int(first_raw == 0 and offset == 0)
        stored = {
            (frame + shift, group["hitbox_id"]): phase["combat"]["damage"]
            for group in catalog["actions"][key]
            for phase in group["phases"]
            for frame, *_ in phase["frames"]
        }
        if not slots or slots != stored:
            raise ValueError(f"{key}: timer-derived ID/damage disagrees with the catalog")
        intervals = []
        frames = sorted({frame for frame, _ in slots})
        for _, run in groupby(enumerate(frames), key=lambda pair: pair[1] - pair[0]):
            keys = [frame for _, frame in run]
            intervals.append(f"{keys[0]}-{keys[-1]}")
        writer.writerow((fighter, action, dat_index, first_raw, offset, " ".join(intervals)))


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
    parser.add_argument("--normal-windows", action="store_true", help="Emit the reviewed fresh-entry CSV fixture")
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
    if args.normal_windows:
        catalog = json.loads(args.csv.with_name("hitbox_catalog.json").read_text())
        if build != catalog["build"] or hashlib.sha256(args.csv.read_bytes()).hexdigest() != catalog["csv_sha256"]:
            raise ValueError("expected the packaged catalog build and CSV")
        check_landing_animations(disc)
        check_movement_animations(disc)
        normal_windows(disc, facade, pairs, catalog)
        return
    report = {
        "extractor_commit": EXTRACTOR,
        "csv_sha256": hashlib.sha256(args.csv.read_bytes()).hexdigest(),
        "build": build,
        "contexts": {f"{c}:{a}": describe(disc, facade, Character(c), Action(a)) for c, a in sorted(pairs)},
    }
    print(json.dumps(report, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
