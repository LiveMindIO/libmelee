"""Verify grounded Reflector inputs in the finalized Fox and Falco recordings.

Rows: fighter, trial index, port, startup frame, B release frame, return to standing,
then consecutive [PRE motion, physical buttons, POST motion, raw, archived public]
from one frame before startup through one past both release and squat/end entry.
"""

import struct
from itertools import pairwise
from pathlib import Path

from recording_witness import archive_hashes, recording

RECORD = "47a834254aaa7067362a584a5fda28ff3ff5b006397abd0674ca55da1b549381"
MANIFEST = "866b4f4ab11afad99a94e5eca978dfd73184cdc9026ee258af6e18a1c6c8ff4a"
LATE_MANIFEST = "78cf345c41f083fdd4a5d6ccaba5603882162a1964b52978ecaf6acdefeb1e41"
TRIALS = (("fresh", 1055), ("held", 1036), ("release", 965), ("late", 1062))
B, X, Y = 0x200, 0x400, 0x800


def verify_native(rows, posts, last: int) -> None:
    (alignment,) = (r for r in rows if r["event"] == "aligned")
    count = 2 * (last - 39)
    if alignment != {
        "event": "aligned",
        "stage": "FINAL_DESTINATION",
        "first": 40,
        "last": last,
        "tick_minus_post": 124,
        "count": count,
        "shifted_mismatches": {"-1": count, "1": count},
    }:
        raise ValueError("unexpected native observation window")
    reads = (r for r in rows if r["event"] == "before")
    keys = ((port, frame) for frame in range(40, last + 1) for port in (1, 2))
    for read, (port, frame) in zip(reads, keys, strict=True):
        if (read["port"], read["tick"] - 124) != (port, frame):
            raise ValueError("misplaced native sample")
        for delta in (-1, 0, 1):
            sample = posts[port, frame + delta]
            match = all(sample[k] == read[k] for k in ("motion", "raw", "x", "y"))
            if match != (delta == 0):
                raise ValueError(f"ambiguous or mismatched native state at {port}:{frame}")
        post, prev = posts[port, frame], posts[port, frame - 1]
        motion = post["motion"]
        raw = prev["raw"] + 1 if prev["motion"] == motion else int(motion == 360)
        if (post["raw"], post["parsed"]) != (raw, raw + int(motion != 360)):
            raise ValueError(f"wrong raw or archived counter at {port}:{frame}")
        air = int(motion == 25)
        if (
            post["stock"] != 4
            or post["percent"]
            or post["hitlag"]
            or post["hurt"] != (2 if motion == 360 and raw == 1 else 0)
            or post["facing"] != 3 - 2 * port
            or post["x"] != (-60 if port == 1 else 60)
            or (post["airborne"], post["jumps"]) != (air, 2 - air)
            or (not air and abs(post["y"]) > 0.001)
            or (motion, post["y"]) != (posts[3 - port, frame]["motion"], posts[3 - port, frame]["y"])
        ):
            raise ValueError(f"interrupted or asymmetric trial at {port}:{frame}")


def pre_motions(events, posts, last: int):
    motions = {}
    for event in events:
        data = event.get("data")
        if not data or data[0] != 0x37:
            continue
        packet = bytes(data)
        frame, index = struct.unpack_from(">iB", packet, 1)
        if not 40 <= frame <= last:
            continue
        port = index + 1
        prev, post = posts[port, frame - 1], posts[port, frame]
        motion, x, y, facing = struct.unpack_from(">H3f", packet, 11)
        expected = prev["motion"]
        if expected == 360 and prev["raw"] == 3:
            expected = 361
        elif (expected, post["motion"]) in ((361, 363), (363, 14), (24, 25), (42, 14)):
            expected = post["motion"]
        if motion != expected or (x, y, facing) != (prev["x"], prev["y"], prev["facing"]):
            raise ValueError(f"unexpected PRE_FRAME state at {port}:{frame}")
        if struct.unpack_from(">ff", packet, 51) != (0, 0):
            raise ValueError(f"unexpected trigger input at {port}:{frame}")
        motions[port, frame] = motion
    return motions


def case_buttons(case):
    port, start, mode, offset = (case[k] for k in ("port", "start", "mode", "offset"))
    jump, other = ("X", "Y") if port == 1 else ("Y", "X")
    buttons = {t: "B" for t in range(start, case["release"])}
    if mode == "no_jump" and offset is None:
        return buttons
    edge = start + offset
    if mode in ("hold", "opposite", "reset"):
        for t in range(start + 2, edge + 1):
            buttons[t] = buttons.get(t, "") + jump
        if mode == "opposite":
            buttons[edge] += other
        if mode == "reset":
            buttons[edge + 2] = buttons.get(edge + 2, "") + jump
    else:
        expected = "release_at_edge"
        if edge != case["release"]:
            expected = "keep" if edge < case["release"] else "after_release"
        if mode != expected:
            raise ValueError("wrong B history for jump edge")
        buttons[edge] = buttons.get(edge, "") + jump
    return buttons


