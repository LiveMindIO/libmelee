"""Reduce independent launch and Thunder captures to contiguous counter spans."""

import argparse
import json
from itertools import groupby, pairwise
from pathlib import Path

from recording_witness import compare, controls, load, packets

# Native stem, fighter, matching recording. Only the second long trace took the recorded branch.
RUNS = (
    ("skull", 23, "skull"),
    ("pikaskull", 12, "pikaskull"),
    ("thunder", 23, "thunder"),
    ("pikathunder", 12, "pikathunder"),
    ("missile", 17, "missile"),
    ("missilefull2", 17, "missilefull"),
    ("missilefull", 17, None),
)
PASSES = ("collision", "apply", "late")
FIELDS = (
    "kind",
    "motion",
    "dat",
    "anim",
    "script",
    "speed",
    "timer",
    "charge",
    "air",
    "xy",
    "hits",
    "geom",
    "percent",
    "pending",
    "lag",
)


def collisions(stops, before, fighter: int, port: int):
    groups = groupby(stops, key=lambda r: r["tick"])
    for (actual, group), following in zip(groups, before[1:], strict=True):
        tick = following["tick"] - 1
        rows = list(group)
        passes = [r for r in rows if r["event"] in PASSES]
        if tick != actual or tuple(r["event"] for r in passes) != PASSES or rows[-3:] != passes:
            raise ValueError(f"incomplete or unordered passes: {port}:{tick}")
        first = passes[0]
        if first["kind"] != fighter or first["receiver"] != 3 - port or first["speed"] != 1:
            raise ValueError("unexpected fighter or animation rate")
        if any(r["vs"] != tick - 123 for r in passes) or any(r[k] != first[k] for r in passes[1:] for k in FIELDS):
            raise ValueError("collision, apply and late disagree")
        if any(first[k] != v for k, v in following["players"][port - 1].items()):
            raise ValueError("next tick does not resume from the late sample")
        if first["lag"] or first["pending"] or any(r["event"] == "process" for r in rows):
            raise ValueError("expected a whiff")
        if any(int(first[k]) != first[k] for k in ("anim", "script", "percent")):
            raise ValueError("fractional sample cannot be represented")
        if [g[0] for g in first["geom"]] != [h[0] for h in first["hits"]]:
            raise ValueError("slot geometry mismatch")
        if first["hits"]:
            ((slot, state, damage, effective),) = first["hits"]
            if slot != 0 or state not in (2, 3) or damage != effective:
                raise ValueError("unexpected capsule")
        yield first


def spans(rows, posts):
    """Split at every motion, slot or percent change, wrap and break in unit-rate progression."""

    def recorded(r):
        return posts[r["port"], r["vs"]]["parsed"] if posts else None

    def signature(r):
        tick = r["tick"]
        parsed = recorded(r)
        clocks = r["anim"] - tick, r["script"] - tick, None if parsed is None else parsed - tick
        return clocks, r["motion"], r["air"], r["hits"], r["percent"]

    for _, group in groupby(rows, key=signature):
        span = list(group)
        r = span[0]
        state, damage = r["hits"][0][1:3] if r["hits"] else (0, 0)
        clocks = int(r["anim"]), int(r["script"]), recorded(r)
        yield [r["tick"], len(span), r["motion"], *clocks, r["air"], state, damage, int(r["percent"])]


