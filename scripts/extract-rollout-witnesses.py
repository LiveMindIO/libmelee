"""Compare separate Rollout collision traces and finalized Slippi recordings."""

import argparse
import json
from itertools import groupby, pairwise
from pathlib import Path

from recording_witness import compare, load, packets

TRACES = {
    "original": "offline/roll",
    "mirror": "cross/mirror",
    "hit": "rollout/hit",
    "loft": "turn/loft",
    "end": "turn/end",
    "turn": "turn/turn",
    "roll": "turn/roll",
    "edge": "cross/edge",
}


def compare_parsers(baseline, posts):
    changed = zeros = 0
    for key, current in posts.items():
        previous = baseline[key]
        if previous != {**current, "parsed": previous["parsed"]}:
            raise ValueError(f"native packet fields changed at {key}")
        delta = current["parsed"] - previous["parsed"]
        if delta != int(current["motion"] in (35, 244, 349, 350, 351, 352, 353, 357, 358, 359, 360, 361, 362)):
            raise ValueError(f"unexpected parser change at {key}")
        changed += delta
        zeros += int(delta and previous["parsed"] == 0)
    return [len(posts), changed, zeros]


def segments(posts, port):
    samples = [posts[port, frame] for frame in range(-123, 401)]
    for motion, group in groupby(samples, key=lambda r: r["motion"]):
        if not 346 <= motion <= 362:
            continue
        span = list(group)
        raw = [r["raw"] for r in span]
        if any(t != int(t) for t in raw) or len({b - a for a, b in pairwise(raw)}) > 1:
            raise ValueError("cannot represent this span with a single rate")
        step = int(raw[1] - raw[0]) if len(raw) > 1 else 0
        if any(r["parsed"] != span[0]["parsed"] + i * step for i, r in enumerate(span)):
            raise ValueError("nonlinear public counter")
        yield [port, span[0]["frame"], len(span), motion, int(raw[0]), step, span[0]["parsed"]]


def adjacent_moves(posts, port):
    samples = [posts[port, frame] for frame in range(-123, 401)]
    for motion, group in groupby(samples, key=lambda r: r["motion"]):
        if motion not in (35, 244):
            continue
        span = list(group)
        frame = span[0]["frame"]
        raw = [r["raw"] for r in span]
        if any(r["parsed"] != r["raw"] + 1 for r in span):
            raise ValueError("wrong adjacent movement counter")
        yield [port, frame, posts[port, frame - 1]["motion"], motion, raw]


def collisions(trace, port):
    def signature(row):
        return row["motion"], [h[0] for h in row["hits"]], next((h[2] for h in row["hits"] if h[0] == 0), None)

    rows = [r for r in trace if r["event"] == "collision" and r["port"] == port]
    for (motion, slots, damage), group in groupby(rows, key=signature):
        if motion not in (350, 351, 358, 362):
            continue
        span = list(group)
        for i, r in enumerate(span):
            if r["tick"] != span[0]["tick"] + i or r["vs"] != r["tick"] - 123 or r["anim"] != 0 or r["speed"] != 0:
                raise ValueError("non-contiguous or advancing release")
        yield [port, span[0]["tick"], len(span), motion, slots, damage]


def air_geometry(trace):
    points = []
    for r in trace:
        if r["event"] == "collision" and r["motion"] == 358:
            (slot,) = (g for g in r["geom"] if g[0] == 0)
            points.append((slot[2], slot[3] - r["xy"][0], slot[4] - r["xy"][1]))
    if not points:
        return []
    return [len(points), *[[min(axis), max(axis)] for axis in zip(*points, strict=True)]]


def extract(root: Path):
    for name, source in TRACES.items():
        trace = load(root, source, fighter=15, recording=False)
        recording = load(root, f"puff-post/{name}", fighter=15, recording=True)
        posts = packets(recording, 15)
        folder = "cross-record" if name in ("edge", "mirror") else "record"
        baseline = load(root, f"{folder}/{name}", fighter=15, recording=True)
        original = packets(baseline, 15)
        alignment = compare(trace, recording, posts)
        if compare(trace, baseline, original) != alignment:
            raise ValueError("different baseline alignment")
        row = {
            "run": name,
            "alignment": alignment,
            "comparison": compare_parsers(original, posts),
            "post": [span for port in (1, 2) for span in segments(posts, port)],
            "movement": [span for port in (1, 2) for span in adjacent_moves(posts, port)],
            "collision": [span for port in (1, 2) for span in collisions(trace, port)],
            "air_geometry": air_geometry(trace),
        }
        if name == "hit":
            (accepted,) = (r for r in trace if r["event"] == "process_result" and r["result"])
            tick = accepted["tick"]
            events = [r for r in trace if r.get("tick") == tick]
            (change,) = (r for r in events if r["event"] == "motion" and r["port"] == 1)
            (damage,) = (r for r in events if r["event"] == "damage" and r["port"] == 2)
            if not accepted["seq"] < change["seq"] < damage["seq"] or (accepted["port"], accepted["target"]) != (1, 2):
                raise ValueError("unexpected contact order")
            victim = posts[2, tick - 123]
            if accepted["opponent"]["pending"] != victim["percent"] - posts[2, tick - 124]["percent"]:
                raise ValueError("contact does not explain the percent delta")
            row["contact"] = [
                tick,
                accepted["motion"],
                accepted["id"],
                change["next"],
                damage["pending"],
                posts[1, tick - 123]["motion"],
                victim["motion"],
                victim["percent"],
            ]
        yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Root of the verified offline trace archive")
    for record in extract(parser.parse_args().archive):
        print(json.dumps(record, separators=(",", ":"), allow_nan=False))
