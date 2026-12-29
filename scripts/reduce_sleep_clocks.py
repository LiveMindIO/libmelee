"""Print contiguous Sleep and grounded Bind runs from the archived Slippi directory."""

import argparse
import json
import struct
from pathlib import Path

from reduce_capture_clocks import archived_replays


def sleep_runs(data: bytes, ordinal: int) -> list[list[int]]:
    raw = memoryview(data)[15 : 15 + int.from_bytes(data[11:15], "big")]
    offset = raw[1] + 1
    sizes = dict(struct.iter_unpack(">BH", raw[2:offset]))
    previous: dict[tuple[int, int], tuple[int, int, int]] = {}
    runs: dict[tuple[int, int], list[int]] = {}
    result: list[list[int]] = []
    tag = raw[0]
    while offset < len(raw):
        tag = raw[offset]
        if tag == 0x38:
            frame, port, follower, fighter, motion = struct.unpack_from(">iBBBH", raw, offset + 1)
            key = port, follower
            if key in runs or 297 <= motion <= 300:
                last, kind, prior = previous[key]
                if last + 1 != frame or kind != fighter or follower != int(fighter == 11):
                    raise ValueError("discontinuous reaction")
                if key in runs and prior != motion:
                    runs.pop(key)[6] = motion
            if 297 <= motion <= 300:
                prior = previous[key][2]
                (counter,) = struct.unpack_from(">f", raw, offset + 0x22)
                (hitlag,) = struct.unpack_from(">f", raw, offset + 0x49)
                if sizes[tag] < 0x4C or raw[offset + 0x2F] or not counter.is_integer() or not hitlag.is_integer():
                    raise ValueError("expected grounded reaction and integral counters")
                if prior != motion:
                    runs[key] = [ordinal, frame, port + 1, fighter, prior, motion, -1, int(hitlag)]
                    result.append(runs[key])
                row = runs[key]
                if hitlag != max(0, row[7] - (frame - row[1])):
                    raise ValueError("cannot reduce hitlag to an initial countdown")
                row.append(int(counter))
            previous[key] = frame, fighter, motion
        offset += sizes[tag] + 1
    if runs or raw[0] != 0x35 or offset != len(raw) or tag != 0x39:
        raise ValueError("incomplete Slippi stream")
    return result


def reduce_sleep_clocks(root: Path) -> None:
    for ordinal, data in enumerate(archived_replays(root)):
        for row in sleep_runs(data, ordinal):
            print(json.dumps(row, separators=(",", ":")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    reduce_sleep_clocks(parser.parse_args().root)
