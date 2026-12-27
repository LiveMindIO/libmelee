"""Reduce finalized Slippi recordings to grounded sword dance entry counters and positions."""

import argparse
import json
import struct
from itertools import groupby
from pathlib import Path

from recording_witness import DOLPHIN, SETTINGS, UNLOCK, archive_hashes, packets, recording

RECORD = "b17a1800c53a844cbab72206f2fd92d38b51e8d0197fcfc57da7cf9d39b02d9a"
MANIFEST = "978697d0073040a154152603c8f8420752cb772995336668efb3b639568bc8eb"


def verify_sample(pre: bytes, post: bytes, sample):
    frame, port = sample["frame"], sample["port"]
    key = frame, port - 1, 0
    if struct.unpack_from(">iBB", pre, 1) != key or struct.unpack_from(">5fIH", pre, 0x19) != tuple(sample["pad"]):
        raise ValueError(f"PRE_FRAME mismatch at {frame}:{port}")
    state = tuple(sample[k] for k in ("kind", "motion", "x", "y", "facing", "percent"))
    if (
        struct.unpack_from(">iBBBH4f", post, 1) != (*key, *state)
        or struct.unpack_from(">BI", post, 0x21) != (sample["stock"], sample["bits"])
        or post[0x2F] != sample["airborne"]
        or post[0x34] != sample["hurt"]
        or struct.unpack_from(">f", post, 0x49) != (sample["hitlag"],)
    ):
        raise ValueError(f"POST_FRAME mismatch at {frame}:{port}")


def verify_stream(events, game, posts):
    table = bytes(events[0]["data"])
    sizes = dict(struct.iter_unpack(">BH", table[2:]))
    sizes[0x35] = table[1]
    if (sizes[0x37], sizes[0x38], sizes[0x39]) != (66, 84, 6):
        raise ValueError("unexpected Slippi payload sizes")
    stream = iter(events)
    offset = 0

    def take(tag: int) -> bytes:
        nonlocal offset
        row = next(stream, None)
        if not row or row["event"] != "packet" or row["offset"] != offset:
            raise ValueError(f"missing packet at {offset}")
        length = sizes[tag] + 1
        offset += length
        if tag == 0x10:
            if row["tag_id"] != tag or row["length"] != length or len(bytes.fromhex(row["sha256"])) != 32:
                raise ValueError("invalid redacted packet")
            return b""
        data = bytes(row["data"])
        if len(data) != length or data[0] != tag:
            raise ValueError(f"wrong packet at {row['offset']}")
        return data

    take(0x35)
    start = take(0x36)
    if struct.unpack_from(">H", start, 0x13) != (32,):
        raise ValueError("expected Final Destination")
    for _ in range(10):
        take(0x10)
    for frame in range(game["first"], game["last"] + 1):
        if struct.unpack_from(">i", take(0x3A), 1) != (frame,):
            raise ValueError(f"wrong frame start at {frame}")
        inputs = take(0x37), take(0x37)
        for port, pre in enumerate(inputs, 1):
            verify_sample(pre, take(0x38), posts[port, frame])
        if struct.unpack_from(">ii", take(0x3C), 1) != (frame, frame):
            raise ValueError(f"wrong bookend at {frame}")
    if offset != game["game_end_offset"]:
        raise ValueError("wrong game end offset")
    if take(0x39)[1] != game["method"] or next(stream, None) is not None:
        raise ValueError("wrong game end")
    if offset != game["length"] or offset != game["declared"]:
        raise ValueError("wrong recording length")


