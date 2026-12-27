"""Verify Marth and Roy's inclusive raw gates and preceding public frames for uninterrupted, unit-rate side-B."""

import argparse
import json
import subprocess
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

try:
    from melee._gamecube import DiscImageError
    from melee._ntsc102 import FIGHTER_KINDS
    from melee.disc_framedata import ActionRecord, DiscFrameData

    import melee
    from melee.enums import Action, Character
except ImportError:
    raise SystemExit("Put the clean d255abe extractor checkout on PYTHONPATH and install its dependencies.") from None

EXTRACTOR = "d255abefd162cfb63aabe875fb99aec4b62726ef"
CATALOG = "ad1c7a27d10da8c0ad0b4fd3d558ba104dabca634e5353077d84a8fb998a6940"
MEMBERS = "3d24015ca5a26caae7872526c41eb14ce6ca9ed1235e037e5a192fcb0de58479"
# ftMs_SpecialAirS1_IASA, ftMs_SpecialS2_IASA, ftMs_SpecialS3_IASA in config/GALE01/symbols.txt.
S1, S2, S3 = 0x801375B8, 0x80137810, 0x80137B94
# Ground motion, air motion, input callback, Marth raw gate, Roy raw gate (inclusive).
EXPECTED = (
    (349, 358, S1, (8, 26), (8, 26)),
    (350, 359, S2, (16, 31), (16, 31)),
    (351, 360, S2, (16, 32), (16, 32)),
    (352, 361, S3, (17, 37), (17, 37)),
    (353, 362, S3, (15, 36), (15, 36)),
    (354, 363, S3, (18, 34), (22, 34)),
)


def check_extractor() -> None:
    checkout = Path(melee.__file__).resolve().parents[1]
    git = ["git", "--no-optional-locks", "-C", str(checkout)]
    identity = subprocess.check_output(
        [*git, "rev-parse", "--show-toplevel", "HEAD"], text=True, stderr=subprocess.PIPE
    )
    if identity.splitlines() != [str(checkout), EXTRACTOR] or subprocess.check_output(
        [*git, "status", "--porcelain", "--untracked-files=all"], stderr=subprocess.PIPE
    ):
        raise ValueError("use a clean d255abe extractor checkout on PYTHONPATH")


def check_disc(disc: DiscFrameData) -> None:
    data = (Path(__file__).resolve().parents[1] / "melee/hitbox_catalog.json").read_bytes()
    if sha256(data).hexdigest() != CATALOG:
        raise ValueError("expected the packaged hitbox catalog")
    catalog = json.loads(data)
    build = asdict(disc.build)
    build.pop("iso_path")
    if build != catalog["build"] or catalog["extractor_commit"] != EXTRACTOR:
        raise ValueError("unexpected disc build or catalog extractor")
    members = sha256()
    for fighter in (Character.MARTH, Character.ROY):
        source = disc.fighter(FIGHTER_KINDS[fighter.value].code).source
        members.update(bytes.fromhex(source.fighter_dat_sha256 + source.animation_dat_sha256))
    if members.hexdigest() != MEMBERS:
        raise ValueError("unexpected fighter or animation DAT digest")


def raw_gate(record: ActionRecord, key: str) -> tuple[int, int]:
    """Replay waits after the extractor expands script jumps and counted loops."""
    timeline = record.timeline
    if (
        record.animation_loops
        or timeline.iasa_time is not None
        or not timeline.commands
        or timeline.commands[-1].command.opcode != 0
    ):
        raise ValueError(f"{key}: expected a complete, non-looping script without generic IASA")
    # Entry dispatch subtracts one before the first command (ftaction.c:1321-1351, lbcommand.c:19-31).
    raw, timer = 0, -1
    writes: list[tuple[int, int, int]] = []
    for event in timeline.commands:
        cmd = event.command
        if event.animation_time != raw:
            raise ValueError(f"{key}: timer disagreement at DAT offset {cmd.dat_offset:#x}")
        if cmd.opcode == 1:
            timer += int(cmd.parameter("frame"))
        elif cmd.opcode == 2:
            timer = int(cmd.parameter("frame")) - raw
        elif cmd.opcode == 19:
            # lb/types.h:667-671: six opcode bits, two variable index bits, 24 value bits.
            (word,) = cmd.raw_words
            writes.append((raw, (word >> 24) & 3, word & 0xFFFFFF))
        elif cmd.opcode not in {0, 3, 4, 7, 10, 11, 16, 17, 40, 43, 46, 49, 52}:
            raise ValueError(f"{key}: unreviewed opcode {cmd.opcode}")
        if timer > 0:
            raw += timer
            timer = 0
    if [(index, value) for _, index, value in writes] != [(0, 1), (0, 0)]:
        raise ValueError(f"{key}: unexpected gate or failure latch writes: {writes}")
    start, clear = (tick for tick, _, _ in writes)
    if not 1 < start < clear < (record.animation_frame_count or 0):
        raise ValueError(f"{key}: gate outside the active animation")
    return start, clear - 1


def check_window(disc: DiscFrameData, fighter: Character, motion: int, callback: int, expected: tuple[int, int]) -> str:
    key = f"{fighter.name}:{motion}"
    action = Action(motion)
    state = disc.motion_state(fighter, action)
    record = disc.action_for_state(fighter, action)
    if state is None or state.move_id != 19 or state.input_callback != callback:
        raise ValueError(f"{key}: unexpected side-B input callback")
    # Motions 349-354 and 358-363 map to DAT actions 303-308 and 312-317.
    if record is None or record.dat_action_index != motion - 46:
        raise ValueError(f"{key}: unexpected DAT action mapping")
    start, end = raw_gate(record, key)
    if (start, end) != expected:
        raise ValueError(f"{key}: expected raw gate {expected}, got {(start, end)}")
    # Only S1 advances on entry (ftMs_SpecialS.c:22-84,283-306,421-453). Input follows script dispatch:
    # the preceding raw tick is gate - 1, and public frame 1 corresponds to first_raw.
    first_raw = int(callback == S1)
    return f"{key} raw_gate={start}-{end} public_predecessor={start - first_raw}-{end - first_raw}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path, help="local NTSC-U 1.02 disc image")
    args = parser.parse_args()
    check_extractor()
    if not args.iso.is_file():
        parser.error("expected a disc image")
    disc = DiscFrameData(args.iso)
    check_disc(disc)
    reports = [
        check_window(disc, fighter, motion, callback, expected)
        for ground, air, callback, marth, roy in EXPECTED
        for fighter, expected in ((Character.MARTH, marth), (Character.ROY, roy))
        for motion in (ground, air)
    ]
    print("\n".join(reports))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError:
        raise SystemExit("Cannot verify the d255abe extractor checkout on PYTHONPATH.") from None
    except DiscImageError:
        raise SystemExit("Expected a valid NTSC-U 1.02 disc image.") from None
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Dance window verification failed: {exc}") from None
