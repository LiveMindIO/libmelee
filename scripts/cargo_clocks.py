"""Reduce the two Battlefield cargo recordings to [DK port, DK spans, Fox spans].

Each span holds first frame, PRE motion, POST motion, airborne flag, processed
buttons, floor, x, y, vertical speed and animation at entry, then native rates,
native lag countdowns, raw POST counters and archived Console counters.
Native lists stop at frame 784. POST counters continue through 826.
"""

import struct
from itertools import groupby
from pathlib import Path

from recording_witness import DOLPHIN, SETTINGS, UNLOCK, archive_hashes, packets, recording

MANIFEST = "3cd3dfa119d7df938c4764cb2a5adb399f12e01cca54a8ac8814dbf904d715cf"
RECORD = "ff9714ec3ca64cb4961951bd101bae83d8f459b099fd6cf482f883d38c24d892"
NATIVE = range(26, 785)
ROUTE = range(380, 827)


def verify_recording(rows, events, hashes, dk: int, verify_stream):
    fighters = (3, 1) if dk == 1 else (1, 3)
    if rows[:4] != [
        {
            "event": "source",
            "record_sha256": RECORD,
            "files": 62,
            "wheel": "459d8b8",
            "carrier": dk,
            "run_sha256": hashes["run.py"],
            "capture_sha256": hashes["capture.py"],
        },
        {"event": "isolated", "revision": 2, "readonly": True, "unix_only": True},
        {"event": "profile", "unlock_all": True, "sha256": UNLOCK, "recording": True, "settings": SETTINGS},
        {
            "event": "build",
            "dolphin_sha256": DOLPHIN,
            "fighters": list(fighters),
            "carrier": dk,
            "stage": "battlefield",
        },
    ]:
        raise ValueError("wrong cargo source, profile or build")
    if [r for r in rows if r["event"] in ("disc_check", "origin", "route")] != [
        {"event": "disc_check", "sites": 1, "bytes_per_site": 16},
        {"event": "origin", "tick": 150},
        {"event": "route", "phase": "done", "final": 351},
    ] or rows[-2:] != [{"event": "end", "tick": 908}, {"event": "reaped", "status": 0}]:
        raise ValueError("incomplete cargo capture")
    (game,) = (r for r in rows if r["event"] == "finalized")
    last = 1651 if dk == 1 else 1697
    if (game["first"], game["last"], game["pre_size"], game["game_end_size"]) != (-123, last, 66, 7):
        raise ValueError("unexpected cargo recording window or packet size")
    posts = packets(rows, fighters, last=last)
    verify_stream(events, game, posts, stage=31)
    start = bytes(events[1]["data"])
    if (
        start[1:5] != bytes((3, 19, 1, 0))
        or start[0x65:0x69] != bytes((dk, 0, 4, 0))
        or start[0x89:0x8D] != bytes((3 - dk, 0, 4, 0))
        or events[-1]["data"] != [0x39, 2, 255, 2 - dk, dk - 1, 255, 255]
        or (posts[dk, last]["stock"], posts[3 - dk, last]["stock"]) != (0, 3)
    ):
        raise ValueError("wrong Slippi version, fighter slots or final result")
    return posts