def verify_route(case, changes, samples, fighter: int) -> int:
    if changes != case["transitions"] or samples[0][2] != 14 or samples[-1][2] != 14:
        raise ValueError("wrong transitions or missing standing control")
    starts = [t for t, state in changes if state[0] == 24]
    if starts != case["jumps"] or len(starts) > 1:
        raise ValueError("wrong jump count")
    start = case["start"]
    exit_frame = starts[0] if starts else max(start + 21, case["release"] + 1)
    route = [(start, 360)]
    if exit_frame > start + 3:
        route.append((start + 3, 361))
    if starts:
        launch = exit_frame + (3 if fighter == 1 else 5)
        land = launch + (21 if fighter == 1 else 25)
        route.extend(((exit_frame, 24), (launch, 25), (land, 42), (land + 30, 14)))
    else:
        route.extend(((exit_frame, 363), (exit_frame + 18, 14)))
    if [(t, state[0]) for t, state in changes] != route:
        raise ValueError("unexpected Reflector exit or recovery")
    for previous, current in pairwise(samples):
        edge = current[1] & ~previous[1] & (X | Y)
        if (previous[2] != 24 and current[2] == 24) != bool(edge and current[0] == 361):
            raise ValueError("jump edge disagrees with PRE and POST motions")
    return exit_frame


def reduce_cases(rows, posts, pre, fighter: int, trial: int, last: int):
    cases = [r for r in rows if r["event"] == "case"]
    count = 12 if TRIALS[trial][0] == "late" else 14
    if [c["port"] for c in cases] != [1] * count + [2] * count:
        raise ValueError("missing or misplaced Reflector cases")
    for port in (1, 2):
        if any(posts[port, t]["motion"] != 14 or any(posts[port, t]["pad"]) for t in range(40, 50)):
            raise ValueError("missing neutral lead-in")
        commands = []
        jumps = 0
        expected_start = 50
        for case in cases[(port - 1) * count : port * count]:
            start, release = case["start"], case["release"]
            if start != expected_start or not start < release <= start + 27:
                raise ValueError("wrong trial start or B release")
            offset = case["offset"]
            gap = 62 if TRIALS[trial][0] == "late" else 65
            stop = start + (55 if offset is None else gap + offset + 2 * (case["mode"] == "reset"))
            expected_start = stop
            buttons = case_buttons(case)
            changes = []
            samples = []
            for frame in range(start - 1, stop):
                post = posts[port, frame]
                keys = buttons.get(frame)
                mask = sum({"B": B, "X": X, "Y": Y}[k] for k in keys or "")
                down = frame == start
                if post["pad"] != [0, -int(down), 0, 0, 0, mask | (0x20000 if down else 0), mask]:
                    raise ValueError(f"wrong delivered buttons or stick at {port}:{frame}")
                if down or frame == start + 1 or keys != buttons.get(frame - 1):
                    commands.append((frame, keys, 0.5, 0 if down else 0.5))
                motion = post["motion"]
                if frame >= start and motion != posts[port, frame - 1]["motion"]:
                    changes.append([frame, [motion, post["raw"], post["parsed"], post["airborne"]]])
                samples.append([pre[port, frame], post["pad"][-1], motion, int(post["raw"]), post["parsed"]])
            exit_frame = verify_route(case, changes, samples, fighter)
            jumps += len(case["jumps"])
            end = max(exit_frame, release) + 1
            yield [fighter, trial, port, start, release, changes[-1][0], samples[: end - start + 2]]
        inputs = [
            (r["tick"] - 122, r["button"], r["x"], r["y"]) for r in rows if r["event"] == "input" and r["port"] == port
        ]
        (check,) = (r for r in rows if r["event"] == "checked" and r["port"] == port)
        if (
            expected_start != last + 1
            or inputs != commands
            or (check["cases"], check["edges"], check["jumps"]) != (count, len(commands), jumps)
        ):
            raise ValueError("unexpected input schedule or summary")


def extract_reflector(root: Path, verify):
    hashes = archive_hashes(root, MANIFEST), archive_hashes(root / "late", LATE_MANIFEST)
    for fighter, stem in ((1, "fox"), (22, "falco")):
        for index, (trial, last) in enumerate(TRIALS):
            archive, digests = (root / "late", hashes[1]) if trial == "late" else (root, hashes[0])
            name = f"{stem}-{trial}"
            rows = recording(archive, f"{name}.jsonl", digests)
            events = recording(archive, f"{name}.packets.jsonl", digests)
            posts = verify(rows, events, fighter, trial, digests, record=RECORD, end_tick=last + 124)
            verify_native(rows, posts, last)
            pre = pre_motions(events, posts, last)
            yield from reduce_cases(rows, posts, pre, fighter, index, last)
