"""Verify uninterrupted rapid-jab scripts on a local NTSC-U 1.02 disc."""

import argparse
import hashlib
import json
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

from melee._hsd_dat import HsdDat
from melee._ntsc102 import FIGHTER_KINDS
from melee._subaction import RawCommand, interpret_subaction
from melee.disc_framedata import ActionRecord, DiscFrameData

import melee
from melee.enums import Action, Character

EXTRACTOR = "d255abefd162cfb63aabe875fb99aec4b62726ef"
MEMBERS = "3ee0f495ea97a895b3611bd1fc392ef298ea03768930b6e600e1705a94350d84"


@dataclass
class Traversal:
    ticks: int
    suspend: int
    flags: list[int]
    slots: dict[tuple[int, int], int]


def replay(commands: tuple[RawCommand, ...], period: int, *, resumed: bool) -> Traversal:
    """Replay the expanded command order. None models the dispatcher's F32_MAX timer."""
    timer = None if resumed else 0
    active: dict[int, int] = {}
    slots: dict[tuple[int, int], int] = {}
    flags: list[int] = []
    suspend = -1
    pending = iter(commands)
    for tick in range(7 * period):
        raw = tick % period
        if timer is not None:
            timer -= 1
        elif raw < 1:
            if tick:
                return Traversal(tick, suspend, flags, slots)
            timer = -raw
        while timer is not None and timer <= 0:
            cmd = next(pending, None)
            if cmd is None:
                raise ValueError("missing animation suspension")
            match cmd.opcode:
                case 1:
                    timer += int(cmd.parameter("frame"))
                case 2:
                    timer = int(cmd.parameter("frame")) - raw
                case 8:
                    if active or next(pending, None) is not None:
                        raise ValueError("expected an empty slot set and a terminal suspension")
                    suspend = tick
                    timer = None
                case 11:
                    if cmd.parameter("requires_thrown_hitbox_owner") or cmd.parameter(
                        "bugged_only_hit_grabbed_fighter_flag"
                    ):
                        raise ValueError("conditional slot")
                    active[int(cmd.parameter("hitbox_id"))] = int(cmd.parameter("damage"))
                case 16:
                    active.clear()
                case 20:
                    if cmd.parameter("hit_idx") != 0:
                        raise ValueError("unexpected throw flag")
                    flags.append(tick)
                case 3 | 4 | 5 | 6 | 7 | 10 | 17 | 31 | 35 | 38 | 43 | 52:
                    pass
                case _:
                    raise ValueError(f"unreviewed opcode {cmd.opcode} at {cmd.dat_offset:#x}")
        for slot, damage in active.items():
            slots[tick, slot] = damage
    raise ValueError("no resumption within six animation periods")


def continuation(dat: HsdDat, body: tuple[RawCommand, ...], fighter: int) -> tuple[RawCommand, ...]:
    """Decode from the saved PC after opcode 8, including the relocated jump."""
    if not body or body[-1].opcode != 8:
        raise ValueError("expected animation suspension")
    tail = interpret_subaction(dat.data, body[-1].data_offset + 4, pointer_locations=dat.pointer_locations)
    commands = tuple(step.command for step in tail.commands)
    prefix = commands[: -len(body)]
    expected = (20, 7) if fighter == 4 else (7,)
    if (
        tuple(cmd.opcode for cmd in prefix) != expected
        or prefix[-1].parameter("target") != body[0].data_offset
        or commands[len(prefix) :] != body
    ):
        raise ValueError("unexpected continuation or jump target")
    return commands


def describe(record: ActionRecord, dat: HsdDat, fighter: int, period: int, stored: dict[tuple[int, int], int]) -> str:
    """Check every slot against stored keys: fresh elapsed ticks, plus one for Game & Watch."""
    body = tuple(step.command for step in record.timeline.commands)
    if not body or body[0].data_offset != record.script_data_offset:
        raise ValueError("missing script entry")
    resumed = continuation(dat, body, fighter)
    wait = next(cmd for cmd in body if cmd.opcode in (1, 2))
    relative = fighter in (16, 24)
    if wait.opcode != (1 if relative else 2):
        raise ValueError("unexpected initial wait")
    jump = resumed[-len(body) - 1]
    lines = [
        f"DAT=50 period={period} wait={wait.opcode}:{wait.parameter('frame')} "
        f"suspend@{body[-1].dat_offset:#x} jump@{jump.dat_offset:#x}->{body[0].dat_offset:#x}"
    ]
    catalog_offset = 1 if fighter == 24 else 0
    for name, commands in (("fresh", body), ("resumed", resumed)):
        result = replay(commands, period, resumed=name == "resumed")
        delay = 1 if relative and name == "resumed" else 0
        expected = {(frame - catalog_offset + delay, slot): damage for (frame, slot), damage in stored.items()}
        if not expected or result.slots != expected or result.ticks != period * (6 if fighter == 24 else 1):
            raise ValueError(f"{fighter} {name}: unexpected tick, slot, damage or duration")
        active = sorted({tick for tick, _ in result.slots})
        slots = sorted({(slot, damage) for (_, slot), damage in result.slots.items()})
        if len(slots) * len(active) != len(result.slots) or result.suspend != active[-1] + 1:
            raise ValueError(f"{fighter} {name}: varying slots or unexpected suspension")
        public = [[t % period + 1 for t in active if t // period == i] for i in range(result.ticks // period)]
        lines.append(
            f"  {name} ticks={result.ticks} suspend={result.suspend} flags={result.flags} "
            f"slots={slots} elapsed={active} public={public}"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path)
    args = parser.parse_args()
    git = ["git", "--no-optional-locks", "-C", str(Path(melee.__file__).resolve().parents[1])]
    if subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != EXTRACTOR or subprocess.check_output(
        [*git, "status", "--porcelain", "--untracked-files=all"]
    ):
        raise ValueError("use a clean d255abe extractor checkout on PYTHONPATH")
    disc = DiscFrameData(args.iso)
    catalog = json.loads((Path(__file__).resolve().parents[1] / "melee/hitbox_catalog.json").read_text())
    build = asdict(disc.build)
    build.pop("iso_path")
    if build != catalog["build"] or catalog["extractor_commit"] != EXTRACTOR:
        raise ValueError("expected the packaged catalog build and extractor")
    members = hashlib.sha256()
    reports = []
    for fighter, period in ((1, 36), (2, 40), (4, 20), (7, 36), (16, 51), (22, 36), (24, 12)):
        action = 343 if fighter == 24 else 48
        key = f"{fighter}:{action}"
        record = disc.action_for_state(Character(fighter), Action(action))
        if (
            record is None
            or record.dat_action_index != 50
            or record.animation_frame_count != period
            or not record.animation_loops
            or record.raw_flags & 0x20000000
        ):
            raise ValueError(f"{key}: expected non-accumulating DAT 50 loop of period {period}")
        code = FIGHTER_KINDS[fighter].code
        source = disc.fighter(code).source
        members.update(bytes.fromhex(source.fighter_dat_sha256 + source.animation_dat_sha256))
        dat = HsdDat(disc._disc.read_member(disc._disc.fighter_members[code][0]), context=source.fighter_dat_member)
        stored = {
            (frame, group["hitbox_id"]): phase["combat"]["damage"]
            for group in catalog["actions"][key]
            for phase in group["phases"]
            for frame, *_ in phase["frames"]
        }
        reports.append(f"{key} {describe(record, dat, fighter, period, stored)}")
    if members.hexdigest() != MEMBERS:
        raise ValueError("unexpected fighter or animation DAT digest")
    print("\n".join(reports))


if __name__ == "__main__":
    main()
