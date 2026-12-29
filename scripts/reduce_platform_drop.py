"""Reduce the pinned offline replay directory to numeric platform-drop windows.

Each line: [count, fighter, prior, entry, next]. Each observation contains
[PRE motion, POST motion, raw animation counter, airborne flag].
"""

import argparse
import hashlib
import json
import struct
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

import ubjson

CORPUS = "050d6cfb06d102fbea34fe1644f4e55724472eea8b8a26187cb2e59f69270503"
DROP = 244


class Observation(NamedTuple):
    pre: int
    motion: int
    raw: float
    air: int


class Sample(NamedTuple):
    frame: int
    fighter: int
    observation: Observation


Window = tuple[int, Observation, Observation, Observation]


def reduce_game(data: bytes) -> tuple[int, int, Counter[Window]]:
    game = ubjson.loadb(data)
    raw: bytes = game["raw"]
    last: int = game["metadata"]["lastFrame"]
    if not raw or raw[0] != 53 or len(raw) != int.from_bytes(data[11:15], "big"):
        raise ValueError("invalid raw extent")
    offset = raw[1] + 1
    sizes: dict[int, int] = dict(struct.iter_unpack(">BH", raw[2:offset]))
    if (sizes[55], sizes[56], sizes[60]) != (66, 84, 8):
        raise ValueError("unexpected PRE, POST or bookend layout")
    if raw[offset] != 54:
        raise ValueError("missing GAME_START")
    offset += sizes[54] + 1
    while offset < len(raw) and raw[offset] == 16:
        offset += sizes[16] + 1
    frame = -123
    active = False
    pending: dict[tuple[int, int], int] = {}
    posts: set[tuple[int, int]] = set()
    streams: dict[tuple[int, int], list[Sample]] = defaultdict(list)
    while offset < len(raw):
        tag = raw[offset]
        end = offset + 1 + sizes[tag]
        if end > len(raw):
            raise ValueError("truncated event")
        if tag == 58:
            if active or struct.unpack_from(">i", raw, offset + 1) != (frame,):
                raise ValueError("nonconsecutive frame start")
            active = True
        elif tag in (55, 56):
            tick, port, follower = struct.unpack_from(">iBB", raw, offset + 1)
            key = port, follower
            if not active or tick != frame or key in posts or port > 1 or follower > 1:
                raise ValueError("unexpected player update")
            if tag == 55:
                if key in pending:
                    raise ValueError("duplicate PRE")
                pending[key] = struct.unpack_from(">H", raw, offset + 11)[0]
            else:
                fighter, motion = struct.unpack_from(">BH", raw, offset + 7)
                counter = struct.unpack_from(">f", raw, offset + 34)[0]
                sample = Observation(pending.pop(key), motion, counter, raw[offset + 47])
                streams[key].append(Sample(frame, fighter, sample))
                posts.add(key)
        elif tag == 60:
            if not active or pending or not {(0, 0), (1, 0)} <= posts:
                raise ValueError("incomplete frame")
            if struct.unpack_from(">ii", raw, offset + 1) != (frame, frame):
                raise ValueError("unfinalized frame")
            posts.clear()
            active = False
            frame += 1
        elif tag == 57:
            if active or frame != last + 1 or end != len(raw) or raw[offset + 1] not in (1, 2):
                raise ValueError("invalid GAME_END")
            break
        elif not active or tag not in (59, 63, 65):
            raise ValueError("unexpected event")
        offset = end
    else:
        raise ValueError("missing GAME_END")

    windows: Counter[Window] = Counter()
    for samples in streams.values():
        for index, current in enumerate(samples):
            if current.observation.motion != DROP:
                continue
            if not index or samples[index - 1].frame != current.frame - 1:
                raise ValueError("missing previous POST")
            prior = samples[index - 1]
            if prior.fighter == current.fighter and prior.observation.motion == DROP:
                continue
            if index + 1 == len(samples) or samples[index + 1].frame != current.frame + 1:
                raise ValueError("missing next POST")
            following = samples[index + 1]
            if not prior.fighter == current.fighter == following.fighter:
                raise ValueError("fighter changed during drop")
            windows[current.fighter, prior.observation, current.observation, following.observation] += 1
    return last + 124, sum(map(len, streams.values())), windows


def reduce_corpus(directory: Path) -> Counter[Window]:
    paths = list(directory.glob("*.slp"))
    hashes = [p.with_suffix(".sha256").read_text() for p in paths]
    if len(paths) != 22 or hashlib.sha256("".join(sorted(hashes)).encode()).hexdigest() != CORPUS:
        raise ValueError("wrong replay corpus")
    totals: Counter[Window] = Counter()
    frames = pairs = games_with_drops = 0
    for path, expected in zip(paths, hashes, strict=True):
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("replay hash mismatch")
        count, players, windows = reduce_game(data)
        frames += count
        pairs += players
        games_with_drops += bool(windows)
        totals.update(windows)
    if (frames, pairs, games_with_drops) != (207972, 450975, 3):
        raise ValueError("unexpected replay coverage")
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    for window, count in sorted(reduce_corpus(parser.parse_args().directory).items()):
        print(json.dumps([count, *window], allow_nan=False))
