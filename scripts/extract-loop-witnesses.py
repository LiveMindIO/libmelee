"""Reduce the checksummed GALE01r2 Inhale and Chain traces without running the harness."""

import argparse
import hashlib
import json
from itertools import groupby, pairwise
from pathlib import Path

MANIFEST = "fb6f65700b5082e530121150c27606f5cdddc9efd966544d38894caf525348de"
DOLPHIN = "bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46"
NEUTRAL, JUMP, INHALE, CHAIN = (), ("X",), ("B",), ("B", 0, 0.5)
PROCESSED = {NEUTRAL: [0, 0, 0], JUMP: [1024, 0, 0], INHALE: [512, 0, 0], CHAIN: [262656, -1, 0]}
INPUTS = {
    "inhale": (
        (150, 1, INHALE),
        (150, 2, JUMP),
        (160, 2, NEUTRAL),
        (167, 2, JUMP),
        (171, 2, INHALE),
        (233, 1, NEUTRAL),
        (246, 2, NEUTRAL),
    ),
    "chain": ((150, 2, CHAIN), (155, 2, NEUTRAL)),
    "airchain": ((150, 2, JUMP), (160, 2, CHAIN), (165, 2, NEUTRAL)),
}
# P2 fighter, exclusive end tick, final stop. P1 is always Kirby.
RUNS = {"inhale": (4, 261, 3333), "chain": (7, 193, 1067), "airchain": (7, 203, 1258)}
PASSES = ("collision", "apply", "late")
ORDER = (("collision", 2), ("collision", 1), ("apply", 1), ("apply", 2), ("late", 1), ("late", 2))
COMMANDS = {"motion", "absolute", "relative", "create", "set_damage", "disable", "update_cmd"}
FIELDS = ("motion", "dat", "anim", "script", "speed", "timer", "air", "xy", "input", "hits", "geom")