def reduce_port(stops, before, posts, fighter: int, port: int):
    rows = list(collisions(stops, before, fighter, port))
    (create,) = (r for r in stops if r["event"] == "create")
    tick = create["tick"]
    writes = [r for r in stops if r["event"] == "set_damage"]
    if any(r["id"] or r["tick"] != tick or r["motion"] != create["motion"] for r in writes):
        raise ValueError("unexpected damage write")
    (change,) = (r for r in stops if r["event"] == "motion" and r["tick"] == tick)
    index = tick - rows[0]["tick"]
    active = rows[index]
    if not active["hits"] or not writes or active["hits"][0][2] != writes[-1]["base"]:
        raise ValueError("damage write did not reach collision")
    thunder = create["motion"] in (361, 365)
    if thunder:
        order = [change, create, *writes]
    else:
        (transfer,) = (r for r in stops if r["event"] in ("seek", "update_cmd"))
        order = [create, *writes, change, transfer]
        if (
            transfer["event"] != ("update_cmd" if fighter == 17 else "seek")
            or change["motion"] != create["motion"]
            or (transfer["tick"], transfer["motion"]) != (tick, active["motion"])
            or any(r["anim"] != active["anim"] for r in order)
            or change["hits"] != transfer["hits"]
            or transfer["hits"] != [[0, 1, *active["hits"][0][2:]]]
            or any(r["charge"] != create["charge"] for r in rows if r["motion"] >= 341)
        ):
            raise ValueError("launch lost the release clock, slot or charge")
    if change["next"] != active["motion"] or any(a["seq"] >= b["seq"] for a, b in pairwise([*order, active])):
        raise ValueError("unexpected activation order")
    (radius,) = {r["geom"][0][2] for r in rows if r["hits"]}
    result = {
        "spans": list(spans(rows, posts)),
        "create": [tick, create["motion"], create["anim"], [r["base"] for r in writes]],
        "radius": radius,
        "disable": [[r["tick"], r["motion"], r["anim"]] for r in stops if r["event"] == "disable"],
    }
    if thunder:
        (clear,) = (r for r in stops if r["event"] == "clear")
        (disable,) = (r for r in stops if r["event"] == "disable")
        empty = rows[index + 9]
        if (
            clear["tick"] != disable["tick"]
            or clear["tick"] != empty["tick"]
            or not clear["seq"] < disable["seq"] < empty["seq"]
            or clear["motion"] != active["motion"]
            or empty["hits"]
        ):
            raise ValueError("Thunder must clear and disable before the first empty collision pass")
        result["clear"] = clear["tick"]
        result["dy"] = [b["xy"][1] - a["xy"][1] for a, b in pairwise(rows[index - 1 : index + 10])]
    else:
        result["charge"] = create["charge"]
        result["dx"] = active["xy"][0] - rows[index - 1]["xy"][0]
    return result


def extract(root: Path):
    for name, fighter, source in RUNS:
        trace = load(root, f"side-probes/{name}", fighter=fighter, recording=False, scenario=source)
        stops = [r for r in trace if "seq" in r]
        if any(a["seq"] >= b["seq"] or a["tick"] > b["tick"] for a, b in pairwise(stops)):
            raise ValueError("unordered trace")
        before = [r for r in stops if r["event"] == "before"]
        if [r["tick"] for r in before] != list(range(150, trace[-2]["tick"] + 1)):
            raise ValueError("incomplete pre-tick window")
        posts = {}
        alignment = None
        if source:
            recording = load(root, f"side-post/{source}", fighter=fighter, recording=True)
            posts = packets(recording, fighter)
            alignment = compare(trace, recording, posts)
        else:
            ordinary = load(root, "side-probes/missilefull2", fighter=fighter, recording=False, scenario="missilefull")
            if controls(trace) != controls(ordinary):
                raise ValueError("misfire and ordinary launch used different inputs or probes")
        yield {
            "run": name,
            "fighter": fighter,
            "alignment": alignment,
            "ports": [reduce_port([r for r in stops if r.get("port") == p], before, posts, fighter, p) for p in (1, 2)],
            "halo": [
                [p, f, posts[p, f - 1]["motion"], posts[p, f - 1]["raw"], r["parsed"]]
                for (p, f), r in sorted(posts.items())
                if r["motion"] == 13 and r["raw"] == 0
            ],
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    for record in extract(parser.parse_args().archive):
        print(json.dumps(record, separators=(",", ":"), allow_nan=False))