def verify(rows, events, fighter, trial, hashes):
    if rows[:4] != [
        {
            "event": "source",
            "record_sha256": RECORD,
            "files": 62,
            "kind": fighter,
            "trial": trial,
            "run_sha256": hashes["run.py"],
            "capture_sha256": hashes["capture.py"],
        },
        {"event": "isolated", "revision": 2, "readonly": True, "unix_only": True},
        {"event": "profile", "unlock_all": True, "sha256": UNLOCK, "recording": True, "settings": SETTINGS},
        {"event": "build", "dolphin_sha256": DOLPHIN, "fighters": [fighter, fighter], "delay": 0},
    ]:
        raise ValueError("wrong capture source or profile")
    (probe,) = (r for r in rows if r["event"] == "disc_check")
    if (probe["sites"], probe["bytes_per_site"]) != (1, 16):
        raise ValueError("missing tick probe check")
    if [r["tick"] for r in rows if r["event"] == "origin"] != [150]:
        raise ValueError("unexpected input origin")
    if rows[-2:] != [{"event": "end", "tick": 300}, {"event": "reaped", "status": 0}]:
        raise ValueError("unclean recording shutdown")
    (game,) = (r for r in rows if r["event"] == "finalized")
    if (game["first"], game["pre_size"], game["game_end_size"]) != (-123, 66, 7) or game["last"] < 150:
        raise ValueError("unexpected recording window or packet size")
    posts = packets(rows, fighter, last=game["last"])
    verify_stream(events, game, posts)
    return posts


def reduce_port(posts, port: int, offset: int):
    samples = [r for (p, _), r in sorted(posts.items()) if p == port]
    spans = [list(g) for m, g in groupby(samples, key=lambda r: r["motion"]) if 349 <= m <= 366]
    starts = [(s[0]["frame"], s[0]["motion"]) for s in spans]
    if starts != [(28, 349), (43, 351), (67, 352 + offset), (95, 355 + offset)]:
        raise ValueError("wrong dance route")
    facing = 1 if port == 1 else -1
    previous = 14
    for span in spans:
        first = span[0]
        motion = first["motion"]
        before = posts[port, first["frame"] - 1]
        if before["motion"] != previous or any(before["pad"]) or len(span) < 6:
            raise ValueError("interrupted or incomplete dance entry")
        x = facing if motion == 349 else 0
        y = 1 - offset if motion >= 352 else 0
        direction = {-1: 0x40000, 0: 0, 1: 0x80000}[x] | {-1: 0x20000, 0: 0, 1: 0x10000}[y]
        if first["pad"] != [x, y, 0, 0, 0, direction | 0x200, 0x200]:
            raise ValueError("wrong B input")
        if any(r["hitlag"] or r["percent"] or r["airborne"] or r["stock"] != 4 for r in [before, *span]):
            raise ValueError("interrupted grounded dance")
        for i, row in enumerate(span):
            if row["facing"] != facing or abs(row["y"]) > 0.001 or (i and any(row["pad"])):
                raise ValueError("unexpected facing, height or input")
            if (row["raw"], row["parsed"]) != (i + int(motion == 349), i + 1):
                raise ValueError("unexpected raw or normalized dance counter")
        previous = motion
        if motion >= 352:
            yield {
                "fighter": first["kind"],
                "facing": int(first["facing"]),
                "motion": motion,
                "frame": first["frame"],
                "before": [before["motion"], int(before["raw"]), before["parsed"]],
                "raw": [int(r["raw"]) for r in span[:6]],
                "parsed": [r["parsed"] for r in span[:6]],
                "x": [before["x"], *(r["x"] for r in span[:6])],
            }


def extract(root: Path):
    hashes = archive_hashes(root, MANIFEST)
    for fighter, stem in ((18, "marth"), (26, "roy")):
        for offset, trial in enumerate(("up", "side", "down")):
            name = f"{stem}-{trial}"
            rows = recording(root, f"{name}.jsonl", hashes)
            events = recording(root, f"{name}.packets.jsonl", hashes)
            posts = verify(rows, events, fighter, trial, hashes)
            for port in (1, 2):
                yield from reduce_port(posts, port, offset)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    for record in list(extract(parser.parse_args().archive)):
        print(json.dumps(record, separators=(",", ":"), allow_nan=False))
