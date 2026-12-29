"""Print contiguous numeric capture runs from the archived Slippi directory."""

import argparse
import hashlib
import json
import struct
from collections.abc import Iterator
from pathlib import Path

CORPUS = "050d6cfb06d102fbea34fe1644f4e55724472eea8b8a26187cb2e59f69270503"


def capture_runs(data: bytes, ordinal: int) -> list[list[int]]:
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
            if motion == 218 or 223 <= motion <= 230:
                last, kind, prior = previous[key]
                (counter,) = struct.unpack_from(">f", raw, offset + 34)
                if last + 1 != frame or kind != fighter or follower != int(fighter == 11) or not counter.is_integer():
                    raise ValueError("discontinuous capture or fractional counter")
                if prior != motion:
                    runs[key] = [ordinal, frame, port + 1, fighter, prior, motion]
                    result.append(runs[key])
                runs[key].append(int(counter))
            previous[key] = frame, fighter, motion
        offset += sizes[tag] + 1
    if raw[0] != 0x35 or offset != len(raw) or tag != 0x39:
        raise ValueError("incomplete Slippi stream")
    return result


def archived_replays(root: Path) -> Iterator[bytes]:
    sources = sorted((p.with_suffix(".sha256").read_text(), p) for p in root.glob("*.slp"))
    if len(sources) != 22 or hashlib.sha256("".join(digest for digest, _ in sources).encode()).hexdigest() != CORPUS:
        raise ValueError("expected the 22 archived replays")
    for digest, path in sources:
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("replay hash mismatch")
        yield data


def reduce_capture_clocks(root: Path) -> None:
    for ordinal, data in enumerate(archived_replays(root)):
        for row in capture_runs(data, ordinal):
            print(json.dumps(row, separators=(",", ":")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    reduce_capture_clocks(parser.parse_args().root)
