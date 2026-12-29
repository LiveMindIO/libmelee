"""Reduce the complete offline GALE01r2 charge trace. No emulator or disc required."""

import argparse
import hashlib
import json
from itertools import groupby, pairwise
from pathlib import Path

SOURCES = {
    "capture.py": "73bbb35936e8d9de763a98cec032fee6fc53b7e3697e8b418fe1e10937086208",
    "run.py": "b36d4b0334233bd5c111a157e9d198dc1d3342f6e1726e79437839f39c65d388",
    "charge.jsonl": "c7b240271a0f5b480c8fdd04e7d6e93db8b7de84c5534896bba4500ec1e34dc8",
}
DOLPHIN = "bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46"
PROFILE = "201dbf900f2870592bcfd66da001dd43d7cf18842bc48b73103ee7b0af04a568"
INPUTS = ((150, 1, "B"), (150, 2, "X"), (154, 1, ""), (160, 2, "B"), (164, 2, ""))
ORDER = (("collision", 2), ("collision", 1), ("apply", 1), ("apply", 2), ("late", 1), ("late", 2))
FIELDS = ("motion", "dat", "anim", "script", "timer", "air", "xy", "input", "facing", "hits", "geom")
ARGS = {
    "motion": ("next",),
    "advance": ("script",),
    "dispatch": ("script",),
    "absolute": ("wait",),
    "relative": ("wait",),
    "create": (),
    "set_damage": ("id", "base"),
    "clear": (),
    "disable": (),
    "update_cmd": (),
}


def checked(path: Path, digest: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected SHA-256: {path.name}")
    return data


def load(directory: Path):
    manifest = (directory / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    entries = [(name, digest) for digest, name in map(str.split, manifest) if name in SOURCES]
    if sorted(entries) != sorted(SOURCES.items()):
        raise ValueError("missing, duplicate or mismatched charge provenance")
    archive = {name: checked(directory / name, digest) for name, digest in entries}
    rows = list(map(json.loads, archive["charge.jsonl"].splitlines()))
    if rows[:3] != [
        {"event": "isolated", "disc": "GALE01", "revision": 2, "readonly": True, "unix_only": True},
        {"event": "profile", "group": "$Crowd Control Unlock All", "sha256": PROFILE},
        {"event": "build", "dolphin_sha256": DOLPHIN, "fighters": [16, 16], "scenario": ["charge"]},
    ]:
        raise ValueError("unexpected disc, isolation, profile or build")
    (check,) = (r for r in rows if r["event"] == "disc_check")
    sites = ARGS.keys() | {"tick", "position", "grab_process", "collision", "apply", "late", "damage"}
    if check["bytes_per_site"] != 16 or len(check["sites"]) != 42 or not sites <= check["sites"].keys():
        raise ValueError("incomplete retail probe check")
    inputs = tuple((r["tick"], r["port"], "".join(r["request"])) for r in rows if r["event"] == "input")
    if inputs != INPUTS or [r["tick"] for r in rows if r["event"] == "origin"] != [150]:
        raise ValueError("wrong controls or origin")
    if rows[-2:] != [{"event": "end", "tick": 314, "stops": 2992}, {"event": "reaped", "status": -9}]:
        raise ValueError("unexpected termination")
    stops = [r for r in rows if "seq" in r]
    if (
        len(stops) != 2789
        or stops[-1]["seq"] != 2992
        or any(a["seq"] >= b["seq"] or a["tick"] > b["tick"] for a, b in pairwise(stops))
    ):
        raise ValueError("missing or unordered stops")
    ticks = {t: list(g) for t, g in groupby(stops, key=lambda r: r["tick"])}
    if list(ticks) != list(range(150, 315)) or len(ticks[314]) != 1:
        raise ValueError("incomplete tick window")
    for tick, group in ticks.items():
        before = group[0]
        if before["event"] != "before" or before["k"] != tick - 150 or before["vs"] != tick - 123:
            raise ValueError(f"wrong tick origin at {tick}")
        if tick < 314 and tuple((r["event"], r["port"]) for r in group[-6:]) != ORDER:
            raise ValueError(f"missing or unordered passes at {tick}")
        for r in group[1:]:
            if r["kind"] != 16 or r["scene_counter"] != tick or r["vs"] != before["vs"] or r["speed"] != 1:
                raise ValueError(f"wrong fighter or clock at {tick}")
            if any(r[k] for k in ("percent", "pending", "lag")) or any(
                r[k] != int(r[k]) for k in ("anim", "timer", "script")
            ):
                raise ValueError(f"unexpected damage, hitlag or fractional clock at {tick}")
    return ticks


def callbacks(rows, collision):
    """Ordered event: [stop, motion, animation, timer, slot-0 state (0 absent), *arguments]."""
    boundary = collision["anim"] == 0 or any(r["event"] == "motion" for r in rows)
    for r in rows:
        tag = r["event"]
        if tag in ("advance", "dispatch") and not boundary:
            continue
        state = 0
        if r["hits"]:
            (hit,) = r["hits"]
            if hit[0] != 0:
                raise ValueError("unexpected command slot")
            state = hit[1]
        args = [int(r[k]) for k in ARGS[tag]]
        yield {tag: [r["seq"], r["motion"], int(r["anim"]), int(r["timer"]), state, *args]}


def extract(directory: Path):
    ticks = load(directory)
    buttons = {(tick, port): {"": 0, "B": 512, "X": 1024}[key] for tick, port, key in INPUTS}
    for port in (1, 2):
        held = 0
        for tick in range(150, 314):
            group = ticks[tick]
            rows = [r for r in group[1:] if r["port"] == port]
            c, apply, late = rows[-3:]
            if c["receiver"] != 3 - port or c["anim"] != c["script"] or c["input"] != [held, 0, 0]:
                raise ValueError(f"wrong receiver, clock or processed input at {port}:{tick}")
            held = buttons.get((tick, port), held)
            commands = rows[:-3]
            samples = [apply, late]
            if c["motion"] >= 341:
                *commands, position, grab = commands
                if (position["event"], grab["event"]) != ("position", "grab_process"):
                    raise ValueError(f"missing position or grab pass at {port}:{tick}")
                samples.append(grab)
            if any(r[k] != c[k] for r in samples for k in FIELDS):
                raise ValueError(f"passes disagree at {port}:{tick}")
            opponent = next(r for r in group if r["event"] == "collision" and r["port"] != port)
            following = ticks[tick + 1][0]["players"][port - 1]
            if any(opponent[k] != v for k, v in c["opponent"].items()) or any(c[k] != v for k, v in following.items()):
                raise ValueError(f"opponent or next tick mismatch at {port}:{tick}")
            hits = []
            for (slot, state, base, damage), geom in zip(c["hits"], c["geom"], strict=True):
                if slot != geom[0] or state not in (2, 3) or base != damage:
                    raise ValueError(f"invalid collision slot at {port}:{tick}")
                dx, dy = geom[3] - c["xy"][0], geom[4] - c["xy"][1]
                hits.append([slot, state, base, round(geom[2], 7), round(dx, 7), round(dy, 7)])
            yield {
                "port": port,
                "tick": tick,
                "passes": [c["seq"], apply["seq"], late["seq"]],
                **{k: int(c[k]) for k in ("motion", "dat", "air", "anim", "timer")},
                "events": list(callbacks(commands, c)),
                "hits": hits,
            }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("offline", type=Path, help="Archive directory with SHA256SUMS, harness and charge.jsonl")
    records = list(extract(parser.parse_args().offline))
    for record in records:
        print(json.dumps(record, allow_nan=False, separators=(",", ":")))
