"""Reduce the GALE01r2 grab scans and the separate ground whiff to JSONL."""

import argparse
import hashlib
import json
from itertools import groupby, pairwise
from pathlib import Path

SCANS = (
    "catch_6_0_13_12",
    "catch_6_0_2_6",
    "catch_6_1_9_12",
    "catch_13_0_7_12",
    "catch_13_0_2_6",
    "catch_13_1_7_12",
    "catch_14_0_7_12",
    "catch_14_0_2_6",
    "catch_14_1_8_12",
)
SEEKS = ("catch_14_0_3_6", "catch_14_0_3_5", "catch_14_0_2_5")
DOLPHIN = "bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46"
SCAN_SITES = {
    "scan": "0x80078a2c",
    "intersect": "0x80007ecc",
    "intersect_result": "0x80078bac",
    "reject_result": "0x80078bc0",
    "candidate": "0x80076808",
    "accept": "0x80078754",
    "pull": "0x800d9ce8",
    "captured": "0x800daadc",
    "process_result": "0x80079138",
}


def load(path: Path):
    data = path.read_bytes()
    sums = path.with_name("SHA256SUMS").read_text(encoding="utf-8").splitlines()
    if f"{hashlib.sha256(data).hexdigest()}  {path.name}" not in sums:
        raise ValueError(f"checksum mismatch: {path.name}")
    rows = [json.loads(line) for line in data.splitlines()]
    if [r["event"] for r in rows[-2:]] != ["end", "reaped"]:
        raise ValueError(f"incomplete capture: {path.name}")
    disc, build = rows[:2]
    if (disc["disc"], disc["revision"], build["dolphin_sha256"]) != ("GALE01", 2, DOLPHIN):
        raise ValueError(f"wrong build: {path.name}")
    if "_".join(build["scenario"]) != path.stem:
        raise ValueError(f"wrong capture: {path.name}")
    (check,) = (r for r in rows if r["event"] == "disc_check")
    sites = {"collision": "0x80078c70", "late": "0x8006da4c", "disable": "0x8007aff8"}
    if path.stem in SCANS + SEEKS:
        sites.update(SCAN_SITES)
    if check["bytes_per_site"] != 16 or not sites.items() <= check["sites"].items():
        raise ValueError(f"missing retail site check: {path.name}")
    stops = [r for r in rows if "seq" in r]
    end = rows[-2]
    finish = 306 if path.stem == "whiff_0" else 304
    if (end["tick"], end["stops"]) != (finish, stops[-1]["seq"]) or [
        r["tick"] for r in stops if r["event"] == "before"
    ] != list(range(150, finish + 1)):
        raise ValueError(f"incomplete tick history: {path.name}")
    if any(a["seq"] >= b["seq"] or a["tick"] > b["tick"] for a, b in pairwise(stops)):
        raise ValueError(f"unordered stops: {path.name}")
    for row in stops:
        if "kind" in row and row["kind"] != build["fighters"][row["port"] - 1]:
            raise ValueError(f"wrong fighter at {path.name}:{row['seq']}")
    return build["fighters"], stops


def slots(row):
    damage = 3 if row["motion"] == 217 else 0
    if row["air"] or row["speed"] != 1 or row["script"] != row["anim"] or int(row["anim"]) != row["anim"]:
        raise ValueError(f"unexpected clock at stop {row['seq']}")
    for _, state, base, effective in row["hits"]:
        if state not in (2, 3) or base != damage or effective != damage:
            raise ValueError(f"unexpected capsule at stop {row['seq']}")
    return [hit[0] for hit in row["hits"]]


def passes(rows, port):
    samples = [r for r in rows if r.get("port") == port and r.get("motion") in range(212, 218)]
    collisions = [r for r in samples if r["event"] == "collision"]
    late = [r for r in samples if r["event"] == "late"]
    for first, last in zip(collisions, late, strict=True):
        if (
            first["receiver"] != 3 - port
            or first["seq"] >= last["seq"]
            or any(first.get(k) != last.get(k) for k in ("tick", "motion", "dat", "anim", "hits", "speed", "script"))
        ):
            raise ValueError(f"collision/late mismatch at stop {first['seq']}")
    for (motion, dat), group in groupby(collisions, key=lambda r: (r["motion"], r.get("dat"))):
        span = list(group)
        start = span[0]["tick"]
        if any(row["tick"] != start + i for i, row in enumerate(span)):
            raise ValueError(f"missing collision pass after tick {start}")
        yield {
            "kind": span[0]["kind"],
            "motion": motion,
            "dat": dat,
            "tick": start,
            "seq": span[0]["seq"],
            "frames": [[int(r["anim"]), *slots(r)] for r in span],
        }


