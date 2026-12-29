"""Check mirrored 30-degree wavedash trials against native reads and finalized Slippi frames."""

import struct

WAVEDASH_MANIFEST = "17f04779b1d636b28459e3b6f24b54d4f4abd00367f27f6bbff868a8aea07fb1"
TRIALS = ((50, 0), (150, -1), (250, 1), (350, 5))
OBSERVATIONS = range(40, 431)
SAMPLE_FIELDS = ("frame", "motion", "raw", "x", "y", "airborne", "jumps")
RIGHT = (0.9330127018922192, 0.24999999999999978)
LEFT = (0.0669872981077807, 0.24999999999999994)


def f32(value: float) -> float:
    return struct.unpack(">f", struct.pack(">f", value))[0]


def verify_pre_frames(events, posts):
    for event in events:
        data = event.get("data")
        if not data or data[0] != 0x37:
            continue
        packet = bytes(data)
        frame, index = struct.unpack_from(">iB", packet, 1)
        if frame not in OBSERVATIONS:
            continue
        port = index + 1
        previous = posts[port, frame - 1]["motion"]
        post = posts[port, frame]
        expected = previous
        if previous == 24 and post["motion"] != 24:
            expected = 25
        elif previous in (42, 43) and post["motion"] == 14:
            expected = 14
        if struct.unpack_from(">H", packet, 0x0B) != (expected,):
            raise ValueError(f"wrong PRE_FRAME motion at {port}:{frame}")
        if struct.unpack_from(">ff", packet, 0x33) != (int(post["pad"][-1] == 0x40), 0):
            raise ValueError(f"wrong L/R pressures at {port}:{frame}")


def verify_inputs(rows, posts, squat: int):
    expected = {}
    pads = {}
    for jump, offset in TRIALS:
        dodge = jump + squat + offset
        for port in (1, 2):
            right = (port == 1) != (offset == 5)
            expected[jump, port] = ("Y", 0.5, 0.5)
            expected[dodge, port] = ("L", *(RIGHT if right else LEFT))
            expected[jump + 1, port] = expected[dodge + 1, port] = (None, 0.5, 0.5)
            pads[port, jump] = [0, 0, 0, 0, 0, 0x800, 0x800]
            x = f32(0.8625 if right else -0.8625)
            pads[port, dodge] = [x, -0.5, 0, 0, 1, 0x80080040 if right else 0x80040040, 0x40]
    inputs = [((r["tick"] - 122, r["port"]), (r["button"], r["x"], r["y"])) for r in rows if r["event"] == "input"]
    if inputs != sorted(expected.items()):
        raise ValueError("wrong Y, L or neutral release request")
    for key, post in posts.items():
        if key[1] < OBSERVATIONS.stop and post["pad"] != pads.get(key, [0] * 7):
            raise ValueError(f"unexpected PRE_FRAME input at {key}")
    return dict(inputs)


def trial_clocks(fighter: int, squat: int, offset: int):
    yield from ((24, i) for i in range(squat))
    if offset == -1:
        yield from ((25, i) for i in range({1: 21, 9: 42, 19: 47}[fighter]))
        yield from ((42, i) for i in range(30))
    else:
        yield from ((25, i) for i in range(offset))
        dodge_ticks = {1: 32, 9: 10, 19: 11}[fighter] if offset == 5 else offset
        yield from ((236, i + 1) for i in range(dodge_ticks))
        yield from ((43, f32(3.01 * i)) for i in range(10))
    yield 14, 0


def verify_native(rows, posts, clocks):
    reads = (r for r in rows if r["event"] == "before")
    keys = ((port, frame) for frame in OBSERVATIONS for port in (1, 2))
    for read, (port, frame) in zip(reads, keys, strict=True):
        post = posts[port, frame]
        if (read["port"], read["tick"] - 124) != (port, frame) or any(
            read[k] != post[k] for k in ("motion", "raw", "x", "y")
        ):
            raise ValueError(f"native pre-tick mismatch at {port}:{frame}")
        previous = posts[port, frame - 1]
        standing = previous["raw"] + 1 if previous["motion"] == 14 else 0
        if (post["motion"], post["raw"]) != clocks.get(frame, (14, standing)):
            raise ValueError(f"wrong motion or raw counter at {port}:{frame}")
        increment = post["motion"] != 236 and not (post["motion"] == 43 and post["kind"] in (9, 19))
        if post.get("parsed") != int(post["raw"]) + increment:
            raise ValueError(f"wrong archived Console counter at {port}:{frame}")
        air = int(post["motion"] in (25, 236))
        if (
            post["percent"]
            or post["hitlag"]
            or post["flags"] != "0000000000"
            or post["stock"] != 4
            or (post["airborne"], post["jumps"]) != (air, 2 - air)
        ):
            raise ValueError(f"interrupted wavedash trial at {port}:{frame}")
        other = posts[3 - port, frame]
        if (
            post["facing"] != 3 - 2 * port
            or not -60 <= post["x"] * post["facing"] < 0
            or abs(post["x"] + other["x"]) > 0.00002
            or abs(post["y"] - other["y"]) > 0.00002
            or not -7 < post["y"] < 19
            or (not air and abs(post["y"]) > 0.001)
        ):
            raise ValueError(f"unexpected mirrored positions at {frame}")


def reduce_wavedash(rows, events, posts, fighter: int):
    squat = {1: 3, 9: 5, 19: 6}[fighter]
    inputs = verify_inputs(rows, posts, squat)
    verify_pre_frames(events, posts)
    clocks = {}
    for jump, offset in TRIALS:
        clocks.update(enumerate(trial_clocks(fighter, squat, offset), jump))
    verify_native(rows, posts, clocks)
    for port in (1, 2):
        for jump, offset in TRIALS:
            dodge = jump + squat + offset
            _, x, y = inputs[dodge, port]
            first_move = max(dodge, jump + squat)
            samples = []
            for frame in range(jump - 1, OBSERVATIONS.stop):
                post = posts[port, frame]
                dx = (post["x"] - posts[port, frame - 1]["x"]) * (1 if x > 0.5 else -1)
                sliding = post["motion"] == 43 and offset in (0, 1)
                if dx < 0 or (frame < first_move and dx) or ((frame == first_move or sliding) and not dx):
                    raise ValueError(f"wrong horizontal movement at {port}:{frame}")
                samples.append([*(post[k] for k in SAMPLE_FIELDS), post["pad"][-1]])
                if frame >= jump and post["motion"] == 14:
                    break
            yield [fighter, port, jump, dodge, offset, x, y, samples]
