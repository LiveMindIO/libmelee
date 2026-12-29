"""Print numeric Squall Hammer witnesses from the pinned private archive.

Each line: [transfer trial flag, port, entry frame, Popo, Nana]. Each fighter: [previous POST,
69 rows of [PRE, POST, raw, archived public, processed B, active slots]].
Each slot: [ID, state, damage word, damage float as an exact integer].
"""

import argparse
import hashlib
import json
import struct
from pathlib import Path

from recording_witness import DOLPHIN, SETTINGS, UNLOCK, archive_hashes, recording

MANIFEST = "7c3b76ef71771918bb9ba2ae1570433bd7287577fa157163842fd2a526c6ade0"
RECORD = "ff9714ec3ca64cb4961951bd101bae83d8f459b099fd6cf482f883d38c24d892"


def decode(events, game, port: int):
    records = iter(enumerate(events, 1))
    sizes: dict[int, int] = {}
    offset = 0
    retained = hashlib.sha256()

    def packet(tag: int) -> tuple[int, bytes]:
        nonlocal offset
        line, event = next(records)
        if event["event"] != "packet" or event["offset"] != offset:
            raise ValueError("broken packet alignment")
        if tag == 0x10:
            if event["tag_id"] != tag or event["length"] != 517 or len(bytes.fromhex(event["sha256"])) != 32:
                raise ValueError("wrong omitted packet")
            offset += 517
            return line, b""
        data = bytes(event["data"])
        if data[0] != tag or len(data) != 1 + (data[1] if tag == 0x35 else sizes[tag]):
            raise ValueError("unexpected packet type or size")
        offset += len(data)
        retained.update(data)
        return line, data

    sizes.update(struct.iter_unpack(">BH", packet(0x35)[1][2:]))
    start = packet(0x36)[1]
    if start[1:5] != bytes((3, 19, 1, 0)) or start[19:21] != bytes((0, 32)):
        raise ValueError("wrong Slippi version or stage")
    for _ in range(10):
        packet(0x10)
    first, last = game["first"], game["last"]
    if first != -123 or game["posts"] != 3 * (last + 124) or (sizes[55], sizes[56]) != (66, 84):
        raise ValueError("incomplete match")
    order = (10, 11, 1) if port == 1 else (1, 10, 11)
    frames = {}
    for frame in range(first, last + 1):
        if struct.unpack_from(">i", packet(0x3A)[1], 1) != (frame,):
            raise ValueError("missing frame start")
        for tag in (55, 56):
            for kind in order:
                line, data = packet(tag)
                index = (3 - port if kind == 1 else port) - 1
                if struct.unpack_from(">iBB", data, 1) != (frame, index, int(kind == 11)):
                    raise ValueError("wrong frame, port or follower")
                if tag == 56 and data[7] != kind:
                    raise ValueError("wrong fighter")
                frames[frame, kind, tag] = line, data
        if struct.unpack_from(">ii", packet(0x3C)[1], 1) != (frame, frame):
            raise ValueError("wrong bookend")
    if (
        offset != game["game_end_offset"]
        or packet(0x39)[1] != bytes((57, 2, 255, port - 1, 2 - port, 255, 255))
        or game["method"] != 2
        or game["game_end_size"] != 7
        or not offset == game["declared"] == game["length"] > 0
        or next(records, None) is not None
        or frames[last, 1, 56][1][33] != 0
    ):
        raise ValueError("missing terminal GAME_END or invalid final length")
    return frames, retained.hexdigest()