def scans(rows, accept):
    ticks = [r["tick"] for r in rows if r["event"] == "scan"]
    if ticks != list(range(231, accept["tick"] + 1)):
        raise ValueError("missing grab scan")
    later = {r["tick"]: r for r in rows if r["event"] == "collision"}
    active = []
    for i, row in enumerate(rows):
        if row["event"] == "scan":
            collision = later[row["tick"]]
            if row["seq"] >= collision["seq"]:
                raise ValueError(f"late grab scan at stop {row['seq']}")
            if row["tick"] < accept["tick"] and any(row[k] != collision[k] for k in ("motion", "dat", "anim", "hits")):
                raise ValueError(f"unexplained change after scan {row['seq']}")
            ids = slots(row)
            if not ids:
                continue
            opponent = row["opponent"]
            if (opponent["motion"], opponent["air"], opponent["hurt"]) != (14, 0, [0, 0]):
                raise ValueError(f"unexpected target at stop {row['seq']}")
            if [c[0] for c in row["caps"]] != ids:
                raise ValueError(f"missing scan capsule at stop {row['seq']}")
            active.append(
                {
                    "tick": row["tick"],
                    "seq": row["seq"],
                    "motion": row["motion"],
                    "dat": row["dat"],
                    "raw": int(row["anim"]),
                    "caps": [c[:3] for c in row["caps"]],
                    "tests": [],
                    "later": collision["seq"],
                }
            )
        elif row["event"] == "intersect_result":
            call = rows[i - 1]
            if (
                not active
                or call["event"] != "intersect"
                or call["grabbable"] != 1
                or row["target"] != 2
                or call["lr"] != SCAN_SITES["intersect_result"]
                or any(call[k] != row[k] for k in ("tick", "port", "motion", "dat", "anim", "id", "hurt_id"))
                or any(row[k] != active[-1][k] for k in ("tick", "motion", "dat"))
                or row["anim"] != active[-1]["raw"]
            ):
                raise ValueError(f"unpaired grab test at stop {row['seq']}")
            active[-1]["tests"].append([row["seq"], row["id"], row["hurt_id"], row["result"]])
    if sum(r["event"] == "intersect" for r in rows) != sum(len(s["tests"]) for s in active):
        raise ValueError("missing grab test result")
    if not active or active[-1]["tick"] != accept["tick"] or not active[-1]["tests"]:
        raise ValueError("missing intersection on acceptance tick")
    results = [test[-1] for scan in active for test in scan["tests"]]
    if results[-1] != 1 or any(results[:-1]):
        raise ValueError("expected one final positive intersection")
    return active


def contact(rows, accept):
    tick = accept["tick"]
    events = []
    for r in rows:
        tag = r["event"]
        if r["tick"] != tick or (r["seq"] < accept["seq"] and tag not in ("reject_result", "candidate")):
            continue
        if tag in ("retract_hook", "retract_grapple"):
            events.append([tag, r["seq"], r["lr"]])
        elif r.get("port") == 2:
            if tag == "captured":
                events.append([tag, r["seq"]])
            elif tag == "motion":
                events.append(["victim_motion", r["seq"], r["motion"], r["next"]])
            elif tag == "late":
                events.append(["victim", r["seq"], r["motion"], r["percent"]])
        elif tag in (
            "reject_result",
            "candidate",
            "accept",
            "pull",
            "advance",
            "disable",
            "motion",
            "update_cmd",
            "collision",
            "late",
        ):
            event = [tag, r["seq"], r["motion"], r["anim"]]
            if tag == "reject_result":
                event.append(r["result"])
            elif tag == "candidate":
                event.append(r["id"])
            elif tag == "advance":
                event.append(r["speed"])
            elif tag == "disable":
                event.append(r["lr"])
            events.append(event)
    return {"tick": tick, "events": events}


