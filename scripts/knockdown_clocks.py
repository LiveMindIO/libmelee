"""Reduce mirrored Fox launches through the first automatic getup."""

import struct
from itertools import groupby

ARCHIVES = (
    (
        "damage",
        "5312ab4ed244e7d761510649618f11eb1cfe17f4a4354811fe1e0bee169c25d1",
        (("peach", 9, 13), ("zelda", 19, 13)),
    ),
    (
        "knockdown",
        "9f9624c06c407b57ebbf75346ecd44c0cf90028bb03853cb727ed1fcbcdcab42",
        (("peach", 9, 36), ("zelda", 19, 36), ("samus", 13, 61), ("falco", 22, 61)),
    ),
)


def verify_inputs(rows, posts, target: int, release: int):
    fox = 3 - target
    inward = 3 - 2 * fox
    edges = [(r["tick"] - 122, r["port"], r["x"], r["y"], r["button"]) for r in rows if r["event"] == "input"]
    if edges != [
        (28, fox, 0.5 + 0.25 * inward, 0.5, None),
        (169, fox, 0.5, 0.5, None),
        (250, fox, 0.5, 1, "A"),
        (251, fox, 0.5, 0.5, "A"),
        (release, fox, 0.5, 0.5, None),
    ]:
        raise ValueError("wrong approach, brake or up-smash request")
    (brake,) = (r for r in rows if r["event"] == "brake")
    separation = abs(posts[target, 167]["x"] - posts[fox, 167]["x"])
    if (brake["frame"], brake["distance"]) != (169, separation) or not 12 < separation <= 13:
        raise ValueError("unexpected braking distance")
    for (port, frame), sample in posts.items():
        if not {"flags", "stun", "jumps", "parsed"} <= sample.keys():
            raise ValueError(f"incomplete launch sample at {port}:{frame}")
        pad = [0] * 7
        if port == fox:
            if 28 <= frame < 169:
                pad = [0.5 * inward, 0, 0, 0, 0, 0x80000 if inward > 0 else 0x40000, 0]
            elif 250 <= frame < release:
                pad = [0, int(frame == 250), 0, 0, 0, 0x10100 if frame == 250 else 0x100, 0x100]
            elif frame >= 512:
                pad = [-inward, 0, 0, 0, 0, 0x40000 if inward > 0 else 0x80000, 0]
        if sample["pad"] != pad:
            raise ValueError(f"unexpected PRE_FRAME input at {port}:{frame}")


def verify_native(rows, posts):
    reads = [r for r in rows if r["event"] == "before"]
    expected = [(port, frame) for frame in range(238, 511) for port in (1, 2)]
    for read, key in zip(reads, expected, strict=True):
        sample = posts[key]
        if (
            (read["port"], read["tick"] - 124) != key
            or read["motion"] != sample["motion"]
            or struct.pack(">f", read["raw"]) != struct.pack(">I", sample["bits"])
            or read["stun"] is not bool(bytes.fromhex(sample["flags"])[3] & 2)
        ):
            raise ValueError(f"native pre-tick mismatch at {key}")


def reduce_launch(rows, posts, target: int, trial: int):
    # The first archive varied braking distance, not the A-release frame.
    release = 324 if trial == 13 else 253 + trial
    verify_inputs(rows, posts, target, release)
    verify_native(rows, posts)
    fighter = posts[target, 250]["kind"]
    impact, lag = (294, 10) if trial == 36 else (316, 11)
    percent = posts[target, impact]["percent"]
    if percent != (22.184938430786133 if trial == 36 else 24.607799530029297):
        raise ValueError("wrong damage")
    for frame in range(238, impact + lag + 1):
        fox, victim = posts[3 - target, frame], posts[target, frame]
        frozen = max(0, impact + lag - frame) if frame >= impact else 0
        if (
            fox["percent"]
            or fox["stock"] != 4
            or victim["stock"] != 4
            or fox["motion"] != (14 if frame < 250 else 63)
            or fox["airborne"]
            or fox["hitlag"] != frozen
            or victim["hitlag"] != frozen
            or (frame < impact and (victim["motion"] != 14 or victim["percent"]))
            or (frozen and (fox["motion"], fox["raw"], fox["parsed"], fox["flags"]) != (63, 7, 7, "0024000000"))
        ):
            raise ValueError(f"wrong up-smash or freeze at {frame}")

    samples = []
    for frame in range(impact, 700):
        post = posts[target, frame]
        motion, raw, timer = post["motion"], post["raw"], post["stun"]
        if post["stock"] != 4 or post["percent"] != percent or raw != int(raw) or timer != int(timer):
            raise ValueError(f"interrupted launch at {frame}")
        if motion == 14:
            if (raw, post["parsed"]) != (0, 1):
                raise ValueError("wrong return to standing")
            break
        if motion not in (90, 38, 183, 184, 186, 191, 192, 194):
            raise ValueError(f"unexpected motion {motion}")
        samples.append(post)
    else:
        raise ValueError("missing return to standing")

    bounce = 183 if trial == 13 or fighter == 22 else 191
    route = [90] if fighter == 22 else [90, 38]
    route.extend((bounce, bounce + 1, bounce + 3))
    if [motion for motion, _ in groupby(samples, key=lambda s: s["motion"])] != route:
        raise ValueError("interrupted bounce, wait or getup")

    # Compact only consecutive ticks with identical state and known counter slopes.
    def signature(s):
        t, m = s["frame"], s["motion"]
        advance = 0 if s["hitlag"] else t
        countdown = t if m in (184, 192) or (m == 90 and s["stun"] and not s["hitlag"]) else 0
        return (
            m,
            s["raw"] - advance,
            s["parsed"] - advance,
            s["stun"] + countdown,
            t + s["hitlag"] if s["hitlag"] else None,
            s["flags"],
            s["airborne"],
            s["hurt"],
        )

    spans = []
    for _, group in groupby(samples, signature):
        s, *rest = group
        spans.append(
            [
                s["frame"],
                s["motion"],
                int(s["raw"]),
                s["parsed"],
                int(s["stun"]),
                int(s["hitlag"]),
                int(s["flags"], 16),
                s["airborne"],
                s["hurt"],
                1 + len(rest),
            ]
        )
    return {"fighter": fighter, "port": target, "release": release, "percent": percent, "spans": spans}
