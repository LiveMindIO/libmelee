"""Print contiguous movement runs from the archived Slippi directory."""

import argparse
import json
import struct
from pathlib import Path

from reduce_capture_clocks import archived_replays


def movement_runs(data: bytes) -> list[list[float]]:
    raw = memoryview(data)[15 : 15 + int.from_bytes(data[11:15], "big")]
    offset = raw[1] + 1
    sizes = dict(struct.iter_unpack(">BH", raw[2:offset]))
    previous: dict[tuple[int, int], tuple[int, int, int, float]] = {}
    runs: dict[tuple[int, int], list[float]] = {}
    result: list[list[float]] = []
    tag = raw[0]
    while offset < len(raw):
        tag = raw[offset]
        if tag == 0x38:
            frame, port, follower, fighter, motion = struct.unpack_from(">iBBBH", raw, offset + 1)
            key = port, follower
            (counter,) = struct.unpack_from(">f", raw, offset + 0x22)
            value = int(counter) if counter.is_integer() else counter
            if motion in (16, 17, 19, 23, 40, 245, 251):
                last, kind, prior, clock = previous[key]
                if last + 1 != frame or kind != fighter or follower != int(fighter == 11):
                    raise ValueError("discontinuous movement run")
                if prior != motion:
                    runs[key] = [fighter, prior, clock, motion]
                    result.append(runs[key])
                runs[key].append(value)
            previous[key] = frame, fighter, motion, value
        offset += sizes[tag] + 1
    if raw[0] != 0x35 or offset != len(raw) or tag != 0x39:
        raise ValueError("incomplete Slippi stream")
    return result


def reduce_pass_movement(root: Path) -> None:
    for data in archived_replays(root):
        for row in movement_runs(data):
            print(json.dumps(row, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    reduce_pass_movement(parser.parse_args().root)
