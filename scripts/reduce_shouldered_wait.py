"""Print numeric ShoulderedWait runs paired with same-frame DK POSTs."""

import argparse
import json
import struct
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

from scripts.reduce_capture_clocks import archived_replays


class Wait(NamedTuple):
    start: int
    victim_port: int
    fighter: int
    carrier_port: int
    victim_before: int
    carrier_before: int
    victim_after: int
    carrier_after: int
    motions: list[int]
    raw: list[float]


def wait_runs(data: bytes) -> Iterator[Wait]:
    raw = memoryview(data)[15 : 15 + int.from_bytes(data[11:15], "big")]
    offset = raw[1] + 1
    sizes = dict(struct.iter_unpack(">BH", raw[2:offset]))
    posts: dict[tuple[int, int, int], tuple[int, int, float]] = {}
    tag = raw[0]
    while offset < len(raw):
        tag = raw[offset]
        if tag == 0x38:
            frame, port, follower, fighter, motion, counter = struct.unpack_from(">iBBBH24xf", raw, offset + 1)
            key = frame, port, follower
            if key in posts:
                raise ValueError("ambiguous duplicate POST")
            posts[key] = fighter, motion, counter
        offset += sizes[tag] + 1
    if raw[0] != 0x35 or offset != len(raw) or tag != 0x39:
        raise ValueError("incomplete Slippi stream")

    for (start, port, follower), (fighter, motion, _) in posts.items():
        if motion != 266:
            continue
        prior = posts[start - 1, port, follower][1]
        if prior == 266:
            continue
        if port not in (0, 1) or follower != int(fighter == 11):
            raise ValueError("unexpected victim port or follower")
        carrier = 1 - port
        motions: list[int] = []
        counters: list[float] = []
        frame = start
        while posts[frame, port, follower][1] == 266:
            kind, _, counter = posts[frame, port, follower]
            dk, action, _ = posts[frame, carrier, 0]
            if kind != fighter or dk != 3:
                raise ValueError("unpaired ShoulderedWait")
            motions.append(action)
            counters.append(counter)
            frame += 1
        yield Wait(
            start,
            port + 1,
            fighter,
            carrier + 1,
            prior,
            posts[start - 1, carrier, 0][1],
            posts[frame, port, follower][1],
            posts[frame, carrier, 0][1],
            motions,
            counters,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    for replay in archived_replays(parser.parse_args().root):
        for run in wait_runs(replay):
            print(json.dumps(run, separators=(",", ":")))
