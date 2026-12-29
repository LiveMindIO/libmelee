"""Verify Mewtwo Shadow Ball pose times offline. Emit numeric JSON only after every check passes."""

import argparse
import csv
import io
import json
import os
import struct
import subprocess
from dataclasses import asdict, replace
from hashlib import sha256
from math import hypot, isfinite
from pathlib import Path
from typing import TypedDict

try:
    from melee._hsd_dat import HsdDat
    from melee.disc_framedata import DiscFrameData, PosedHitbox

    import melee
    from melee.enums import Action, Character
except ImportError:
    raise SystemExit("Put the clean d255abe extractor checkout on PYTHONPATH and install its dependencies.") from None

EXTRACTOR = "d255abefd162cfb63aabe875fb99aec4b62726ef"
DECOMP = "d15c9cffe939611627b3a7a77a446705d2998f5f"
CATALOG = "ad1c7a27d10da8c0ad0b4fd3d558ba104dabca634e5353077d84a8fb998a6940"
FIGHTER = "c59ce7ec4f303f9b647a8f1205a1be8a4d6466a984649df2dd7f038e1db631ed"
ANIMATION = "839288f618597c2b0024a1c598c7de90fe0126b3767a7814b9e12e709e1673dd"
MOTIONS = ((342, 296), (347, 301), (343, 297), (348, 302))
PERIOD = 8
MT = Character.MEWTWO


class Phase(TypedDict):
    phase_id: str
    frames: list[tuple[int, float, float, float, float]]


class Group(TypedDict):
    hitbox_id: int
    bone_id: int
    phases: list[Phase]


def check_extractor() -> None:
    checkout = Path(melee.__file__).resolve().parents[1]
    git = ["git", "--no-optional-locks", "-C", str(checkout)]
    paths = os.environ.get("PYTHONPATH", "").split(os.pathsep)
    identity = subprocess.check_output(
        [*git, "rev-parse", "--show-toplevel", "HEAD"], text=True, stderr=subprocess.PIPE
    )
    if (
        checkout not in {Path(p).resolve() for p in paths if p}
        or identity.splitlines() != [str(checkout), EXTRACTOR]
        or subprocess.check_output([*git, "status", "--porcelain", "--untracked-files=all"], stderr=subprocess.PIPE)
    ):
        raise SystemExit("Use a clean d255abe extractor checkout on PYTHONPATH.")


class PoseClock(DiscFrameData):
    """Freeze the first script snapshot. Only animation time varies; a fit cannot establish slot activity."""

    raw: int

    def _animation_context(self, character: Character, action: Action, local_frame: int):
        context = super()._animation_context(character, action, local_frame)
        return replace(context, animation_time=float(self.raw))

    def sample(self, action: Action, raw: int, facing: int) -> PosedHitbox:
        self.raw = raw
        frame = self.posed_frame(MT, action, 1, facing=facing)
        assert frame.animation_time == raw and len(frame.hitboxes) == 1, f"{action.value}: unexpected pose at {raw}"
        box = frame.hitboxes[0]
        assert (box.hitbox.hitbox_id, box.hitbox.bone_id) == (0, 58), f"{action.value}: expected slot 0 on bone 58"
        assert all(map(isfinite, (box.x, box.y, box.z, box.size))), f"{action.value}: nonfinite pose at {raw}"
        return box

    def check_clocks(self) -> dict[str, int | list[int]]:
        source = self.fighter("Mt").source
        assert source.fighter_dat_sha256 == FIGHTER and source.animation_dat_sha256 == ANIMATION, "DAT hash mismatch"
        dat = HsdDat(self._disc.read_member(self._disc.fighter_members["Mt"][0]))
        (root,) = (r.data_offset for r in dat.roots if r.name == "ftDataMewtwo")
        attrs, dynamic = dat.pointer(root + 4), dat.pointer(root + 0x10)
        assert attrs is not None and dynamic is not None, "missing attributes or blend table"
        cycles, threshold, lag = struct.unpack_from(">f8xii", dat.data, attrs)
        assert (cycles, threshold, lag) == (7.0, 16, 0), "unexpected charge attributes"
        for motion, index in MOTIONS:
            assert self.dat_action_index(MT, Action(motion)) == index, f"{motion}: unexpected DAT index"
            record = self.action("Mt", index)
            assert record.animation_loops and record.animation_frame_count == PERIOD, f"{motion}: unexpected loop"
            assert dat.data[dynamic + 2 * index] == 0, f"{motion}: nonzero blend"
        for index in (296, 301):
            loop, full = self.action("Mt", index), self.action("Mt", index + 1)
            assert (loop.animation_offset, loop.animation_size) == (full.animation_offset, full.animation_size), (
                f"DAT {index}: charge and full animations differ"
            )
        # Empty charge, unit rate, uninterrupted callbacks: increment when the counter exceeds the threshold.
        ticks = [(threshold + 1) * level for level in range(1, int(cycles) + 1)]
        assert ticks == [17, 34, 51, 68, 85, 102, 119] and ticks[-1] % PERIOD == 7, "unexpected promotion time"
        return {
            "period": PERIOD,
            "blend": 0,
            "cycles": int(cycles),
            "threshold": threshold,
            "lag": lag,
            "fresh_increment_ticks": ticks,
            "fresh_promotion_raw": ticks[-1] % PERIOD,
        }


