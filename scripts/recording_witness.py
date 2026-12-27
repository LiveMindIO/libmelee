"""Verify paired offline collision traces and separately recorded Slippi matches."""

import hashlib
import json
import struct
from pathlib import Path

DOLPHIN = "bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46"
UNLOCK = "201dbf900f2870592bcfd66da001dd43d7cf18842bc48b73103ee7b0af04a568"
SETTINGS = "b30b294df5c0d92deb3129afdfbc894a48aabeb1bce0cf92cce8c4e5408a2587"
BASELINE = "5851577dbe73a845a0c6de0a27565d19b16d9304b4771d2c58984638d260718a"


def archive_hashes(root: Path, expected: str, *extra: str) -> dict[str, str]:
    manifest = (root / "SHA256SUMS").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != expected:
        raise ValueError("wrong recording manifest")
    hashes = {name: digest for digest, name in (line.split() for line in manifest.decode("ascii").splitlines())}
    for name in ("run.py", "capture.py", *extra):
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"unverified harness: {name}")
    return hashes


def recording(root: Path, name: str, hashes: dict[str, str]):
    data = (root / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != hashes[name]:
        raise ValueError(f"unverified recording: {name}")
    return list(map(json.loads, data.splitlines()))


def load(root: Path, source: str, *, fighter: int, recording: bool, scenario: str | None = None):
    path = root / f"{source}.jsonl"
    manifest = (path.parent / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    for name in (path.name, "capture.py", "run.py"):
        data = (path.parent / name).read_bytes()
        if manifest.count(f"{hashlib.sha256(data).hexdigest()}  {name}") != 1:
            raise ValueError(f"unverified input: {source} {name}")
    rows = list(map(json.loads, path.read_bytes().splitlines()))
    profile: dict[str, str | bool] = {"event": "profile", "group": "$Crowd Control Unlock All", "sha256": UNLOCK}
    if recording:
        profile.update(recording=True, settings=SETTINGS)
    if rows[:3] != [
        {"event": "isolated", "disc": "GALE01", "revision": 2, "readonly": True, "unix_only": True},
        profile,
        {
            "event": "build",
            "dolphin_sha256": DOLPHIN,
            "fighters": [fighter, fighter],
            "scenario": [scenario or path.stem],
        },
    ]:
        raise ValueError(f"wrong profile or build: {source}")
    (check,) = (r for r in rows if r["event"] == "disc_check")
    if check["bytes_per_site"] != 16 or len(check["sites"]) != 42:
        raise ValueError("missing probe checks")
    if rows[-2]["event"] != "end" or rows[-1]["event"] != "reaped":
        raise ValueError("incomplete trace")
    if recording and rows[-1]["status"] != 0:
        raise ValueError("unclean recording shutdown")
    return rows


def packets(rows, fighter: int | tuple[int, int], *, last: int = 400):
    (game,) = (r for r in rows if r["event"] == "finalized")
    frames = range(-123, last + 1)
    if game["length"] <= 0 or (game["method"], game["size"], game["posts"]) != (2, 84, 2 * len(frames)):
        raise ValueError("incomplete recording")
    if any(r["event"] in ("collision", "late") for r in rows):
        raise ValueError("recording must be independent of collision tracing")
    fighters = (fighter, fighter) if isinstance(fighter, int) else fighter
    posts = {}
    for r in rows:
        if r["event"] != "post":
            continue
        key = r["port"], r["frame"]
        if (
            key in posts
            or r["port"] not in (1, 2)
            or r["kind"] != fighters[r["port"] - 1]
            or struct.pack(">f", r["raw"]) != struct.pack(">I", r["bits"])
        ):
            raise ValueError(f"wrong POST_FRAME at {key}")
        posts[key] = r
    if set(posts) != {(port, frame) for port in (1, 2) for frame in frames}:
        raise ValueError("incomplete POST_FRAME window")
    return posts


def matches(sample, post):
    return (
        sample["motion"] == post["motion"]
        and struct.pack(">f", sample["anim"]) == struct.pack(">I", post["bits"])
        and sample["percent"] == post["percent"]
    )


def controls(rows):
    return [r for r in rows if r["event"] in ("input", "origin", "disc_check")]


def compare(trace, recording, posts):
    def before(rows):
        return [(r["tick"], r["vs"], r["players"]) for r in rows if r["event"] == "before"]

    ticks = before(trace)
    if not ticks or ticks != before(recording) or controls(trace) != controls(recording):
        raise ValueError("input, probe or pre-tick divergence")
    for i, (tick, frame, players) in enumerate(ticks):
        if tick != 150 + i or frame != tick - 123 or len(players) != 2:
            raise ValueError("wrong frame origin")
        for port, player in enumerate(players, 1):
            if not matches(player, posts[port, frame - 1]):
                raise ValueError("wrong pre-tick sample")
    late = [r for r in trace if r["event"] == "late"]
    if any(r["vs"] != r["tick"] - 123 for r in late):
        raise ValueError("wrong late frame origin")
    misses = [sum(not matches(r, posts[r["port"], r["vs"] + d]) for r in late) for d in (-1, 0, 1)]
    if misses[1] or not misses[0] or not misses[2]:
        raise ValueError("ambiguous or mismatched late samples")
    return [len(ticks), len(late), *misses]
