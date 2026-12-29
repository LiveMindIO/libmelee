"""Reduce five checksummed GALE01r2 runs to ordered, disc-free collision clocks."""

import argparse
import hashlib
import json
from itertools import groupby, pairwise
from pathlib import Path

DOLPHIN = "bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46"
# Fighter kind, exclusive end tick, final stop, reap status, trace SHA-256.
RUNS = {
    "cutter": (4, 251, 1725, -9, "b5cf99024a6539334e6576d6326217a6bb61852c33b5678da898dd9416b8a2fa"),
    "punch": (3, 245, 1608, 0, "6cb7af0cf16cf7b91165bf08838fd207a3750a461e9b0656fc78f1279d2dd91c"),
    "screw": (13, 225, 1554, 0, "d22936989bba2e54077a5ceb68f5f0bfaa2575da5af3cf748a2c99e1377d8898"),
    "punch-delayed": (3, 245, 1610, -9, "9535f708d5ef675542ec53da49f14b8a6430d7b59fca7b139c12f4ec92cbd833"),
    "spin": (6, 225, 1373, 0, "e1325d8a2e067ecf524e15458728d22c9c87deadac4a610460a0ef9c59528aec"),
}
RECHECK_P2 = {"punch-delayed": range(176, 196), "spin": range(160, 225)}
NEUTRAL, JUMP, SPECIAL, UP, DOWN = (), ("X",), ("B",), ("B", 0.5, 1), ("B", 0.5, 0)
PUNCH_START = (
    (150, 1, SPECIAL),
    (150, 2, JUMP),
    (154, 1, NEUTRAL),
    (160, 2, NEUTRAL),
    (164, 2, JUMP),
    (168, 2, NEUTRAL),
)
UP_SPECIALS = ((150, 1, UP), (150, 2, JUMP), (154, 1, NEUTRAL), (160, 2, UP), (164, 2, NEUTRAL))
INPUTS = {
    "cutter": (
        (150, 1, UP),
        (150, 2, JUMP),
        (154, 1, NEUTRAL),
        (159, 2, NEUTRAL),
        (167, 2, JUMP),
        (171, 2, NEUTRAL),
        (182, 2, DOWN),
        (188, 2, NEUTRAL),
    ),
    "punch": (*PUNCH_START, (170, 2, SPECIAL), (174, 2, NEUTRAL)),
    "punch-delayed": (*PUNCH_START, (176, 2, SPECIAL), (180, 2, NEUTRAL)),
    "screw": UP_SPECIALS,
    "spin": UP_SPECIALS,
}
PROCESSED = {NEUTRAL: [0, 0, 0], JUMP: [1024, 0, 0], SPECIAL: [512, 0, 0], UP: [66048, 0, 1], DOWN: [131584, 0, -1]}
PASSES = ("collision", "apply", "late")
ORDER = (("collision", 2), ("collision", 1), ("apply", 1), ("apply", 2), ("late", 1), ("late", 2))
COMMANDS = {"motion", "absolute", "relative", "create", "set_damage", "clear", "disable", "update_cmd"}
FIELDS = ("motion", "dat", "anim", "script", "speed", "timer", "air", "xy", "input", "hits")


def load(directory: Path, run: str):
    kind, end, final, status, digest = RUNS[run]
    scenario = run.removesuffix("-delayed")
    data = (directory / f"{scenario}.jsonl").read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected trace: {run}")
    rows = [json.loads(line) for line in data.splitlines()]
    disc, build = rows[:2]
    if disc != {"event": "isolated", "disc": "GALE01", "revision": 2, "readonly": True, "unix_only": True}:
        raise ValueError("unexpected disc or isolation")
    if build != {"event": "build", "dolphin_sha256": DOLPHIN, "fighters": [kind, kind], "scenario": [scenario]}:
        raise ValueError("wrong build, fighters or scenario")
    (check,) = (r for r in rows if r["event"] == "disc_check")
    required = COMMANDS | set(PASSES) | {"tick", "advance", "dispatch"}
    if check["bytes_per_site"] != 16 or len(check["sites"]) != 42 or not required <= check["sites"].keys():
        raise ValueError("incomplete retail probe check")
    requests = tuple((r["tick"], r["port"], tuple(r["request"])) for r in rows if r["event"] == "input")
    if requests != INPUTS[run] or [r["tick"] for r in rows if r["event"] == "origin"] != [150]:
        raise ValueError("wrong controls or origin")
    if rows[-2:] != [{"event": "end", "tick": end, "stops": final}, {"event": "reaped", "status": status}]:
        raise ValueError("unexpected termination")
    stops = [r for r in rows if "seq" in r]
    if any(a["seq"] >= b["seq"] or a["tick"] > b["tick"] for a, b in pairwise(stops)):
        raise ValueError("unordered stops")
    ticks = {tick: list(group) for tick, group in groupby(stops, key=lambda r: r["tick"])}
    if list(ticks) != list(range(150, end + 1)) or len(ticks[end]) != 1 or stops[-1]["seq"] != final:
        raise ValueError("incomplete tick window")
    for tick, group in ticks.items():
        before = group[0]
        if before["event"] != "before" or before["k"] != tick - 150 or before["vs"] != 27 + before["k"]:
            raise ValueError(f"missing start of tick {tick}")
        if tick != end and tuple((r["event"], r["port"]) for r in group[-6:]) != ORDER:
            raise ValueError(f"missing or unordered passes at {tick}")
        for row in group[1:]:
            if row["kind"] != kind or row["scene_counter"] != tick or row["vs"] != before["vs"]:
                raise ValueError(f"wrong fighter or clock at {tick}")
            if any(row[k] for k in ("percent", "pending", "lag")):
                raise ValueError(f"unexpected damage or hitlag at {tick}")
    return ticks


