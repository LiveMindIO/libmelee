"""Reduce the three local DAP event logs to the offline collision-pass fixture."""

import json
import sys
from pathlib import Path


def witnesses(path):
    with path.open(encoding="utf-8") as source:
        rows = [json.loads(line) for line in source]
    if rows[-2]["event"] != "end" or rows[-1]["event"] != "reaped":
        raise ValueError(f"incomplete trace: {path.name}")
    contact_ticks = {r["tick"] for r in rows if r["event"] == "process_result"}
    for index, row in enumerate(rows):
        tag = row["event"]
        key = row.get("kind"), row.get("motion")
        fields = ["seq", "tick", "event", "kind", "motion", "anim"]
        if tag == "collision" and key in {(6, 356), (19, 352), (19, 353), (19, 354)}:
            fields.extend(("script", "timer", "speed", "lag", "air", "xy", "hits", "geom"))
            if (key == (19, 354) and row["anim"] == 1) or (key == (6, 356) and 7 <= row["anim"] <= 10):
                fields.append("opponent")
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
        elif key == (6, 356) and tag in {"relative", "absolute"}:
            fields.extend(("script", "timer", "wait"))
        elif tag == "test_result":
            entry = rows[index - 1]
            pair = ("tick", "port", "target", "id", "hurt_id")
            if entry["event"] != "test" or any(entry[k] != row[k] for k in pair):
                raise ValueError(f"unpaired capsule test at {path.name}:{index + 1}")
            row = {**row, "forced": entry["forced"], "hurt_state": entry["hurt_state"]}
            fields.extend(("id", "target", "hurt_id", "forced", "hurt_state", "result"))
        elif tag == "process_result":
            fields.extend(("id", "target", "hurt_id", "result", "opponent"))
        elif tag == "late" and row["tick"] in contact_ticks and row["kind"] == 19:
            fields.extend(("percent", "lag"))
        else:
            continue
        yield {"run": path.stem, **{field: row[field] for field in fields}}


if __name__ == "__main__":
    for name in ("distant1", "nearL1", "nearZ1"):
        for item in witnesses(Path(sys.argv[1]) / f"{name}.jsonl"):
            print(json.dumps(item, allow_nan=False, separators=(",", ":")))