def align(rows, frames, port: int, limit: int):
    native = {}
    for line, row in enumerate(rows, 1):
        if row["event"] != "before":
            continue
        key = frame, kind = row["tick"] - 124, row["kind"]
        _, post = frames[frame, kind, 56]
        if (
            key in native
            or row["port"] != (3 - port if kind == 1 else port)
            or row["follower"] != (kind == 11)
            or row["motion"] != int.from_bytes(post[8:10], "big")
            or struct.pack(">f", row["raw"]) != post[34:38]
            or row["bits"] != int.from_bytes(post[34:38], "big")
            or (row["x"], row["y"]) != struct.unpack_from(">ff", post, 10)
            or not row["hitlag"] == row["percent"] == struct.unpack_from(">f", post, 73)[0] == 0
            or struct.unpack_from(">f", post, 22)[0] != 0
        ):
            raise ValueError(f"native mismatch at {key}")
        native[key] = line, row
    if set(native) != {(t, k) for t in range(26, limit + 1) for k in (1, 10, 11)}:
        raise ValueError("incomplete native window")
    return native


def fighter(start: int, kind: int, native, frames, samples):
    previous = native[start - 1, kind][1]["motion"]
    result = []
    for frame in range(start, start + 69):
        line, n = native[frame, kind]
        pre_line, pre = frames[frame, kind, 55]
        post_line, _ = frames[frame, kind, 56]
        motion = int.from_bytes(pre[11:13], "big")
        buttons = int.from_bytes(pre[45:49], "big")
        raw = int(n["raw"])
        slots = [list(map(int, slot)) for slot in n["slots"]]
        sample = samples.pop((frame, kind))
        if (
            slots != n["slots"]
            or sample
            != dict(
                frame=frame,
                kind=kind,
                pre=motion,
                motion=n["motion"],
                raw=raw,
                public=raw,
                processed=buttons,
                slots=slots,
                native_line=line,
                pre_line=pre_line,
                post_line=post_line,
            )
            or raw != n["raw"]
        ):
            raise ValueError("archived Console or slot discrepancy")
        result.append([motion, n["motion"], raw, sample["public"], int(bool(buttons & 512)), slots])
    return [previous, result]


def reduce_squall(root: Path):
    hashes = archive_hashes(
        root, MANIFEST, "run-v1.py", "capture-v1.py", "capture-v2.py", "capture-v3.py", "verify.py", "verified.json"
    )
    reports = json.loads((root / "verified.json").read_bytes())
    for version, report in zip((3, 4, 1, 2), reports, strict=True):
        port = report["source"]["leader"]
        transfer = version > 2
        stem = f"transfer-{port}" if transfer else f"failed/squall-{port}"
        log, packets = stem + ".jsonl", stem + ".packets.jsonl"
        rows = recording(root, log, hashes)
        events = recording(root, packets, hashes)
        source, isolation, profile, build = rows[:4]
        (game,) = (r for r in rows if r["event"] == "finalized")
        if (
            port != 1 + (version - 1) % 2
            or source != report["source"]
            or source["record_sha256"] != RECORD
            or source["run_sha256"] != hashes["run.py" if transfer else "run-v1.py"]
            or source["capture_sha256"] != hashes["capture.py" if version == 4 else f"capture-v{version}.py"]
            or isolation != dict(event="isolated", revision=2, readonly=True, unix_only=True)
            or profile != dict(event="profile", unlock_all=True, sha256=UNLOCK, recording=True, settings=SETTINGS)
            or build["dolphin_sha256"] != DOLPHIN
            or dict(event="disc_check", sites=1, bytes_per_site=16) not in rows
            or dict(event="reaped", status=0) not in rows
            or game != report["finalized"]
            or report["log_sha256"] != hashes[log]
            or report["packets_sha256"] != hashes[packets]
        ):
            raise ValueError("wrong capture provenance")
        frames, digest = decode(events, game, port)
        if digest != report["projection_sha256"]:
            raise ValueError("wrong retained stream")
        native = align(rows, frames, port, 400 if transfer else 540)
        samples = {(s["frame"], s["kind"]): s for s in report["samples"]}
        for start in (60, 260) if transfer else (60, 220, 390):
            yield [int(transfer), port, start, *(fighter(start, k, native, frames, samples) for k in (10, 11))]
        if samples:
            raise ValueError("unexpected extra samples")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    trials = list(reduce_squall(parser.parse_args().archive))
    for trial in trials:
        print(json.dumps(trial, separators=(",", ":")))
