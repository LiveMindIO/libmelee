"""Reduce finalized Slippi recordings paired with native observations and scheduled inputs."""

import argparse
import json
import struct
from itertools import groupby
from pathlib import Path

from cargo_clocks import extract_cargo
from cliff_timeouts import CLIFF_MANIFEST, reduce_timeout
from dance_windows import ARCHIVES, reduce_windows
from guard_clocks import GUARD_MANIFEST, YOSHI_STARTS, reduce_guard
from knockdown_clocks import ARCHIVES as LAUNCHES
from knockdown_clocks import reduce_launch
from recording_witness import DOLPHIN, SETTINGS, UNLOCK, archive_hashes, packets, recording
from reflector_inputs import extract_reflector
from wavedash_clocks import WAVEDASH_MANIFEST, reduce_wavedash

RECORD = "b17a1800c53a844cbab72206f2fd92d38b51e8d0197fcfc57da7cf9d39b02d9a"
MOVEMENT_RECORD = "725cf8903cb9e8ca86ba17db18a7c30d59cf11718ef9e4be7b186acaa97e4dcb"
WAVEDASH_RECORD = "53b130d4eeee1004abc17764f2f6ddf95cab9a8c020b41549efdbf0044dfc3f0"
GUARD_RECORD = "47a834254aaa7067362a584a5fda28ff3ff5b006397abd0674ca55da1b549381"
DANCES = "978697d0073040a154152603c8f8420752cb772995336668efb3b639568bc8eb"
THIRDS = "636473da4f4ec73d0e5db2c0e853716a97c3c27bb06b58c740a3d9ff1d013eae"
GRABS = "4673b60166eb5358b59fc9705155ebad4e6b69e38cbc80f73609ac567bac0849"


def verify_sample(pre: bytes, post: bytes, sample):
    frame, port = sample["frame"], sample["port"]
    key = frame, port - 1, 0
    if struct.unpack_from(">iBB", pre, 1) != key or struct.unpack_from(">5fIH", pre, 0x19) != tuple(sample["pad"]):
        raise ValueError(f"PRE_FRAME mismatch at {frame}:{port}")
    state = tuple(sample[k] for k in ("kind", "motion", "x", "y", "facing", "percent"))
    if (
        struct.unpack_from(">iBBBH4f", post, 1) != (*key, *state)
        or ("shield" in sample and struct.unpack_from(">f", post, 0x1A) != (sample["shield"],))
        or struct.unpack_from(">BI", post, 0x21) != (sample["stock"], sample["bits"])
        or ("flags" in sample and post[0x26:0x2B].hex() != sample["flags"])
        or ("stun" in sample and struct.unpack_from(">f", post, 0x2B) != (sample["stun"],))
        or post[0x2F] != sample["airborne"]
        or ("jumps" in sample and post[0x32] != sample["jumps"])
        or post[0x34] != sample["hurt"]
        or struct.unpack_from(">f", post, 0x49) != (sample["hitlag"],)
    ):
        raise ValueError(f"POST_FRAME mismatch at {frame}:{port}")


def verify_stream(events, game, posts, stage: int):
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
    if struct.unpack_from(">H", start, 0x13) != (stage,):
        raise ValueError(f"expected stage {stage}")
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


def verify(
    rows, events, fighter, trial, hashes, *, stage=32, record=RECORD, end_tick=300, fighters=None, defender=None
):
    if fighters is None:
        fighters = (fighter, fighter)
    build = {"delay": 0} if defender is None else {"defender": defender, "trial": trial}
    if rows[:4] != [
        {
            "event": "source",
            "record_sha256": record,
            "files": 62,
            "kind": fighter,
            "trial": trial,
            "run_sha256": hashes["run.py"],
            "capture_sha256": hashes["capture.py"],
            **({} if defender is None else {"defender": defender}),
        },
        {"event": "isolated", "revision": 2, "readonly": True, "unix_only": True},
        {"event": "profile", "unlock_all": True, "sha256": UNLOCK, "recording": True, "settings": SETTINGS},
        {"event": "build", "dolphin_sha256": DOLPHIN, "fighters": list(fighters), **build},
    ]:
        raise ValueError("wrong capture source or profile")
    (probe,) = (r for r in rows if r["event"] == "disc_check")
    if (probe["sites"], probe["bytes_per_site"]) != (1, 16):
        raise ValueError("missing tick probe check")
    if [r["tick"] for r in rows if r["event"] == "origin"] != [150]:
        raise ValueError("unexpected input origin")
    if rows[-2:] != [{"event": "end", "tick": end_tick}, {"event": "reaped", "status": 0}]:
        raise ValueError("unclean recording shutdown")
    (game,) = (r for r in rows if r["event"] == "finalized")
    if (game["first"], game["pre_size"], game["game_end_size"]) != (-123, 66, 7) or game["last"] < 150:
        raise ValueError("unexpected recording window or packet size")
    posts = packets(rows, fighters, last=game["last"])
    verify_stream(events, game, posts, stage)
    return posts


