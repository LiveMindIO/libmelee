"""Compare native shield observations with delivered inputs and finalized post-frames."""

import struct
from itertools import groupby

GUARD_MANIFEST = "9ec89358d96fc46c93c2c59e99abc14a8601565b861ab5037657948dc04ef132"
YOSHI_STARTS = (
    ("short", "20d9d9f5352a8f9beca67f20941fcbe3a05de8c776fa0faf901ca8287fe02817"),
    ("reflect", "66b9741edf9bd6de2da22f56138e5533bd8587efa73338c979ebaafd1d117bd2"),
)
FRAMES = range(26, 361)
FIELDS = ("kind", "motion", "raw", "bits", "x", "y", "facing", "hitlag", "shield")


def verify_inputs(rows, events, posts, defender: int, trial: str):
    neutral = (None, 0.5, 0.5, 0)
    light = (None, 0.5, 0.5, 0.75)
    full = ("L", 0.5, 0.5, 1)
    guard = {50: light, 70: neutral, 100: light, 101: full, 120: neutral}
    if trial == "short":
        guard.update({268: (None, 0.5, 0.5, 0.95) if posts[defender, 268]["kind"] == 14 else light, 269: neutral})
    elif trial == "reflect":
        guard.update({266: full, 273: neutral})
    else:
        guard.update({235: full, 273 if trial == "lift" else 310: neutral})
    attack = {
        28: (None, 0.25 if defender == 1 else 0.75, 0.5, 0),
        169: neutral,
        250: ("A", 0.5, 1, 0),
        251: ("A", 0.5, 0.5, 0),
        265: neutral,
    }
    commands = {(frame, defender): value for frame, value in guard.items()}
    commands.update({(frame, 3 - defender): value for frame, value in attack.items()})
    requested = [
        ((r["tick"] - 122, r["port"]), (r["button"], r["x"], r["y"], r["shoulder"]))
        for r in rows
        if r["event"] == "input"
    ]
    if requested != sorted(commands.items()):
        raise ValueError("wrong shield or approach commands")
    held = {1: neutral, 2: neutral}
    for event in events:
        data = event.get("data")
        if not data or data[0] != 0x37:
            continue
        packet = bytes(data)
        frame, index = struct.unpack_from(">iB", packet, 1)
        if frame not in FRAMES:
            continue
        port = index + 1
        held[port] = commands.get((frame, port), held[port])
        button, x, y, pressure = held[port]
        pressure = struct.unpack(">f", struct.pack(">f", pressure))[0]
        physical = {None: 0, "A": 0x100, "L": 0x40}[button]
        mask = physical | {0.25: 0x40000, 0.5: 0, 0.75: 0x80000}[x]
        mask |= (0x10000 if y == 1 else 0) | (0x80000000 if pressure else 0)
        post, prior = posts[port, frame], posts[port, frame - 1]
        if (
            struct.unpack_from(">H3f", packet, 11) != (post["pre"], prior["x"], prior["y"], prior["facing"])
            or struct.unpack_from(">ff", packet, 0x33) != (pressure, 0)
            or post["pad"] != [2 * x - 1, 2 * y - 1, 0, 0, pressure, mask, physical]
        ):
            raise ValueError(f"wrong delivered input at {port}:{frame}")


def verify_native(rows, posts):
    reads = (r for r in rows if r["event"] == "before")
    keys = ((port, frame) for frame in FRAMES for port in (1, 2))
    native = {}
    for read, (port, frame) in zip(reads, keys, strict=True):
        post = posts[port, frame]
        if (read["port"], read["tick"] - 124) != (port, frame) or any(read[k] != post[k] for k in FIELDS):
            raise ValueError(f"native read disagrees with POST_FRAME at {port}:{frame}")
        if struct.pack(">f", read["rate"]) != struct.pack(">I", read["rate_bits"]):
            raise ValueError("wrong native rate bits")
        if (read["stick"], read["trigger"], read["held"]) != (post["pad"][:2], *post["pad"][4:6]):
            raise ValueError("native input disagrees with PRE_FRAME")
        if read["pressed"] != read["held"] & ~posts[port, frame - 1]["pad"][5]:
            raise ValueError("wrong native button edge")
        hitlag = 279 - frame if 270 <= frame < 279 else 0
        if post["stock"] != 4 or post["percent"] or post["airborne"] or post["hitlag"] != hitlag:
            raise ValueError(f"unexpected hit or hitlag at {port}:{frame}")
        if hitlag and any(post[k] != posts[port, 270][k] for k in ("motion", "bits", "shield")):
            raise ValueError("shield contact changed during hitlag")
        if post["parsed"] != int(post["raw"]) + (post["motion"] in (14, 343)):
            raise ValueError(f"wrong archived parser clock at {port}:{frame}")
        native[port, frame] = read
    return native


def reduce_guard(rows, events, posts, defender: int, trial: str):
    verify_inputs(rows, events, posts, defender, trial)
    native = verify_native(rows, posts)
    fighter = posts[defender, 270]["kind"]
    impact = 181 if fighter == 9 else 344
    if (
        posts[3 - defender, 270]["motion"] != 63
        or posts[3 - defender, 270]["raw"] != 7
        or posts[defender, 270]["motion"] != impact
        or posts[defender, 270]["shield"] >= posts[defender, 269]["shield"]
        or posts[defender, 270]["pre"] != posts[defender, 269]["motion"]
    ):
        raise ValueError("expected Fox up smash to hit shield at 270")
    summaries = [r for r in rows if r["event"] == "checked"]
    if [s["port"] for s in summaries] != [1, 2]:
        raise ValueError("missing shield control summary")
    for summary in summaries:
        port = summary["port"]
        changes = [
            [f, posts[port, f]["motion"], posts[port, f]["raw"]]
            for f in FRAMES
            if posts[port, f]["motion"] != posts[port, f - 1]["motion"]
        ]
        if changes != summary["spans"]:
            raise ValueError("incorrect shield trial transitions")
    spans = []
    for motion, frames in groupby(FRAMES, key=lambda f: posts[defender, f]["motion"]):
        window = list(frames)
        first = window[0]
        before, after = posts[defender, first - 1], posts[defender, window[-1] + 1]
        if any(posts[defender, f]["pre"] != motion for f in window[1:]):
            raise ValueError("wrong PRE_FRAME within a shield span")
        if motion == 14:
            if first != FRAMES.start and (posts[defender, first]["pre"], posts[defender, first]["raw"]) != (14, 0):
                raise ValueError("expected return to standing at raw zero")
            continue
        read = native[defender, first]
        rate = read["rate"]
        for frame in window:
            sample = native[defender, frame]
            if any(read[k] != sample[k] for k in ("anim", "tree", "rate")):
                raise ValueError(f"shield animation changed within {motion}")
            if motion == 181 and frame > 278:
                previous = posts[defender, frame - 1]["raw"]
                if struct.pack(">f", previous + rate) != struct.pack(">I", sample["bits"]):
                    raise ValueError("wrong shield stun advance")
        spans.append(
            [
                first,
                before["motion"],
                posts[defender, first]["pre"],
                motion,
                after["motion"],
                read["anim"],
                int(read["tree"]),
                rate,
                [posts[defender, f]["raw"] for f in window],
                [int(posts[defender, f]["hitlag"]) for f in window],
            ]
        )
    return [fighter, defender, trial, spans]