def verify_inputs(rows, events, posts, dk: int) -> None:
    sign = 3 - 2 * dk
    neutral = (0.5, 0.5, None)
    down = (0.5, 0, None)
    jump = (0.5, 0.5, "X")
    forward = (2 - dk, 0.5, None)
    back = (dk - 1, 0.5, None)
    commands = {
        (28, 2): down,
        (36, 2): neutral,
        (105, dk): (0.5 - 0.3 * sign, 0.5, None),
        (168, dk): neutral,
        (196, dk): (0.5 + 0.25 * sign, 0.5, None),
        (198, dk): neutral,
        (205, 3 - dk): (0.5 - 0.25 * sign, 0.5, None),
        (251, 3 - dk): neutral,
        (380, dk): (0.5, 0.5, "Z"),
        (381, dk): neutral,
        (391, dk): forward,
        (392, dk): neutral,
        (411, dk): jump,
        (418, dk): neutral,
        (479, dk): down,
        (480, dk): neutral,
        (519, dk): jump,
        (526, dk): neutral,
        (587, dk): forward,
        (614, dk): neutral,
        (657, dk): back,
        (659, dk): neutral,
        (702, dk): back,
    }
    inputs = [r for r in rows if r["event"] == "input"]
    requests = [((r["frame"], r["port"]), (r["x"], r["y"], r["button"])) for r in inputs]
    if requests != list(commands.items()) or any(r["tick"] - 122 != r["frame"] for r in inputs):
        raise ValueError("wrong cargo input schedule")
    held = {1: neutral, 2: neutral}
    for event in events:
        data = event.get("data")
        if not data or data[0] not in (0x37, 0x38):
            continue
        packet = bytes(data)
        frame, index = struct.unpack_from(">iB", packet, 1)
        port = index + 1
        post = posts[port, frame]
        if packet[0] == 0x38:
            if (
                struct.unpack_from(">H", packet, 0x30) != (post["floor"],)
                or packet[0x35:0x3D] != struct.pack(">ff", post["vx"], post["vy"])
                or packet[0x45:0x49] != struct.pack(">f", post["ground_vx"])
                or struct.unpack_from(">f", packet, 0x22) != (post["raw"],)
            ):
                raise ValueError(f"wrong cargo movement or raw POST at {port}:{frame}")
            continue
        held[port] = commands.get((frame, port), held[port])
        x, y, button = held[port]
        physical = {None: 0, "Z": 0x10, "X": 0x400}[button]
        mask = 0x80000110 if button == "Z" else physical
        mask |= 0x20000 if y == 0 else 0x40000 if x < 0.5 else 0x80000 if x > 0.5 else 0
        dx, dy = 2 * x - 1, 2 * y - 1
        pressure = 0.35 if button == "Z" else 0
        motion, px, py, face = struct.unpack_from(">H3f", packet, 11)
        if (
            motion != post["pre"]
            or packet[0x19:0x33] != struct.pack(">5fIH", dx, dy, 0, 0, pressure, mask, physical)
            or struct.unpack_from(">ff", packet, 0x33) != (0, 0)
            or struct.unpack_from(">b4xb", packet, 0x3B) != (round(80 * dx), round(80 * dy))
        ):
            raise ValueError(f"wrong cargo PRE or delivered input at {port}:{frame}")
        if NATIVE.start <= frame < ROUTE.stop:
            prior = posts[port, frame - 1]
            if (px, py) != (prior["x"], prior["y"]) or face not in (prior["facing"], post["facing"]):
                raise ValueError(f"wrong cargo PRE position or facing at {port}:{frame}")


def signature(row) -> tuple[int, int, int, int, bytes]:
    fields = ("x", "y", "facing", "vx", "vy", "ground_vx", "percent", "hitlag", "shield")
    return row["kind"], row["motion"], row["bits"], row["airborne"], struct.pack(">9f", *(row[k] for k in fields))


def verify_native(rows, posts):
    reads = (r for r in rows if r["event"] == "before")
    keys = ((port, frame) for frame in NATIVE for port in (1, 2))
    native = {}
    for read, (port, frame) in zip(reads, keys, strict=True):
        post = posts[port, frame]
        prior = posts[port, frame - 1]["pad"][5]
        if (
            (read["port"], read["tick"] - 124) != (port, frame)
            or signature(read) != signature(post)
            or struct.pack(">ff", read["raw"], read["rate"]) != struct.pack(">II", read["bits"], read["rate_bits"])
            or post["stock"] != 4
            or read["hitlag"]
            or read["paired"] != (frame >= 387)
        ):
            raise ValueError(f"native cargo state disagrees with POST at {port}:{frame}")
        if (
            (read["stick"], read["trigger"], read["held"]) != (post["pad"][:2], *post["pad"][4:6])
            or read["pressed"] != read["held"] & ~prior
            or read["released"] != prior & ~read["held"]
        ):
            raise ValueError(f"native cargo input disagrees with PRE at {port}:{frame}")
        native[port, frame] = read
    for shift in (-1, 1):
        states = sum(signature(r) != signature(posts[p, t + shift]) for (p, t), r in native.items())
        inputs = sum(posts[p, t]["pad"] != posts[p, t + shift]["pad"] for p, t in native)
        if (states, inputs) != (1463, 23):
            raise ValueError(f"unexpected mismatches at shift {shift}: {states} states, {inputs} inputs")
    return native


