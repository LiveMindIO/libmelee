"""Print observed collision and related animation clocks from the archived Slippi directory."""

import argparse
import json
import math
import struct
from pathlib import Path

from reduce_capture_clocks import archived_replays

CONTEXTS = frozenset(
    (fighter, motion)
    for fighter, motions in (
        (2, (6, 7, 203)),
        (3, (238, 249)),
        (11, (365,)),
        (13, (264,)),
        (15, (326, 345)),
        (16, (6, 7)),
        (20, (203, 247, 249)),
    )
    for motion in motions
)


def collision_runs(data: bytes, ordinal: int) -> list[list[int | float]]:
    raw = memoryview(data)[15 : 15 + int.from_bytes(data[11:15], "big")]
    offset = raw[1] + 1
    sizes = dict(struct.iter_unpack(">BH", raw[2:offset]))
    previous: dict[tuple[int, int], tuple[int, int, int]] = {}
    runs: dict[tuple[int, int], list[int | float]] = {}
    result: list[list[int | float]] = []
    tag = raw[0]
    while offset < len(raw):
        tag = raw[offset]
        if tag == 0x38:
            frame, port, follower, fighter, motion = struct.unpack_from(">iBBBH", raw, offset + 1)
            key = port, follower
            if (fighter, motion) in CONTEXTS:
                last, kind, prior = previous[key]
                (counter,) = struct.unpack_from(">f", raw, offset + 34)
                if last + 1 != frame or kind != fighter or follower != int(fighter == 11) or not math.isfinite(counter):
                    raise ValueError("discontinuous run or invalid counter")
                if prior != motion:
                    runs[key] = [ordinal, frame, port + 1, fighter, prior, motion]
                    result.append(runs[key])
                runs[key].append(int(counter) if counter.is_integer() else counter)
            previous[key] = frame, fighter, motion
        offset += sizes[tag] + 1
    if raw[0] != 0x35 or offset != len(raw) or tag != 0x39:
        raise ValueError("incomplete Slippi stream")
    return result


def reduce_collision_clocks(root: Path) -> None:
    for ordinal, data in enumerate(archived_replays(root)):
        for row in collision_runs(data, ordinal):
            print(json.dumps(row, separators=(",", ":")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    reduce_collision_clocks(parser.parse_args().root)