def check_motion(
    disc: PoseClock, motion: int, rows: list[dict[str, str]], groups: list[Group]
) -> dict[str, list[dict[str, float]]]:
    charging = motion in (342, 347)
    expected_keys = [1, 2, 3, 4, 5, 6, 7] if charging else [7, 2, 1, 3, 4, 5, 6]
    assert [int(r["frame"]) for r in rows] == expected_keys, f"{motion}: CSV row order"
    assert all(r[f"hitbox_{i}_status"] == "False" for r in rows for i in (2, 3, 4)), f"{motion}: extra CSV slot"
    active = [r for r in rows if r["hitbox_1_status"] == "True"]
    assert [int(r["frame"]) for r in active] == ([1, 4, 5, 6] if charging else [1, 3, 6]), f"{motion}: active CSV keys"
    assert len(groups) == 1 and (groups[0]["hitbox_id"], groups[0]["bone_id"]) == (0, 58), f"{motion}: catalog slot"
    phases = groups[0]["phases"]
    assert [p["phase_id"] for p in phases] == ["0:58:1", "0:58:2"], f"{motion}: phase IDs"
    expected_phases = [[1], [4, 5, 6]] if motion == 342 else [[1, 2], [5, 6, 7]]
    assert [[f[0] for f in p["frames"]] for p in phases] == expected_phases, f"{motion}: catalog keys"
    poses = {side: [disc.sample(Action(motion), t, side) for t in range(PERIOD)] for side in (1, -1)}

    def fit(
        key: int, x: float, y: float, size: float, expected: int, side: int, z: float | None = None
    ) -> dict[str, float]:
        label = f"{motion} {'CSV' if z is None else 'catalog'} key {key}"
        errors = [hypot(p.x - x, p.y - y) for p in poses[side]]
        best, second = sorted(range(PERIOD), key=errors.__getitem__)[:2]
        opposite = min(hypot(p.x - x, p.y - y) for p in poses[-side])
        assert best == expected and errors[best] <= (1.3e-5 if z is None else 1e-10), (
            f"{label}: expected raw {expected}, got {best} with XY error {errors[best]:.10g}"
        )
        assert errors[second] > 0.020 and opposite > 1, f"{label}: ambiguous time or facing"
        assert abs(poses[side][best].size - size) < 1e-6, f"{label}: radius mismatch"
        assert z is None or abs(poses[side][best].z - z) < 1e-10, f"{label}: Z mismatch"
        result: dict[str, float] = {
            "key": key,
            "facing": side,
            "raw": best,
            "xy_error": errors[best],
            "second_raw": second,
            "second_xy_error": errors[second],
            "opposite_min": opposite,
        }
        if charging and z is None and key == 1:
            assert best == 0 and errors[0] < 5e-6 and errors[1] > 0.05, f"{label}: failed raw 0 vs 1 control"
            result["raw1_xy_error"] = errors[1]
        return result

    recorded: list[dict[str, float]] = []
    for row in active:
        key = int(row["frame"])
        x, y, size = (float(row[f"hitbox_1_{field}"]) for field in ("x", "y", "size"))
        recorded.append(fit(key, x, y, size, 0 if charging and key == 1 else key, -1 if motion in (347, 348) else 1))
    static = [
        fit(key, x, y, size, key + int(motion == 342), 1, z)
        for phase in phases
        for key, x, y, z, size in phase["frames"]
    ]
    return {"csv": recorded, "catalog": static}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path, help="local NTSC-U 1.02 disc image")
    parser.add_argument("package", type=Path, help="melee directory containing framedata.csv and hitbox_catalog.json")
    args = parser.parse_args()
    if not __debug__:
        parser.error("run with assertions enabled")
    check_extractor()
    if not args.iso.is_file():
        parser.error("expected a local NTSC-U 1.02 disc image")
    for name in ("hitbox_catalog.json", "framedata.csv"):
        if not (args.package / name).is_file():
            parser.error(f"missing package resource: {name}")
    data = (args.package / "hitbox_catalog.json").read_bytes()
    assert sha256(data).hexdigest() == CATALOG, "hitbox_catalog.json hash mismatch"
    catalog = json.loads(data)
    assert catalog["extractor_commit"] == EXTRACTOR, "unexpected catalog extractor"
    csv_bytes = (args.package / "framedata.csv").read_bytes()
    assert sha256(csv_bytes).hexdigest() == catalog["csv_sha256"], "framedata.csv hash mismatch"
    rows: dict[int, list[dict[str, str]]] = {motion: [] for motion, _ in MOTIONS}
    for row in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"), newline="")):
        if row["character"] == "16" and int(row["action"]) in rows:
            rows[int(row["action"])].append(row)
    disc = PoseClock(args.iso)
    build = asdict(disc.build)
    build.pop("iso_path")
    assert build == catalog["build"] and build["doldecomp_revision"] == DECOMP, "disc build mismatch"
    clocks = disc.check_clocks()
    motions = {
        motion: check_motion(disc, motion, rows[motion], catalog["actions"][f"16:{motion}"]) for motion, _ in MOTIONS
    }
    recorded = [fit for m in motions.values() for fit in m["csv"]]
    static = [fit for m in motions.values() for fit in m["catalog"]]
    controls = sum("raw1_xy_error" in fit for fit in recorded)
    assert (len(recorded), len(static), controls) == (14, 19, 2), "incomplete pose coverage"
    report = {
        "clock": clocks,
        "dat_indices": dict(MOTIONS),
        "motions": motions,
        "active_csv": len(recorded),
        "catalog_poses": len(static),
        "raw1_controls": controls,
        "max_csv_xy_error": max(fit["xy_error"] for fit in recorded),
        "min_second_xy_error": min(fit["second_xy_error"] for fit in recorded + static),
    }
    print(json.dumps(report, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        raise SystemExit(f"Shadow Ball verification failed: {exc}") from None
    except subprocess.CalledProcessError:
        raise SystemExit("Cannot verify the d255abe extractor checkout on PYTHONPATH.") from None
    except (OSError, ValueError, IndexError, KeyError, struct.error) as exc:
        raise SystemExit(f"Check Git, the NTSC-U 1.02 ISO and package resources ({type(exc).__name__}).") from None
