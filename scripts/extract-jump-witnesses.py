"""Reduce finalized Slippi PRE/POST pairs to jump inputs or movement clocks."""

import argparse
import json
from itertools import groupby
from pathlib import Path

from recording_witness import BASELINE, DOLPHIN, SETTINGS, UNLOCK, archive_hashes, packets, recording

TAPS = "1184bb0b3f3818b01b08484ccbd436a97556038028160e881f47d0e94eb96033"
HOLDS = "21f926b5e261f213a7c506a0ad8309ae1b3a86016b6cf7ac8b0f0b88908d25b9"
AERIALS = "69d6c4bb3e8ca69585e3ac0162ae0d17d819f71e6e80950cf9cc9778eebfa825"
X = 0x0400


def verify(rows, fighter, trial, hashes):
    aerial = isinstance(trial, int)
    recovered = trial == 0
    script = "failed/capture.py" if recovered else "capture.py"
    source = {"trial": trial} if trial in ("neutral", "back") else {"offset": trial if aerial else 1}
    build = {"delay": 24}
    if aerial:
        build = {"delay": 45, "back_port": 1 if trial == 1 else 2, "air_delay": (6, 9, 4)[trial]}
    if rows[:4] != [
        {
            "event": "source",
            "record_sha256": BASELINE,
            "files": 62,
            "kind": fighter,
            **source,
            "run_sha256": hashes["run.py"],
            "capture_sha256": hashes[script],
        },
        {"event": "isolated", "revision": 2, "readonly": True, "unix_only": True},
        {"event": "profile", "unlock_all": True, "sha256": UNLOCK, "recording": True, "settings": SETTINGS},
        {"event": "build", "dolphin_sha256": DOLPHIN, "fighters": [fighter, fighter], **build},
    ]:
        raise ValueError("wrong recording profile")
    (probe,) = (r for r in rows if r["event"] == "disc_check")
    if (probe["sites"], probe["bytes_per_site"]) != (1, 16):
        raise ValueError("wrong tick probe")
    reaped = {"event": "reaped", "status": 0}
    if recovered:
        # The original recorder rejected the processed stick bit after finalization.
        if fighter != 19 or rows[-2] != reaped or rows[-1]["event"] != "failure" or rows[-1]["lines"][-1] != 237:
            raise ValueError("unexpected capture failure")
    elif rows[-2:] != [{"event": "end", "tick": 380 if aerial else 850}, reaped]:
        raise ValueError("unclean shutdown")
    (game,) = (r for r in rows if r["event"] == "finalized")
    if (
        game["first"] != -123
        or game["last"] < (230 if aerial else 700)
        or game["pre_size"] != 66
        or game["game_end_size"] != 7
        or game["length"] != game["declared"]
        or game["length"] != game["game_end_offset"] + game["game_end_size"]
        or (aerial and game["game_end"] != 0x39)
    ):
        raise ValueError("unfinalized recording")
    return packets(rows, fighter, last=game["last"])


