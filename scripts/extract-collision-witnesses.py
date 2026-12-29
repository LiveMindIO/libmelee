"""Reduce local DAP event logs to the offline collision-pass fixtures."""

import argparse
import json
from pathlib import Path


def counter_witnesses(rows):
    for row in rows:
        tag = row["event"]
        if tag not in {"collision", "grapple", "hook", "disable", "clear"}:
            continue
        key = row["kind"], row["motion"]
        fields = ["tick", "event", "kind", "motion", "anim", "script", "speed", "hits"]
        if key in {(6, 360), (13, 357)}:
            if tag == "collision":
                fields.extend(("xy", "geom"))
            else:
                fields.append("lr")
        elif tag != "collision":
            continue
        elif key in {(1, 48), (2, 48), (4, 48), (7, 48)}:
            fields.extend(("air", "timer"))
        elif key not in {(4, 74), (9, 71), (12, 72), (12, 74)} or row["anim"] >= 7:
            continue
        yield {field: row[field] for field in fields}


def witnesses(path, *, controlled=False, counters=False):
    with path.open(encoding="utf-8") as source:
        rows = [json.loads(line) for line in source]
    if rows[-2]["event"] != "end" or rows[-1]["event"] != "reaped":
        raise ValueError(f"incomplete trace: {path.name}")
    if counters:
        for item in counter_witnesses(rows):
            yield {"run": path.stem, **item}
        return
    contact_ticks = {r["tick"] for r in rows if r["event"] == "process_result"}
    reappear_ticks = {r["tick"] for r in rows if r["event"] == "reappear"}
    for index, row in enumerate(rows):
        tag = row["event"]
        key = row.get("kind"), row.get("motion")
        fields = ["seq", "tick", "event", "kind", "motion", "anim"]
        if controlled:
            if tag not in {"test_result", "process_result", "damage", "carried"} and not (
                (tag == "late" and (row["tick"] in contact_ticks or row["tick"] in reappear_ticks))
                or (key == (6, 356) and 13 <= row["anim"] <= 15)
                or (key == (19, 353) and tag == "reappear")
                or (key == (19, 354) and row["anim"] <= 1)
            ):
                continue
            if key == (19, 354) and tag in {"clear", "collision"}:
                fields.append("projection")
        if tag == "collision" and key in {
            (6, 356),
            (19, 352),
            (19, 353),
            (19, 354),
            (9, 44),
            (9, 45),
            (9, 212),
            (9, 214),
            (19, 212),
            (19, 214),
            (2, 349),
            (2, 350),
            (14, 65),
            (13, 66),
        }:
            fields.extend(("script", "timer", "speed", "lag", "air", "xy", "hits", "geom"))
            if (key == (19, 354) and row["anim"] == 1) or (key == (6, 356) and (controlled or 7 <= row["anim"] <= 10)):
                fields.append("opponent")
        elif key == (2, 349) and tag in {"motion", "detect"}:
            if tag == "motion":
                fields.append("next")
        elif key == (2, 350) and tag in {"update_cmd", "absolute", "create", "clear", "late"}:
            fields.extend(("script", "timer", "speed", "hits"))
            if tag == "absolute":
                fields.append("wait")
        elif row.get("kind") == 19 and tag in {"reappear", "carried"}:
            fields.extend(("script", "timer", "speed", "lr"))
        elif (
            key == (19, 354)
            and row["anim"] <= 1
            and tag
            in {
                "dispatch",
                "create",
                "relative",
                "advance",
                "clear",
                "disable",
                "position",
                "late",
            }
        ):
            fields.extend(("script", "timer", "speed", "lr", "hits"))
            if tag == "relative":
                fields.append("wait")
        elif key in {(6, 356), (14, 65), (13, 66)} and tag in {"relative", "absolute"}:
            fields.extend(("script", "timer", "wait"))
        elif key in {(14, 65), (13, 66)} and row["anim"] <= 1 and tag in {"dispatch", "advance"}:
            fields.extend(("script", "timer", "speed"))
        elif tag == "test_result":
            entry = rows[index - 1]
            pair = ("tick", "port", "target", "id", "hurt_id")
            if entry["event"] != "test" or any(entry[k] != row[k] for k in pair):
                raise ValueError(f"unpaired capsule test at {path.name}:{index + 1}")
            if (key == (2, 349) or (controlled and key != (19, 354))) and not row["result"] and not entry["forced"]:
                continue
            row = {**row, "forced": entry["forced"], "hurt_state": entry["hurt_state"]}
            fields.extend(("id", "target", "hurt_id", "forced", "hurt_state", "result"))
        elif tag == "process_result":
            fields.extend(("id", "target", "hurt_id", "result", "opponent"))
        elif controlled and tag == "damage":
            fields.extend(("percent", "pending"))
        elif tag == "late" and (controlled or (row["tick"] in contact_ticks and row["kind"] == 19)):
            fields.extend(("percent", "lag"))
        else:
            continue
        yield {"run": path.stem, **{field: row[field] for field in fields}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--entries", action="store_true", help="Reduce the grab, jab and detection runs")
    group.add_argument("--aerial", action="store_true", help="Reduce the paired aerial run")
    group.add_argument("--controlled", action="store_true", help="Reduce first-contact and projected overlap runs")
    group.add_argument("--counters", action="store_true", help="Reduce rapid-jab, landing and tether runs")
    args = parser.parse_args()
    names = ("grab1", "jab1", "boost2") if args.entries else ("distant1", "nearL1", "nearZ1")
    if args.aerial:
        names = ("air1",)
    if args.controlled:
        names = ("link-a", "link-id3-b", "zelda-c")
    if args.counters:
        names = ("rapid2", "sheik3", "landing3", "landing5", "pikaland4", "pikaland5", "tether4")
    for name in names:
        for item in witnesses(args.logs / f"{name}.jsonl", controlled=args.controlled, counters=args.counters):
            print(json.dumps(item, allow_nan=False, separators=(",", ":")))
