"""Reduce the checksummed GALE01r2 Hand Slap whiff to one record per move tick."""

import argparse
import hashlib
import json
from itertools import groupby, pairwise
from pathlib import Path

MANIFEST = "4fa1da2b45b6c3257a5a3bcbbabd3f61fa33a40a06b4b9f4d1da24b4d4dd120f"
DOLPHIN = "bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46"
SITES = {
    "motion": "0x800693ac",
    "advance": "0x8006eba4",
    "absolute": "0x80005994",
    "relative": "0x8000594c",
    "create": "0x8007121c",
    "set_damage": "0x8007abd0",
    "clear": "0x800717d8",
    "disable": "0x8007aff8",
    "floor": "0x8010db3c",
    "place": "0x8007b8a8",
    "collision": "0x80078c70",
    "apply": "0x8006d1ec",
    "late": "0x8006da4c",
}
PASSES = ("collision", "apply", "late")


def load(directory: Path):
    manifest = (directory / "SHA256SUMS").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST:
        raise ValueError("unexpected Hand Slap manifest")
    inputs = {}
    for name in ("capture.py", "run.py", "slap.jsonl"):
        data = (directory / name).read_bytes()
        if f"{hashlib.sha256(data).hexdigest()}  {name}".encode() not in manifest.splitlines():
            raise ValueError(f"checksum mismatch: {name}")
        inputs[name] = data
    rows = [json.loads(line) for line in inputs["slap.jsonl"].splitlines()]
    disc, build = rows[:2]
    if (disc["disc"], disc["revision"], build["dolphin_sha256"]) != ("GALE01", 2, DOLPHIN):
        raise ValueError("wrong build")
    if build["scenario"] != ["slap"] or build["fighters"] != [3, 1]:
        raise ValueError("wrong scenario or fighters")
    requests = [(r["tick"], r["port"], r["request"]) for r in rows if r["event"] == "input"]
    if requests != [(150, 1, ["B", 0.5, 0]), (153, 1, []), (175, 1, ["B"]), (177, 1, [])]:
        raise ValueError("unexpected Hand Slap inputs")
    (check,) = (r for r in rows if r["event"] == "disc_check")
    if check["bytes_per_site"] != 16 or not SITES.items() <= check["sites"].items():
        raise ValueError("missing retail site check")
    stops = [r for r in rows if "seq" in r]
    if rows[-2] != {"event": "end", "tick": 224, "stops": stops[-1]["seq"]} or rows[-1]["event"] != "reaped":
        raise ValueError("incomplete capture")
    if [r["tick"] for r in stops if r["event"] == "before"] != list(range(150, 225)):
        raise ValueError("missing tick")
    if any(a["seq"] >= b["seq"] or a["tick"] > b["tick"] for a, b in pairwise(stops)):
        raise ValueError("unordered stops")
    for row in stops:
        if "kind" not in row:
            continue
        fighter = build["fighters"][row["port"] - 1]
        if row["kind"] != fighter or any(row[k] for k in ("air", "lag", "pending", "percent")):
            raise ValueError(f"unexpected fighter state at stop {row['seq']}")
        if row["port"] == 2 and (row["motion"] != 14 or row["xy"] != [40, 25.0001]):
            raise ValueError("expected stationary Fox")
    return [r for r in stops if r.get("port") == 1 or r["event"] == "place"]


def callbacks(rows, collision):
    entry = any(r["event"] == "motion" for r in rows)
    for r in rows:
        event, seq = r["event"], r["seq"]
        if event not in SITES:
            continue
        if event == "place":
            yield [seq, event, r["id"], *r["world"]]
            continue
        if r["speed"] != 1 or r["facing"] != 1 or r["script"] != r["anim"] or int(r["anim"]) != r["anim"]:
            raise ValueError(f"unexpected clock or facing at stop {seq}")
        if event == "motion":
            yield [seq, event, r["motion"], int(r["anim"]), r["next"], r["lr"]]
        elif event == "advance":
            if entry:
                yield [seq, event, r["motion"], int(r["anim"])]
        elif event in ("absolute", "relative"):
            yield [seq, event, int(r["anim"]), r["wait"]]
        elif event not in PASSES:
            if any(r[k] != collision[k] for k in ("motion", "dat", "anim", "xy")):
                raise ValueError(f"callback clock or position mismatch at stop {seq}")
            if event == "floor" and [[i, s + 1, d, e] for i, s, d, e in r["hits"]] != collision["hits"]:
                raise ValueError(f"floor slots disagree at stop {seq}")
            yield [seq, event, r["id"], r["base"]] if event == "set_damage" else [seq, event]


def witness(tick: int, rows):
    samples = [r for r in rows if r["event"] in PASSES]
    if tuple(r["event"] for r in samples) != PASSES or samples[0]["receiver"] != 2:
        raise ValueError(f"missing or unordered pass at tick {tick}")
    collision = samples[0]
    keys = ("motion", "dat", "anim", "hits", "geom", "xy")
    if any(r[k] != collision[k] for r in samples[1:] for k in keys):
        raise ValueError(f"passes disagree at tick {tick}")
    hits = []
    for (slot, state, base, damage), (other, group, radius, *xyz) in zip(
        collision["hits"], collision["geom"], strict=True
    ):
        if slot != other or group != 0 or base != damage:
            raise ValueError(f"unexpected slot or damage at tick {tick}")
        hits.append([slot, state, base, radius, *xyz])
    return {
        "tick": tick,
        "motion": collision["motion"],
        "dat": collision["dat"],
        "raw": int(collision["anim"]),
        "passes": [r["seq"] for r in samples],
        "events": list(callbacks(rows, collision)),
        "hits": hits,
        **({"xy": collision["xy"]} if hits else {}),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Directory containing slap.jsonl and SHA256SUMS")
    stops = load(parser.parse_args().directory)
    records = [witness(t, list(group)) for t, group in groupby(stops, key=lambda r: r["tick"]) if t > 150]
    if [r["tick"] for r in records] != list(range(151, 224)):
        raise ValueError("missing Hand Slap pass")
    for record in records:
        print(json.dumps(record, allow_nan=False, separators=(",", ":")))
