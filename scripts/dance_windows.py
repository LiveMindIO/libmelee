"""Join pre-tick command variables to independently recorded dance inputs and counters."""

from itertools import pairwise

BOUNDARIES = tuple(f"{motion}-{side}" for motion in range(349, 355) for side in ("early", "late"))
ARCHIVES = (
    ("dance-gates", "f7671144c485ca03ae4cc91e1ee26388f49c68e3dd3bb9ea25933d10453e45a7", BOUNDARIES),
    ("dance-variants", "f72604a1e0b60ab558f6d3ccd0f9e75efe0f2938e4172860881492c513df0372", ("air", "carry")),
    ("dance-hit", "af533b049032dda1de29b83a9965668f23924d2227296cd5d566081a9319a94d", ("contact", "delay")),
    ("dance-resume", "b38a3a656a6881188d02d5e161574012565dc2d624409722009011df6758ac5d", ("resume",)),
)


def command_snapshots(rows, posts):
    # DESNOTE(OpenAI, 2026-12-27): The offline harness reads before advancement at T.
    # This matches POST_FRAME T-124, not delivery at PRE_FRAME T-122. See libmelee #73.
    snapshots = {}
    for row in rows:
        if row["event"] != "before":
            continue
        key = row["port"], row["tick"] - 124
        post = posts[key]
        if key in snapshots or (row["motion"], row["raw"]) != (post["motion"], post["raw"]):
            raise ValueError(f"unexpected pre-tick state at {key}")
        snapshots[key] = row
    return snapshots


def button_edges(rows, posts, port: int):
    inputs = [
        (r["tick"] - 122, 2 * r["x"] - 1, 2 * r["y"] - 1)
        for r in rows
        if r["event"] == "input" and r["port"] == port and r.get("key", "B") == "B"
    ]
    edges = []
    for frame in range(28, 151):
        post = posts[port, frame]
        x, y, *rest = post["pad"]
        if rest[-1] != 0x200:
            if 349 <= post["motion"] <= 366 and any(post["pad"]):
                raise ValueError(f"unexpected input at {port}:{frame}")
            continue
        direction = {-1: 0x40000, 0: 0, 1: 0x80000}[x] | {-1: 0x20000, 0: 0, 1: 0x10000}[y]
        if rest != [0, 0, 0, direction | 0x200, 0x200] or any(
            any(posts[port, i]["pad"]) for i in (frame - 1, frame + 1)
        ):
            raise ValueError(f"expected isolated B at {port}:{frame}")
        edges.append((frame, int(x), int(y)))
    if edges != inputs:
        raise ValueError("B delivery differs from submitted inputs")
    return edges


def reduce_windows(rows, posts, fighter: int, trial: str):
    snapshots = command_snapshots(rows, posts)
    for port in (1, 2):
        edges = button_edges(rows, posts, port)
        if trial in ("contact", "delay", "resume") and port == 2:
            if edges:
                raise ValueError("unexpected victim input")
            continue
        frames = [frame for p, frame in snapshots if p == port]
        if not frames or frames != list(range(frames[0], frames[-1] + 1)):
            raise ValueError("missing command samples")
        samples = {}
        for i in frames:
            post, state = posts[port, i], snapshots[port, i]
            motion, raw, public = post["motion"], post["raw"], post["parsed"]
            if not 349 <= motion <= 366:
                continue
            lag = post["hitlag"]
            if (
                post["airborne"] != int(motion >= 358)
                or raw != int(raw)
                or public != raw + int(motion not in (349, 358))
                or lag != int(lag)
                or lag < 0
                or state["gate"] not in (0, 1)
                or state["latch"] not in (0, 1)
                or post["percent"]
                or post["stock"] != 4
                or (trial in (*BOUNDARIES, "air", "carry") and (lag or posts[3 - port, i]["percent"]))
            ):
                raise ValueError(f"unexpected dance counter or contact at {port}:{i}")
            samples[i] = [i, motion, int(raw), public, state["gate"], state["latch"], int(lag)]
        if not samples or list(samples) != list(range(min(samples), max(samples) + 1)):
            raise ValueError("interrupted dance")
        requests = [frame for frame, _, _ in edges if frame > min(samples)]
        if not requests or requests[-1] > max(samples):
            raise ValueError("missing command samples around B")
        landings = []
        freezes = []
        for prev, frame in pairwise(samples):
            prior, current = samples[prev], samples[frame]
            if current[6] and not prior[6]:
                if posts[3 - port, frame]["percent"] <= posts[3 - port, prev]["percent"]:
                    raise ValueError("missing victim damage")
                freezes.append(samples[frame])
            if prior[1] == current[1] + 9:
                landings.append([prior, current])
            elif prior[1] != current[1]:
                if frame not in requests or current[2:6] != [0, 1, 0, 0]:
                    raise ValueError("unexpected continuation")
                continue
            frozen = prior[6] and current[6]
            if current[2] != prior[2] + int(not frozen) or (prior[6] and current[6] != prior[6] - 1):
                raise ValueError("unexpected animation or hitlag increment")
            if (frozen or frame not in requests) and current[5] != prior[5]:
                raise ValueError("failure latch changed without a processed input")
        yield {
            "fighter": fighter,
            "trial": trial,
            "port": port,
            "entry": samples[min(samples)],
            "requests": [[samples[i - 1], samples[i]] for i in requests],
            "landings": landings,
            "freezes": freezes,
        }