def reduce_port(posts, port, trial):
    samples = [row for (p, _), row in sorted(posts.items()) if p == port]
    aerial = isinstance(trial, int)
    edges = [r["frame"] for r in samples if r["pad"][-1] == X and not posts[port, r["frame"] - 1]["pad"][-1]]
    if len(edges) != (2 if aerial else 1):
        raise ValueError("wrong X edge count")
    first = edges[0]
    previous = posts[port, first - 1]
    if any(previous["pad"]) or previous["motion"] != (14 if aerial else 42) or previous["airborne"]:
        raise ValueError("wrong jump setup")
    spans = []
    for motion, group in groupby(samples, key=lambda r: r["motion"]):
        if motion not in (24, 25, 26, 27, 28, 32):
            continue
        span = list(group)
        if span[0]["bits"] != 0 or any(
            r["parsed"] != r["raw"] or int(r["raw"]) != r["raw"] or r["airborne"] != (motion != 24) for r in span
        ):
            raise ValueError("unexpected archived jump counter or air state")
        spans.append([span[0]["frame"], motion, [int(r["raw"]) for r in span]])
    end = spans[-1][0] + len(spans[-1][2]) if spans else first + 2
    window = [posts[port, i] for i in range(first - 1, end)]
    if any(r["hitlag"] or r["percent"] or r["stock"] != previous["stock"] for r in window):
        raise ValueError("interrupted jump")
    inputs = []
    for r in window:
        x, _, _, _, _, _, physical = r["pad"]
        processed = physical | {-1: 0x40000, 0: 0, 1: 0x80000}[x]
        if physical not in (0, X) or r["pad"] != [x, 0, 0, 0, 0, processed, physical]:
            raise ValueError("unexpected PRE_FRAME input")
        if physical:
            inputs.append([r["frame"], int(x)])
        if aerial and port == 1 and r["frame"] >= 258:
            if x != 1 or physical:
                raise ValueError("unexpected finish input")
        elif x and (not physical or x != -r["facing"]):
            raise ValueError("expected opposite-facing X")
    return {
        "x": inputs,
        "finish": 258 if aerial and port == 1 and end > 258 else None,
        "edge": [[r["motion"], int(r["raw"]), r["parsed"]] for r in window[:2]],
        "spans": spans,
    }


def movement_spans(posts, port):
    samples = [r for (p, _), r in sorted(posts.items()) if p == port]
    for motion, group in groupby(samples, key=lambda r: r["motion"]):
        if motion not in (21, 253, 38):
            continue
        span = list(group)
        start = span[0]["frame"]
        pad = [1, 0, 0, 0, 0, 0x80000, 0] if motion == 21 else [0] * 7
        if span[0]["bits"] or any(
            r["pad"] != pad
            or r["hitlag"]
            or r["percent"]
            or r["stock"] != span[0]["stock"]
            or r["airborne"] != (motion != 21)
            or r["parsed"] != int(r["raw"])
            for r in span
        ):
            raise ValueError("unexpected movement input, counter or interruption")
        before = posts[port, start - 1]
        after = posts[port, start + len(span)]
        yield {
            "port": port,
            "frame": start,
            "motion": motion,
            "before": [before["motion"], before["raw"]],
            "after": [after["motion"], after["raw"]],
            "raw": [int(r["raw"]) if r["raw"].is_integer() else r["raw"] for r in span],
            "hurt": [[state, len(list(rows))] for state, rows in groupby(span, key=lambda r: r["hurt"])],
        }


def extract(root: Path, *, movement: bool = False):
    for folder, manifest, trials in (
        ("landing-input", TAPS, ("tap",)),
        ("landing-reversed", HOLDS, ("neutral", "back")),
        ("aerial-input", AERIALS, (0, 1, 2)),
    ):
        archive = root / folder
        extra = ("failed/capture.py",) if manifest == AERIALS else ()
        hashes = archive_hashes(archive, manifest, *extra)
        for fighter, stem in ((9, "peach"), (19, "zelda")):
            for trial in trials:
                if (fighter, trial) in ((9, 0), (19, 1)):
                    continue
                prefix = "failed/" if trial == 0 else ""
                name = f"{prefix}{stem}-{1 if trial == 'tap' else trial}.jsonl"
                posts = verify(recording(archive, name, hashes), fighter, trial, hashes)
                if movement:
                    for port in (1, 2):
                        for span in movement_spans(posts, port):
                            yield {"fighter": fighter, "trial": trial, **span}
                else:
                    yield {"fighter": fighter, "trial": trial, "ports": [reduce_port(posts, p, trial) for p in (1, 2)]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--movement", action="store_true", help="Emit runs, ledge waits and tumbles instead")
    args = parser.parse_args()
    for record in extract(args.archive, movement=args.movement):
        print(json.dumps(record, separators=(",", ":"), allow_nan=False))
