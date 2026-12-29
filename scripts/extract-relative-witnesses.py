"""Reduce the pinned offline GALE01r2 rapid-jab trace to numeric JSONL on stdout.

Rows: fighter, motion, elapsed since entry, tick, raw animation, dispatch,
relative wait (or []), collision, enabled [ID, state, base damage] triples.
Samples: [sequence, timer, command byte offset from the first loop dispatch].
Dispatch adds the prior script clock; relative wait adds its operand.
"""

import argparse
import hashlib
import json
import sys
from collections.abc import Iterator
from itertools import groupby, pairwise
from pathlib import Path
from typing import TypedDict

TRACE = "88c89e3ae4e7866a22cc3935fc2fef6bccc49b59a5252421c49649f4bfa4d376"
ORDER = (("collision", 2), ("collision", 1), ("apply", 1), ("apply", 2), ("late", 1), ("late", 2))
WINDOWS = ((1, 16, 48, 169, 357), (2, 24, 343, 161, 359))


class Arguments(TypedDict, total=False):
    wait: int
    id: int
    base: int
    next: int
    receiver: int


class Sample(Arguments):
    event: str
    port: int
    kind: int
    motion: int
    dat: int
    seq: int
    tick: int
    anim: float
    script: float
    speed: float
    timer: float
    cmd: int
    air: int
    hits: list[tuple[int, int, int, float]]


def load(path: Path) -> list[Sample]:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != TRACE:
        raise ValueError("unexpected relative.jsonl SHA-256")
    rows = [json.loads(line) for line in data.splitlines()]
    if rows[0] != {"event": "isolated", "disc": "GALE01", "revision": 2, "readonly": True, "unix_only": True}:
        raise ValueError("wrong disc or isolation")
    if rows[2]["fighters"] != [16, 24] or rows[2]["scenario"] != ["relative"]:
        raise ValueError("wrong fighters or scenario")
    if rows[-2:] != [{"event": "end", "tick": 374, "stops": 3970}, {"event": "reaped", "status": -9}]:
        raise ValueError("incomplete capture")
    stops = [r for r in rows if "seq" in r]
    if any(a["seq"] >= b["seq"] for a, b in pairwise(stops)):
        raise ValueError("unordered stops")
    samples: list[Sample] = []
    groups = groupby(stops, key=lambda r: r["tick"])
    for expected, (tick, group) in zip(range(150, 375), groups, strict=True):
        before, *events = group
        if (tick, before["event"], before["vs"]) != (expected, "before", tick - 123):
            raise ValueError("missing tick boundary")
        if tick == 374:
            if events or before["seq"] != 3970:
                raise ValueError("wrong final boundary")
            continue
        if tuple((r["event"], r["port"]) for r in events[-6:]) != ORDER:
            raise ValueError(f"wrong pass order at {tick}")
        for r in events:
            if r["scene_counter"] != tick or r["vs"] != before["vs"] or r["percent"] or r["pending"] or r["lag"]:
                raise ValueError(f"unexpected clock or contact at {tick}")
            samples.append(r)
    return samples


def sample(row: Sample, origin: int) -> list[float]:
    offset = row["cmd"] - origin
    if offset % 4 or abs(offset) > 256:
        raise ValueError("unexpected command displacement")
    return [row["seq"], row["timer"], offset]


def window(samples: list[Sample], port: int, fighter: int, motion: int, start: int, end: int) -> Iterator[bytes]:
    player = [r for r in samples if r["port"] == port]
    changes = [(r["tick"], r["motion"], r.get("next")) for r in player if r["event"] == "motion"]
    if (start, motion - 1, motion) not in changes or (end, motion, motion + 1) not in changes:
        raise ValueError("missing loop entry or exit")
    loop = [r for r in player if r["motion"] == motion]
    if any((r["kind"], r["dat"], r["speed"], r["air"]) != (fighter, 50, 1, 0) for r in loop):
        raise ValueError("unexpected loop or playback")
    if loop[0]["event"] != "dispatch":
        raise ValueError("missing entry dispatch")
    origin = loop[0]["cmd"]
    groups = groupby(loop, key=lambda r: r["tick"])
    for expected, (tick, group) in zip(range(start, end + 1), groups, strict=True):
        rows = list(group)
        if tick != expected:
            raise ValueError("noncontiguous loop")
        if tick == end:
            if [r["event"] for r in rows] != ["advance", "dispatch", "clear", "disable", "relative", "motion"]:
                raise ValueError("expected final clear before motion change")
            continue
        *commands, grab, collision, apply, late = rows
        if [r["event"] for r in rows[-4:]] != ["grab_process", "collision", "apply", "late"]:
            raise ValueError(f"missing collision at {tick}")
        if collision.get("receiver") != 3 - port or collision["anim"] != collision["script"]:
            raise ValueError("wrong receiver or script clock")
        for r in (grab, apply, late):
            if (r["anim"], r["timer"], r["cmd"], r["hits"]) != (
                collision["anim"],
                collision["timer"],
                collision["cmd"],
                collision["hits"],
            ):
                raise ValueError(f"passes disagree at {tick}")
        (dispatch,) = (r for r in commands if r["event"] == "dispatch")
        if dispatch["anim"] != collision["anim"] or not (
            collision["anim"].is_integer() and dispatch["script"].is_integer()
        ):
            raise ValueError("inconsistent animation")
        waits = [r for r in commands if r["event"] == "relative"]
        wait: list[float] = []
        if waits:
            (relative,) = waits
            if "wait" not in relative or relative["anim"] != collision["anim"]:
                raise ValueError("invalid wait")
            wait = [*sample(relative, origin), relative["wait"]]
        hits: list[list[int]] = []
        for slot, state, base, damage in collision["hits"]:
            if state not in (2, 3) or base != damage:
                raise ValueError("unexpected hitbox state or damage")
            hits.append([slot, state, base])
        writes = [(r.get("id"), r.get("base")) for r in commands if r["event"] == "set_damage"]
        if writes != [(i, base) for i, state, base in hits if state == 2]:
            raise ValueError("damage writes disagree with new slots")
        record = [
            collision["kind"],
            collision["motion"],
            tick - start,
            tick,
            int(collision["anim"]),
            [*sample(dispatch, origin), int(dispatch["script"])],
            wait,
            sample(collision, origin),
            hits,
        ]
        yield json.dumps(record, allow_nan=False, separators=(",", ":")).encode("ascii") + b"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="Complete relative.jsonl capture")
    samples = load(parser.parse_args().trace)
    sys.stdout.buffer.write(b"".join(row for args in WINDOWS for row in window(samples, *args)))