def pull_creates(rows):
    commands = [r for r in rows if r.get("motion") in (213, 215) and r["event"] in ("create", "set_damage")]
    for create, damage in zip(commands[::2], commands[1::2], strict=True):
        if (create["event"], damage["event"]) != ("create", "set_damage") or any(
            create[k] != damage[k] for k in ("tick", "motion", "anim")
        ):
            raise ValueError(f"unpaired pull creation at stop {create['seq']}")
        yield [damage["tick"], damage["anim"], damage["id"], damage["base"]]


def pummel(rows):
    (call,) = (r for r in rows if r["event"] == "process")
    (result,) = (r for r in rows if r["event"] == "process_result")
    if call["seq"] >= result["seq"] or any(
        call[k] != result[k] for k in ("tick", "motion", "anim", "port", "target", "id", "hurt_id")
    ):
        raise ValueError("unpaired pummel")
    tick = [r for r in rows if r["tick"] == call["tick"]]
    (collision,) = (r for r in tick if r["event"] == "collision" and r["port"] == 1)
    (damage,) = (r for r in tick if r["event"] == "damage" and r["port"] == 2)
    (victim,) = (r for r in tick if r["event"] == "late" and r["port"] == 2)
    if not collision["seq"] < call["seq"] < result["seq"] < damage["seq"] < victim["seq"]:
        raise ValueError("unordered pummel damage")
    return {
        **{k: result[k] for k in ("tick", "motion", "anim", "port", "target", "id", "hurt_id", "result")},
        "pending": [r["opponent"]["pending"] for r in (call, result)],
        "before": [damage["motion"], damage["percent"]],
        "victim": [victim["motion"], victim["percent"], victim["lag"]],
        "lag": [[r["tick"], r["lag"]] for r in rows if r["event"] == "late" and r["port"] == 1 and r["lag"]],
    }


def witness(path: Path):
    fighters, rows = load(path)
    if path.stem == "whiff_0":
        if fighters != [6, 13] or any(r["event"] in ("pull", "scan", "process", "damage") for r in rows):
            raise ValueError("unexpected ground whiff")
        return {
            "run": path.stem,
            "passes": [*passes(rows, 1), *passes(rows, 2)],
            "disables": [
                [r["kind"], r["motion"], r["anim"], r["lr"], [hit[0] for hit in r["hits"]]]
                for r in rows
                if r["event"] == "disable"
            ],
        }
    kind, target = fighters
    if target != 1 or kind != int(path.stem.split("_")[1]):
        raise ValueError(f"wrong matchup: {path.name}")
    attacker = [r for r in rows if r.get("port") == 1]
    (accept,) = (r for r in rows if r["event"] == "accept")
    if accept["port"] != 1:
        raise ValueError(f"wrong grabber: {path.name}")
    item = {
        "run": path.stem,
        "scans": scans(attacker, accept),
        "contact": contact(rows, accept),
        "changes": [
            [r["seq"], r["tick"], r["motion"], r["anim"], r["speed"], r["next"], r["lr"]]
            for r in attacker
            if r["event"] == "motion" and 212 <= r["next"] <= 217
        ],
        "passes": list(passes(rows, 1)),
        "pull_creates": list(pull_creates(attacker)),
    }
    if path.stem == "catch_14_0_2_5":
        if any(r["event"] in ("process", "process_result", "damage") or r.get("motion") == 217 for r in rows):
            raise ValueError("unexpected pummel during late wait entry")
    else:
        item["pummel"] = pummel(rows)
    if kind in (6, 13):
        item["completion"] = [
            r["completion"] for r in attacker if r["event"] == "collision" and r["motion"] in (213, 215)
        ]
    if kind == 13:
        (spawn,) = (r for r in attacker if r["event"] == "grapple")
        item["samus"] = {
            "spawn": spawn["tick"],
            "counter": spawn["mode_counter"] >> 24,
            "modes": [
                r["mode"]
                for r in attacker
                if r["event"] == "collision" and r["tick"] >= spawn["tick"] and 212 <= r["motion"] <= 215
            ],
        }
    return item


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", type=Path, help="Private capture root containing scan/, seeks/ and ground/")
    root = parser.parse_args().logs
    records = [witness(root / "scan" / f"{name}.jsonl") for name in SCANS]
    records.extend(witness(root / "seeks" / f"{name}.jsonl") for name in SEEKS)
    records.append(witness(root / "ground" / "whiff_0.jsonl"))
    for record in records:
        print(json.dumps(record, allow_nan=False, separators=(",", ":")))
