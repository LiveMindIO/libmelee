"""Reduce five checksummed Pikachu runs to collision clocks and ordered callbacks."""

import argparse
import hashlib
import json
from itertools import pairwise
from pathlib import Path

DOLPHIN = "bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46"
# Subdirectory, run, digest, first retained tick per port, number of ticks.
RUNS = (
    ("pika", "quick", "c2463b555624cb585d9ee992e38bb8767c10f712f15e5e594e180928e3bb06a7", (151, 160), 32),
    ("pika-ground", "ground2", "0484c26bfb134ce1aff8e825db3099c6e580dcc46227b717f94e3e2d1f2afc97", (191,), 32),
    ("pika", "skull2", "c76d25afb147a69c44b02d937256bd76ee42a3da369eee517a1cf8d74dac55d6", (164, 173), 41),
    ("pika", "thunder", "54502a697001a3e4d80e38155b1cd431368f36effe2510f818ca513f8cb44dfd", (188, 204), 34),
    ("pika-air", "sky", "7a99b92db9715fa51cc02a474b8ae1d85c235992c7e654cb9ce0d7c155c03ba4", (220, 227), 34),
)
PASSES = ("collision", "apply", "late")
CALLBACKS = {
    "motion": "next", "create": None, "clear": None, "relative": "wait", "absolute": "wait", "set_damage": "base",
}


def load(path: Path, digest: str):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected trace: {path.name}")
    rows = [json.loads(line) for line in data.splitlines()]
    disc, build = rows[:2]
    if (disc["disc"], disc["revision"], build["dolphin_sha256"], build["fighters"]) != ("GALE01", 2, DOLPHIN, [12, 12]):
        raise ValueError("wrong build or fighters")
    if [r["event"] for r in rows[-2:]] != ["end", "reaped"]:
        raise ValueError("incomplete trace")
    stops = [r for r in rows if "seq" in r]
    if any(a["seq"] >= b["seq"] or a["tick"] > b["tick"] for a, b in pairwise(stops)):
        raise ValueError("unordered stops")
    return stops


def reduce_tick(run: str, port: int, tick: int, rows):
    passes = [r for r in rows if r["event"] in PASSES]
    if tuple(r["event"] for r in passes) != PASSES or passes[0]["receiver"] != 3 - port:
        raise ValueError(f"missing or unordered pass: {run}:{port}:{tick}")
    first = passes[0]
    keys = ("motion", "dat", "anim", "script", "speed", "timer", "air", "xy", "hits", "geom")
    if any(r[k] != first[k] for r in passes[1:] for k in keys):
        raise ValueError("passes disagree")
    if first["kind"] != 12 or any(first[k] for k in ("lag", "pending", "percent")):
        raise ValueError("unexpected fighter state")
    events = []
    for row in rows:
        tag = row["event"]
        if tag in CALLBACKS:
            argument = CALLBACKS[tag]
            events.append([row["seq"], tag, row["motion"], row["anim"], row[argument] if argument else None])
    return {
        "run": run,
        "port": port,
        "tick": tick,
        "passes": [r["seq"] for r in passes],
        "events": events,
        **{k: first[k] for k in keys},
    }


def extract(directory: Path):
    for folder, run, digest, starts, count in RUNS:
        stops = load(directory / folder / f"{run}.jsonl", digest)
        for port, start in enumerate(starts, 1):
            by_tick = {tick: [] for tick in range(start, start + count)}
            for row in stops:
                if row.get("port") == port and row["tick"] in by_tick:
                    by_tick[row["tick"]].append(row)
            for tick, rows in by_tick.items():
                yield reduce_tick(run, port, tick, rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    records = list(extract(parser.parse_args().directory))
    for record in records:
        print(json.dumps(record, allow_nan=False, separators=(",", ":")))