def checked(path: Path, digest: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected SHA-256: {path.name}")
    return data


def load(data: bytes, run: str):
    kind, end, final = RUNS[run]
    rows = [json.loads(line) for line in data.splitlines()]
    if rows[0] != {"event": "isolated", "disc": "GALE01", "revision": 2, "readonly": True, "unix_only": True}:
        raise ValueError("unexpected disc or isolation")
    if rows[1] != {"event": "build", "dolphin_sha256": DOLPHIN, "fighters": [4, kind], "scenario": [run]}:
        raise ValueError("wrong build, fighters or scenario")
    (check,) = (r for r in rows if r["event"] == "disc_check")
    sites = COMMANDS | set(PASSES) | {"tick", "advance", "dispatch", "position", "grab_process", "scan"}
    sites.update(("intersect", "intersect_result"))
    if check["bytes_per_site"] != 16 or len(check["sites"]) != 42 or not sites <= check["sites"].keys():
        raise ValueError("incomplete retail probe check")
    inputs = tuple((r["tick"], r["port"], tuple(r["request"])) for r in rows if r["event"] == "input")
    if inputs != INPUTS[run] or [r["tick"] for r in rows if r["event"] == "origin"] != [150]:
        raise ValueError("wrong controls or origin")
    if rows[-2:] != [{"event": "end", "tick": end, "stops": final}, {"event": "reaped", "status": -9}]:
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
            if row["kind"] != {1: 4, 2: kind}[row["port"]] or row["scene_counter"] != tick or row["vs"] != before["vs"]:
                raise ValueError(f"wrong fighter or clock at {tick}")
            if any(row[k] for k in ("percent", "pending", "lag")) or row["event"] in ("accept", "damage", "captured"):
                raise ValueError(f"unexpected contact at {tick}")
    return ticks


def misses(rows, collision):
    tests = [r for r in rows if r["event"] == "intersect"]
    results = [r for r in rows if r["event"] == "intersect_result"]
    for test, result in zip(tests, results, strict=True):
        if test["seq"] >= result["seq"] or result["target"] != collision["receiver"] or result["result"]:
            raise ValueError("unexpected grab intersection result")
        if any(test[k] != result[k] for k in ("id", "hurt_id")) or not test["grabbable"]:
            raise ValueError("wrong grab probe")
    for slot, group in groupby(results, key=lambda r: r["id"]):
        if [r["hurt_id"] for r in group] != list(range(5)) or slot not in [h[0] for h in collision["hits"]]:
            raise ValueError("incomplete grab scan")
        yield slot


def callbacks(rows, collision):
    boundary = collision["anim"] in (0, 25) or any(r["event"] in ("motion", "absolute") for r in rows)
    for row in rows:
        tag = row["event"]
        if tag in ("position", "grab_process") and collision["anim"] == 25:
            argument = [h[0] for h in row["hits"]]
        elif tag == "set_damage":
            argument = [row["id"], row["base"]]
        elif tag in COMMANDS:
            argument = row.get("next", row.get("wait"))
        elif boundary and tag in ("advance", "dispatch"):
            argument = row["script"]
        else:
            continue
        yield [row["seq"], tag, row["motion"], row["anim"], argument]


def reduce_tick(run: str, port: int, tick: int, ticks, control):
    rows = [r for r in ticks[tick] if r.get("port") == port]
    passes = [r for r in rows if r["event"] in PASSES]
    if tuple(r["event"] for r in passes) != PASSES or passes[0]["receiver"] != 3 - port:
        raise ValueError(f"wrong pass or receiver: {run}:{port}:{tick}")
    c = passes[0]
    expected = ["position", "grab_process"] if c["motion"] >= 349 else []
    if c["kind"] == 4 and c["motion"] in (353, 354, 371, 372):
        expected.append("scan")
    if [r["event"] for r in rows if r["event"] in ("position", "grab_process", "scan")] != expected:
        raise ValueError("missing or unordered samples")
    samples = [r for r in rows if r["event"] in ("grab_process", "scan", "intersect", "intersect_result")]
    if any(r[k] != c[k] for r in (*samples, *passes[1:]) for k in FIELDS):
        raise ValueError("grab, collision, apply or late samples disagree")
    if c["anim"] != c["script"] or c["speed"] != 1 or c["input"] != PROCESSED[control]:
        raise ValueError("unexpected clock or processed input")
    opponent = next(r for r in ticks[tick] if r["event"] == "collision" and r["port"] != port)
    following = ticks[tick + 1][0]["players"][port - 1]
    if any(opponent[k] != v for k, v in c["opponent"].items()) or any(c[k] != v for k, v in following.items()):
        raise ValueError("opponent or next tick mismatch")
    hits = []
    for (slot, state, base, damage), geom in zip(c["hits"], c["geom"], strict=True):
        if slot != geom[0] or state not in (2, 3) or base != damage:
            raise ValueError("unexpected slot or damage")
        hits.append([slot, state, base, round(geom[2], 7), round(geom[4] - c["xy"][1], 7)])
    bases = {h[0]: h[2] for h in hits}
    for r in (r for r in rows if r["event"] == "set_damage"):
        if (r["kind"], r["id"], r["base"]) != (4, 5, 5) and bases.get(r["id"]) != r["base"]:
            raise ValueError("damage write disagrees with collision")
    return {
        "run": run,
        "port": port,
        "tick": tick,
        "passes": [r["seq"] for r in passes],
        "events": list(callbacks(rows, c)),
        "damage": [c[k] for k in ("percent", "pending", "lag")],
        **{k: c[k] for k in ("kind", "motion", "dat", "air", "anim", "script", "speed", "timer")},
        "hits": hits,
        "misses": list(misses(rows, c)),
    }


def extract(directory: Path):
    manifest = checked(directory / "SHA256SUMS", MANIFEST).decode("ascii")
    archive = {name: checked(directory / name, digest) for digest, name in map(str.split, manifest.splitlines())}
    for run in RUNS:
        ticks = load(archive[f"{run}.jsonl"], run)
        requests = {(tick, port): buttons for tick, port, buttons in INPUTS[run]}
        for port in (1, 2):
            control = NEUTRAL
            for tick in range(150, max(ticks)):
                record = reduce_tick(run, port, tick, ticks, control)
                if port == 2 or run == "inhale":
                    yield record
                control = requests.get((tick, port), control)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("loops", type=Path, help="Archive directory with SHA256SUMS, harness and three traces")
    records = list(extract(parser.parse_args().loops))
    for record in records:
        print(json.dumps(record, allow_nan=False, separators=(",", ":")))