def reduce_dance(posts, port: int, offset: int, *, thirds: bool = False):
    samples = [r for (p, _), r in sorted(posts.items()) if p == port]
    spans = [list(g) for m, g in groupby(samples, key=lambda r: r["motion"]) if 349 <= m <= 366]
    starts = [(s[0]["frame"], s[0]["motion"]) for s in spans]
    route = [(28, 349), (43, 351), (67, 352 + offset)]
    if thirds:
        route.append((113, 14))
    else:
        route.extend([(95, 355 + offset), (155 if offset == 2 else 145, 14)])
    if starts != route[:-1]:
        raise ValueError("wrong dance route")
    facing = 1 if port == 1 else -1
    previous = 14
    for span, (next_frame, next_motion) in zip(spans, route[1:], strict=True):
        first = span[0]
        motion = first["motion"]
        before = posts[port, first["frame"] - 1]
        if before["motion"] != previous or any(before["pad"]) or len(span) != next_frame - first["frame"]:
            raise ValueError("interrupted or incomplete dance span")
        after = posts.get((port, next_frame))
        if after is None or (after["motion"], after["raw"], after["parsed"]) != (next_motion, 0, 1):
            raise ValueError("wrong dance successor")
        if next_motion == 14 and any(after["pad"]):
            raise ValueError("expected neutral return to standing")
        x = facing if motion == 349 else 0
        y = 1 - offset if motion >= 352 else 0
        direction = {-1: 0x40000, 0: 0, 1: 0x80000}[x] | {-1: 0x20000, 0: 0, 1: 0x10000}[y]
        if first["pad"] != [x, y, 0, 0, 0, direction | 0x200, 0x200]:
            raise ValueError("wrong B input")
        for row in [before, *span, after]:
            if row["hitlag"] or row["percent"] or row["airborne"] or row["stock"] != 4:
                raise ValueError("interrupted grounded dance")
            if row["facing"] != facing or abs(row["y"]) > 0.001 or not -61 < row["x"] * facing < -28:
                raise ValueError("expected inward dance away from edges and the opponent")
            if row["x"] != -posts[3 - port, row["frame"]]["x"]:
                raise ValueError("asymmetric dance positions")
        for i, row in enumerate(span):
            if row["frame"] != first["frame"] + i or (i and any(row["pad"])):
                raise ValueError("unexpected dance frame or input")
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
                "raw": [int(r["raw"]) for r in span],
                "parsed": [r["parsed"] for r in span],
                "x": [before["x"], *(r["x"] for r in span)],
                "after": [after["motion"], int(after["raw"]), after["parsed"]],
                "after_x": after["x"],
            }


def reduce_grab(posts, port: int):
    facing = 1 if port == 1 else -1
    forward = 0x80000 if port == 1 else 0x40000
    dash = [facing, 0, 0, 0, 0, forward, 0]
    grab = [facing, 0, 0, 0, struct.unpack(">f", struct.pack(">f", 0.35))[0], forward | 0x80000110, 0x10]
    for frame in range(27, 75):
        row = posts[port, frame]
        if row["hitlag"] or row["percent"] or row["airborne"] or row["stock"] != 4:
            raise ValueError("interrupted grounded grab")
        if row["facing"] != facing or abs(row["y"]) > 0.001 or not -61 < row["x"] * facing < -12:
            raise ValueError("expected inward movement away from edges and the opponent")
        pad = dash if 28 <= frame < 34 else grab if frame == 34 else [0] * 7
        if row["pad"] != pad:
            raise ValueError(f"unexpected grab input at {frame}")
        if frame == 27:
            if row["motion"] != 14:
                raise ValueError("expected standing start")
            continue
        if frame <= 33:
            expected = 20, frame - 27, frame - 27
        elif frame <= 73:
            expected = 214, frame - 34, frame - 33
        else:
            expected = 14, 0, 1
        if (row["motion"], row["raw"], row["parsed"]) != expected:
            raise ValueError(f"wrong grab sequence at {frame}")
    return {
        "fighter": posts[port, 34]["kind"],
        "facing": facing,
        "frame": 34,
        "raw": [int(posts[port, i]["raw"]) for i in range(34, 74)],
        "x": [posts[port, i]["x"] for i in range(33, 74)],
    }


def extract_guards(root: Path):
    base = root, archive_hashes(root, GUARD_MANIFEST)
    starts = {trial: (root / trial, archive_hashes(root / trial, digest)) for trial, digest in YOSHI_STARTS}
    for fighter, stem in ((9, "peach"), (14, "yoshi")):
        trials = {"hold": base, "lift": base, **({"short": base} if fighter == 9 else starts)}
        for defender in (1, 2):
            fighters = (fighter, 1) if defender == 1 else (1, fighter)
            for trial, (archive, hashes) in trials.items():
                name = f"{stem}-{defender}-{trial}"
                rows = recording(archive, f"{name}.jsonl", hashes)
                events = recording(archive, f"{name}.packets.jsonl", hashes)
                posts = verify(
                    rows,
                    events,
                    fighter,
                    trial,
                    hashes,
                    record=GUARD_RECORD,
                    end_tick=484,
                    fighters=fighters,
                    defender=defender,
                )
                yield reduce_guard(rows, events, posts, defender, trial)


