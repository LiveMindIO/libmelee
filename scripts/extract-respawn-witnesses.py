"""Reduce eight finalized Slippi recordings to entry, movement and halo counters."""

import argparse
import hashlib
import json
from itertools import groupby, pairwise
from pathlib import Path

from recording_witness import DOLPHIN, SETTINGS, UNLOCK, packets

MANIFEST = "696e5de6262dae7defa54298d1ae428ae90feb7c6df197d28d5c1be35211f12e"
BASELINE = "5851577dbe73a845a0c6de0a27565d19b16d9304b4771d2c58984638d260718a"


def verify(rows, fighter, delay, hashes):
    if rows[:4] != [
        {
            "event": "source",
            "record_sha256": BASELINE,
            "files": 62,
            "kind": fighter,
            "delay": delay,
            "run_sha256": hashes["run.py"],
            "capture_sha256": hashes["capture.py"],
        },
        {"event": "isolated", "revision": 2, "readonly": True, "unix_only": True},
        {"event": "profile", "unlock_all": True, "sha256": UNLOCK, "recording": True, "settings": SETTINGS},
        {"event": "build", "dolphin_sha256": DOLPHIN, "fighters": [fighter, fighter], "delay": delay},
    ]:
        raise ValueError("wrong capture source or profile")
    if rows[-2:] != [{"event": "end", "tick": 850}, {"event": "reaped", "status": 0}]:
        raise ValueError("unclean recording shutdown")
    (check,) = (r for r in rows if r["event"] == "disc_check")
    if (check["sites"], check["bytes_per_site"]) != (1, 16):
        raise ValueError("missing tick probe check")
    (game,) = (r for r in rows if r["event"] == "finalized")
    if (game["pre_size"], game["first"], game["last"]) != (66, -123, 700):
        raise ValueError("wrong recording window")
    return packets(rows, fighter, last=700)


def reduce_port(posts, port):
    samples = [posts[port, frame] for frame in range(-123, 701)]
    (start,) = (r["frame"] for r in samples if r["motion"] == 12 and r["bits"] == 0)
    window = [posts[port, frame] for frame in range(start - 1, start + 301)]
    if (
        [r["motion"] for r in window] != [0, *([12] * 60), *([13] * 240), 29]
        or window[0]["raw"] != -1
        or any(r["stock"] != 3 or any(r["pad"]) for r in window)
        or [r["hurt"] for r in window] != [0] * 301 + [1]
    ):
        raise ValueError("unexpected respawn boundary, input or hurtbox state")
    for motion, group in groupby(samples, key=lambda r: r["motion"]):
        if motion not in (12, 13, 14, 29, 42, 323):
            continue
        span = list(group)
        first = span[0]
        if first["bits"] != 0 or any(
            r["raw"] != int(r["raw"]) or r["parsed"] != first["parsed"] + r["raw"] for r in span
        ):
            raise ValueError("expected raw zero and a constant parser offset")
        deltas = (int(b["raw"] - a["raw"]) for a, b in pairwise(span))
        runs = [[step, len(list(repeats))] for step, repeats in groupby(deltas)]
        prior = posts[port, first["frame"] - 1]
        yield [first["frame"], prior["motion"], motion, first["parsed"], runs]


def extract(root: Path):
    manifest = (root / "SHA256SUMS").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST:
        raise ValueError("wrong recording manifest")
    hashes = {name: digest for digest, name in (line.split() for line in manifest.decode("ascii").splitlines())}
    for name in ("run.py", "capture.py"):
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"unverified harness: {name}")
    for fighter, stem in ((7, "sheik"), (9, "peach"), (17, "luigi"), (19, "zelda")):
        for delay, suffix in ((24, ""), (67, "-67")):
            name = f"{stem}{suffix}.jsonl"
            data = (root / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != hashes[name]:
                raise ValueError(f"unverified recording: {name}")
            posts = verify(list(map(json.loads, data.splitlines())), fighter, delay, hashes)
            yield {"fighter": fighter, "delay": delay, "ports": [list(reduce_port(posts, p)) for p in (1, 2)]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    for record in extract(parser.parse_args().archive):
        print(json.dumps(record, separators=(",", ":"), allow_nan=False))
