"""Match mirrored Peach ledge waits to the independent native timeout clock."""

from itertools import groupby

CLIFF_MANIFEST = "1ce0fb12ff38b68a0856f19eefbc6dc99c0ce7867a063f35f63474b1f76227c1"
CLIFF_RECORD = "725cf8903cb9e8ca86ba17db18a7c30d59cf11718ef9e4be7b186acaa97e4dcb"
OBSERVATIONS = range(70, 1001)


def verify_controls(rows, posts, target: int):
    inputs = [r for r in rows if r["event"] == "input"]
    if len(inputs) != 11:
        raise ValueError("unexpected input count")
    for port in (1, 2):
        outward = port - 1
        edges = {73: ("X", 0.5), 80: (None, 0.5), 84: ("X", 0.5), 85: (None, 0.5)}
        if port == target:
            edges.update({84: ("X", outward), 145: (None, 1 - outward), 154: (None, 0.5)})
        else:
            edges[258] = (None, outward)
        submitted = [(r["tick"] - 122, (r["button"], r["x"])) for r in inputs if r["port"] == port]
        if submitted != list(edges.items()):
            raise ValueError("unexpected jump or drift input")
        pad = [0] * 7
        for frame in OBSERVATIONS:
            if frame in edges:
                key, stick = edges[frame]
                x = int(2 * stick - 1)
                button = 0x400 if key == "X" else 0
                direction = {-1: 0x40000, 0: 0, 1: 0x80000}[x]
                pad = [x, 0, 0, 0, 0, button | direction, button]
            if posts[port, frame]["pad"] != pad:
                raise ValueError(f"unexpected PRE_FRAME input at {port}:{frame}")


def reduce_timeout(rows, posts, port: int):
    verify_controls(rows, posts, port)
    reads = [r for r in rows if r["event"] == "before"]
    if [(r["port"], r["tick"] - 124) for r in reads] != [(port, i) for i in OBSERVATIONS]:
        raise ValueError("missing or misplaced pre-tick samples")
    samples = []
    for frame, read in zip(OBSERVATIONS, reads, strict=True):
        post = posts[port, frame]
        motion, raw = post["motion"], post["raw"]
        if (motion, raw) != (read["motion"], read["raw"]):
            raise ValueError(f"pre-tick mismatch at {frame}")
        if read["timer"] != (849 - frame if motion == 253 else None):
            raise ValueError(f"unexpected wait timer at {frame}")
        if not 201 <= frame <= 920:
            continue
        if (
            post["hitlag"]
            or post["percent"]
            or not post["airborne"]
            or post["stock"] != (3 if frame == 920 else 4)
            or post["jumps"] != int(frame >= 202)
            or post["facing"] != 3 - 2 * port
            or raw != int(raw)
        ):
            raise ValueError(f"unexpected ledge path at {frame}")
        samples.append((frame, motion, int(raw), post["parsed"], post["hurt"], read["timer"]))

    # Group only unit-rate runs. Split on wraps, hurtbox changes and action boundaries.
    def signature(sample):
        frame, motion, raw, public, hurt, timer = sample
        return motion, raw - frame, public - frame, hurt, None if timer is None else timer + frame

    spans = []
    for _, group in groupby(samples, signature):
        first, *rest = group
        spans.append([*first, 1 + len(rest)])
    return {"port": port, "spans": spans}