def extract_wavedash(root: Path):
    hashes = archive_hashes(root, WAVEDASH_MANIFEST)
    for fighter, stem in ((1, "fox"), (9, "peach"), (19, "zelda")):
        rows = recording(root, f"{stem}-30.jsonl", hashes)
        events = recording(root, f"{stem}-30.packets.jsonl", hashes)
        posts = verify(rows, events, fighter, "30", hashes, record=WAVEDASH_RECORD, end_tick=554)
        yield from reduce_wavedash(rows, events, posts, fighter)


def extract_launches(root: Path):
    for folder, digest, trials in LAUNCHES:
        archive = root / folder
        hashes = archive_hashes(archive, digest)
        for stem, fighter, parameter in trials:
            for target in (1, 2):
                trial = f"{target}-{parameter}"
                rows = recording(archive, f"{stem}-{trial}.jsonl", hashes)
                events = recording(archive, f"{stem}-{trial}.packets.jsonl", hashes)
                fighters = (fighter, 1) if target == 1 else (1, fighter)
                posts = verify(
                    rows, events, fighter, trial, hashes, record=MOVEMENT_RECORD, end_tick=634, fighters=fighters
                )
                yield reduce_launch(rows, posts, target, parameter)


def extract_cliff(root: Path):
    hashes = archive_hashes(root, CLIFF_MANIFEST)
    for port in (1, 2):
        trial = f"{port}-145"
        rows = recording(root, f"peach-{trial}.jsonl", hashes)
        events = recording(root, f"peach-{trial}.packets.jsonl", hashes)
        posts = verify(rows, events, 9, trial, hashes, stage=3, record=MOVEMENT_RECORD, end_tick=1124)
        yield reduce_timeout(rows, posts, port)


def extract_windows(root: Path):
    for folder, digest, trials in ARCHIVES:
        archive = root / folder
        hashes = archive_hashes(archive, digest)
        for fighter, stem in ((18, "marth"), (26, "roy")):
            for trial in trials:
                name = f"{stem}-{trial}"
                rows = recording(archive, f"{name}.jsonl", hashes)
                events = recording(archive, f"{name}.packets.jsonl", hashes)
                posts = verify(rows, events, fighter, trial, hashes)
                yield from reduce_windows(rows, posts, fighter, trial)


def extract(root: Path, *, grabs: bool, thirds: bool):
    if grabs:
        hashes = archive_hashes(root, GRABS)
        for fighter, name in ((0, "mario"), (4, "kirby"), (8, "ness"), (17, "luigi"), (21, "doc"), (23, "pichu")):
            rows = recording(root, f"{name}-grab.jsonl", hashes)
            events = recording(root, f"{name}-grab.packets.jsonl", hashes)
            posts = verify(rows, events, fighter, "grab", hashes)
            for port in (1, 2):
                yield reduce_grab(posts, port)
        return
    hashes = archive_hashes(root, THIRDS if thirds else DANCES)
    for fighter, stem in ((18, "marth"), (26, "roy")):
        for offset, trial in enumerate(("up", "side", "down")):
            name = f"{stem}-{trial}"
            rows = recording(root, f"{name}.jsonl", hashes)
            events = recording(root, f"{name}.packets.jsonl", hashes)
            posts = verify(rows, events, fighter, trial, hashes)
            for port in (1, 2):
                yield from reduce_dance(posts, port, offset, thirds=thirds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--grabs", action="store_true", help="reduce running grabs instead of sword dances")
    group.add_argument("--thirds", action="store_true", help="reduce sword dances without a fourth input")
    group.add_argument("--windows", action="store_true", help="reduce dance input trials under the trace root")
    group.add_argument("--cliff", action="store_true", help="reduce mirrored Peach ledge timeouts")
    group.add_argument("--knockdown", action="store_true", help="reduce Fox launches under the trace root")
    group.add_argument("--wavedash", action="store_true", help="reduce mirrored 30-degree wavedash trials")
    group.add_argument("--guard", action="store_true", help="reduce Peach and Yoshi shield trials")
    group.add_argument("--cargo", action="store_true", help="reduce mirrored Battlefield DK cargo trials")
    group.add_argument("--reflector", action="store_true", help="reduce Fox and Falco grounded jump trials")
    args = parser.parse_args()
    if args.cargo:
        records = extract_cargo(args.archive, verify_stream)
    elif args.reflector:
        records = extract_reflector(args.archive, verify)
    elif args.guard:
        records = extract_guards(args.archive)
    elif args.wavedash:
        records = extract_wavedash(args.archive)
    elif args.knockdown:
        records = extract_launches(args.archive)
    elif args.cliff:
        records = extract_cliff(args.archive)
    elif args.windows:
        records = extract_windows(args.archive)
    else:
        records = extract(args.archive, grabs=args.grabs, thirds=args.thirds)
    for record in list(records):
        print(json.dumps(record, separators=(",", ":"), allow_nan=False))