def verify_route(rows, posts, native, dk: int) -> None:
    checks = [r for r in rows if r["event"] == "checked"]
    for check, port in zip(checks, (1, 2), strict=True):
        changes = [
            [f, posts[port, f]["motion"], posts[port, f]["raw"]]
            for f in range(28, NATIVE.stop)
            if posts[port, f]["motion"] != posts[port, f - 1]["motion"]
        ]
        if (check["port"], check["spans"]) != (port, changes):
            raise ValueError("wrong cargo transition summary")
    fox = 3 - dk
    for t in range(391, 405):
        if posts[dk, t]["bits"] != posts[fox, t]["bits"]:
            raise ValueError("throw and thrown counters disagree")
    for t in range(405, ROUTE.stop):
        carrier, victim = posts[dk, t], posts[fox, t]
        m, v = carrier["motion"], victim["motion"]
        if not 351 <= m <= 359 or v not in (266, 267, 268, 270):
            raise ValueError(f"unexpected cargo route at {t}")
        if carrier["pre"] != (m if m in (351, 358) else posts[dk, t - 1]["motion"]):
            raise ValueError(f"wrong cargo PRE motion at {t}")
        if 356 <= m <= 359 and carrier["bits"] != 0:
            raise ValueError(f"expected frozen cargo counter at {t}")
        if t in NATIVE:
            a, b = native[dk, t], native[fox, t]
            if a["anim"] != m - 46 or b["anim"] != v + 1 or (b["rate"], b["mash"], b["grab_timer"]) != (1, 0, 14):
                raise ValueError(f"unexpected cargo animation or victim state at {t}")
            if 356 <= m <= 359 and a["rate_bits"] != 0:
                raise ValueError(f"expected zero cargo rate at {t}")
    for start in (415, 523):
        if not posts[dk, start]["vy"] > 0 or not posts[dk, start + 27]["vy"] > 0 > posts[dk, start + 28]["vy"]:
            raise ValueError("wrong cargo jump or apex")
    for start in (479, 612, 770):
        if posts[dk, start]["vy"] > 0 or posts[dk, start + 1]["y"] >= posts[dk, start]["y"]:
            raise ValueError("wrong cargo descent")
    if (posts[dk, 827]["motion"], posts[dk, 827]["stock"], posts[fox, 827]["motion"]) != (0, 3, 29):
        raise ValueError("expected stock loss after final walk-off")


def compact(value: float) -> int | float:
    return int(value) if value == int(value) else value


def spans(posts, native, port: int):
    for motion, frames in groupby(ROUTE, key=lambda t: posts[port, t]["motion"]):
        window = list(frames)
        samples = [posts[port, t] for t in window]
        reads = [native[port, t] for t in window if t in NATIVE]
        first = samples[0]
        animation = reads[0]["anim"]
        air = int(motion in (357, 358))
        if any(not r["tree"] or r["anim"] != animation for r in reads):
            raise ValueError(f"unexpected animation change during {motion}")
        for sample in samples:
            if (
                sample["stock"] != 4
                or sample["hitlag"]
                or sample["percent"]
                or (sample["airborne"], sample["jumps"]) != (air, 2 - air)
                or sample["parsed"] != int(sample["raw"]) + (motion in (14, 212, 213, 216, 351, 356, 358))
            ):
                raise ValueError(f"interrupted span or wrong archived counter at {port}:{sample['frame']}")
        lag = [r["lag"] for r in reads if "lag" in r]
        if lag != (list(reversed(range(len(window)))) if motion in (356, 359) else []):
            raise ValueError(f"wrong cargo countdown during {motion}")
        yield [
            window[0],
            first["pre"],
            motion,
            first["airborne"],
            first["pad"][5],
            first["floor"],
            first["x"],
            first["y"],
            first["vy"],
            animation,
            [compact(r["rate"]) for r in reads],
            list(map(int, lag)),
            [compact(s["raw"]) for s in samples],
            [s["parsed"] for s in samples],
        ]


def extract_cargo(root: Path, verify_stream):
    hashes = archive_hashes(root, MANIFEST, "verify.py", "verified.json")
    trials = []
    for dk in (1, 2):
        rows = recording(root, f"dk-{dk}-fox.jsonl", hashes)
        events = recording(root, f"dk-{dk}-fox.packets.jsonl", hashes)
        posts = verify_recording(rows, events, hashes, dk, verify_stream)
        verify_inputs(rows, events, posts, dk)
        native = verify_native(rows, posts)
        verify_route(rows, posts, native, dk)
        trials.append((posts, native))
    (left, one), (right, two) = trials
    for t in ROUTE:
        if (
            any(left[1, t][k] != right[2, t][k] for k in ("pre", "motion", "bits", "y", "vy"))
            or any(left[1, t][k] != -right[2, t][k] for k in ("x", "vx", "ground_vx", "facing"))
            or (t in NATIVE and one[1, t]["rate_bits"] != two[2, t]["rate_bits"])
            or left[2, t]["motion"] != right[1, t]["motion"]
        ):
            raise ValueError(f"asymmetric cargo route at {t}")
    for dk, (posts, native) in enumerate(trials, 1):
        yield [dk, list(spans(posts, native, dk)), list(spans(posts, native, 3 - dk))]