def callbacks(rows):
    boundary = any(
        r["event"] in ("motion", "update_cmd") or (r["event"] == "absolute" and r["anim"] == 0) for r in rows
    )
    for row in rows:
        tag = row["event"]
        if tag not in COMMANDS and not (boundary and tag in ("advance", "dispatch")):
            continue
        argument = None
        if tag == "motion":
            argument = row["next"]
        elif tag in ("absolute", "relative"):
            argument = row["wait"]
        elif tag == "set_damage":
            argument = [row["id"], row["base"]]
        elif tag == "dispatch":
            argument = row["script"]
        yield [row["seq"], tag, row["motion"], row["anim"], argument]


def reduce_tick(run: str, port: int, tick: int, ticks, control):
    rows = [r for r in ticks[tick] if r.get("port") == port]
    passes = [r for r in rows if r["event"] in PASSES]
    if tuple(r["event"] for r in passes) != PASSES or passes[0]["receiver"] != 3 - port:
        raise ValueError(f"wrong pass or receiver: {run}:{port}:{tick}")
    collision = passes[0]
    if any(r[k] != collision[k] for r in passes[1:] for k in (*FIELDS, "geom")):
        raise ValueError("collision, apply and late disagree")
    opponent = next(r for r in ticks[tick] if r["event"] == "collision" and r["port"] != port)
    if any(opponent[k] != v for k, v in collision["opponent"].items()):
        raise ValueError("opponent snapshot mismatch")
    following = ticks[tick + 1][0]["players"][port - 1]
    if any(collision[k] != v for k, v in following.items()) or collision["input"] != PROCESSED[control]:
        raise ValueError("next tick or processed input mismatch")
    for (slot, state, base, damage), geom in zip(collision["hits"], collision["geom"], strict=True):
        if slot != geom[0] or state not in (2, 3) or base != damage:
            raise ValueError("unexpected slot or damage")
    bases = {h[0]: h[2] for h in collision["hits"]}
    if any(bases.get(r["id"]) != r["base"] for r in rows if r["event"] == "set_damage"):
        raise ValueError("damage writes disagree with collision")
    return {
        "run": run,
        "kind": collision["kind"],
        "port": port,
        "tick": tick,
        "passes": [r["seq"] for r in passes],
        "events": list(callbacks(rows)),
        "damage": [collision[k] for k in ("percent", "pending", "lag")],
        **{k: collision[k] for k in FIELDS},
    }


def extract(entries: Path, recheck: Path):
    for run in RUNS:
        window = RECHECK_P2.get(run)
        ticks = load(recheck if window is not None else entries, run)
        requests = {(tick, port): buttons for tick, port, buttons in INPUTS[run]}
        for port in (1, 2):
            control = NEUTRAL
            for tick in range(150, max(ticks)):
                record = reduce_tick(run, port, tick, ticks, control)
                if window is None or (port == 2 and tick in window):
                    yield record
                control = requests.get((tick, port), control)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entries", type=Path, help="Directory containing cutter.jsonl, punch.jsonl and screw.jsonl")
    parser.add_argument("recheck", type=Path, help="Directory containing delayed punch.jsonl and spin.jsonl")
    args = parser.parse_args()
    records = list(extract(args.entries, args.recheck))
    for record in records:
        print(json.dumps(record, allow_nan=False, separators=(",", ":")))
