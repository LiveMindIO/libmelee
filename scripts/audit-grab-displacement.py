"""Compare six running-grab recordings with nominal flat-ground TransN displacement."""

import argparse
import csv
import io
import json
import math
import subprocess
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

try:
    from melee._gamecube import DiscImageError
    from melee._ntsc102 import FIGHTER_KINDS
    from melee.disc_framedata import DiscFrameData

    import melee
    from melee.enums import Action, Character
except ImportError:
    raise SystemExit("Put the clean d255abe extractor checkout on PYTHONPATH and install its dependencies.") from None

EXTRACTOR = "d255abefd162cfb63aabe875fb99aec4b62726ef"
CATALOG = "ad1c7a27d10da8c0ad0b4fd3d558ba104dabca634e5353077d84a8fb998a6940"
FIGHTERS = (0, 4, 8, 17, 21, 23)
MEMBERS = "9d4d7a302dce9832fe825a82b273cfe10552d9bd8f1cb6b558e4706d803f169a"
KEYS = range(1, 40)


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


def recordings(disc: DiscFrameData, path: Path) -> dict[int, dict[int, float]]:
    data = path.with_name("hitbox_catalog.json").read_bytes()
    if sha256(data).hexdigest() != CATALOG:
        raise ValueError("expected the packaged hitbox catalog")
    catalog = json.loads(data)
    build = asdict(disc.build)
    build.pop("iso_path")
    if build != catalog["build"] or catalog["extractor_commit"] != EXTRACTOR:
        raise ValueError("unexpected disc build or catalog extractor")
    source = path.read_bytes()
    if sha256(source).hexdigest() != catalog["csv_sha256"]:
        raise ValueError("expected the packaged framedata.csv")
    rows: dict[int, dict[int, float]] = {fighter: {} for fighter in FIGHTERS}
    for row in csv.DictReader(io.StringIO(source.decode("utf-8"), newline="")):
        fighter = int(row["character"])
        if fighter not in rows or int(row["action"]) != 214:
            continue
        key = int(row["frame"])
        dx = float(row["locomotion_x"])
        if key in rows[fighter] or not math.isfinite(dx) or float(row["locomotion_y"]) != 0:
            raise ValueError(f"{fighter}:214: invalid or duplicate displacement at key {key}")
        rows[fighter][key] = dx
    return rows


def check_grab(disc: DiscFrameData, fighter: int, recorded: dict[int, float]) -> str:
    character, action = Character(fighter), Action.GRAB_RUNNING
    motion = disc.motion_state(character, action)
    if motion is None or motion.dat_action_index != 243 or motion.physics_callback != 0x800D8DD0:
        raise ValueError(f"{fighter}:214: expected DAT 243 and ftCo_CatchDash_Phys")
    record = disc.action_for_state(character, action)
    if (
        record is None
        or record.animation_frame_count != 40
        or record.animation_loops
        or not record.animation_root_motion_enabled
        or record.animation_uses_secondary_root
    ):
        raise ValueError(f"{fighter}:214: expected a 40-frame TransN animation")
    # Fighter_ChangeMotionState clears TransN on entry (fighter.c:1307-1313).
    # Extractor sample 1 measures the following advance from raw 0 to 1.
    if list(recorded) != list(KEYS) or [k for k, dx in recorded.items() if dx == 0] != [1]:
        raise ValueError(f"{fighter}:214: expected CSV keys 1-39 with zero displacement only at 1")
    deltas = {k: disc.animation_root_frame(character, action, k).projected_horizontal_delta for k in KEYS}
    if not all(map(math.isfinite, deltas.values())):
        raise ValueError(f"{fighter}:214: nonfinite TransN displacement")
    gap = min(abs(dx - deltas[1]) for dx in recorded.values())
    if gap <= 0.01:
        raise ValueError(f"{fighter}:214: raw 1 insufficiently separated from the recording")
    error, key = max((abs(recorded[k] - deltas[k]), k) for k in KEYS[1:])
    if error > 8e-6:
        raise ValueError(f"{fighter}:214: displacement mismatch at key {key} ({error:.8g})")
    return f"{fighter}:214 raw1_min_error={gap:.8g} max_error_2_39={error:.8g}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path, help="local NTSC-U 1.02 disc image")
    parser.add_argument("csv", type=Path, help="packaged framedata.csv beside hitbox_catalog.json")
    args = parser.parse_args()
    check_extractor()
    if not all(p.is_file() for p in (args.iso, args.csv, args.csv.with_name("hitbox_catalog.json"))):
        parser.error("expected a disc image, framedata.csv and adjacent hitbox_catalog.json")
    disc = DiscFrameData(args.iso)
    rows = recordings(disc, args.csv)
    members = sha256()
    reports: list[str] = []
    for fighter in FIGHTERS:
        source = disc.fighter(FIGHTER_KINDS[fighter].code).source
        members.update(bytes.fromhex(source.fighter_dat_sha256 + source.animation_dat_sha256))
        reports.append(check_grab(disc, fighter, rows[fighter]))
    if members.hexdigest() != MEMBERS:
        raise ValueError("unexpected fighter or animation DAT digest")
    print("\n".join(reports))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError:
        raise SystemExit("Cannot verify the d255abe extractor checkout on PYTHONPATH.") from None
    except DiscImageError:
        raise SystemExit("Expected a valid NTSC-U 1.02 disc image.") from None
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Running-grab verification failed: {exc}") from None
