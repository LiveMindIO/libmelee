"""GALE01r2 whiff clocks. See docs/sweetspot-roster-audit/loop-witnesses.md."""

import csv
import hashlib
import json
import unittest
from importlib.resources import files
from itertools import groupby, pairwise
from pathlib import Path

from frame_witness import CounterStream

FIXTURE = Path(__file__).with_name("test_artifacts") / "loop_passes.jsonl"


def windows():
    rows = map(json.loads, FIXTURE.read_bytes().splitlines())
    for key, group in groupby(rows, lambda r: (r["run"], r["port"])):
        yield key, list(group)


class LoopWitnessTests(unittest.TestCase):
    def test_ordered_passes_and_console_counters(self):
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "cb19a376f878e6e39c07b53fa44b7f375cc587d9514fcb585147ba16dbac56dd",
        )
        expected = {
            ("inhale", 1): (4, 261),
            ("inhale", 2): (4, 261),
            ("chain", 2): (7, 193),
            ("airchain", 2): (7, 203),
        }
        for key, rows in windows():
            fighter, end = expected.pop(key)
            self.assertEqual([r["tick"] for r in rows], list(range(150, end)))
            stream = CounterStream()
            stops = []
            for row in rows:
                self.assertEqual(row["kind"], fighter)
                self.assertEqual(row["damage"], [0, 0, 0])
                self.assertEqual(len(row["passes"]), 3)
                stops.extend(e[0] for e in row["events"])
                stops.extend(row["passes"])
                motion, raw, air = row["motion"], row["anim"], bool(row["air"])
                self.assertEqual((row["script"], row["speed"]), (raw, 1))
                actor = stream.step(fighter, motion, raw, air=air)
                if motion >= 349:
                    starts_at_one = motion in ((353, 371) if fighter == 4 else (349, 352))
                    self.assertEqual((actor.action_frame, actor.on_ground), (raw + (not starts_at_one), not air))
            self.assertTrue(all(a < b for a, b in pairwise(stops)))
        self.assertFalse(expected)

    def test_initial_dispatch_precedes_first_collision_counter(self):
        for (run, _), rows in windows():
            motion = next(r["motion"] for r in rows if r["motion"] >= 349)
            startup = [r for r in rows if r["motion"] == motion]
            wait = 17 if run == "inhale" else 22
            events = [e[1:] for e in startup[0]["events"] if e[1] != "motion"]
            self.assertEqual(events[0][:3], ["dispatch", motion, 0])
            self.assertEqual(
                events[1:],
                [["absolute", motion, 0, wait], ["advance", motion, 0, 0], ["dispatch", motion, 1, 0]],
            )
            writes = [e[4] for r in startup for e in r["events"] if e[1] == "set_damage"]
            self.assertEqual(writes, [[5, 5], [0, 1]] if run == "inhale" else [[3, 5], [2, 3], [1, 3], [0, 3]])
            self.assertEqual(next(r["anim"] for r in startup if r["hits"]), wait)

    def test_inhale_entry_wraps_landing_and_release(self):
        captures = dict(windows())
        for port, start, release in ((1, 151, 234), (2, 172, 247)):
            rows = captures["inhale", port]
            loop = start + 19
            waits = []
            for r in rows:
                tick = r["tick"]
                air = port == 2 and tick < 230
                events = [e[1:] for e in r["events"]]
                waits.extend((tick, e[3]) for e in events if e[0] == "relative")
                if tick < start or (tick >= 254 and port == 1):
                    self.assertFalse(r["hits"])
                    continue
                if tick < loop:
                    raw = tick - start + 1
                    motion, dat, timer = (371 if air else 353), (320 if air else 305), max(0, 17 - raw)
                    slots = [(0, 5.4684)] if raw >= 17 else []
                elif tick < release:
                    elapsed = tick - loop
                    raw, timer = elapsed % 18, 12 - (elapsed + 1) % 12
                    motion, dat = (372, 321) if air else (354, 306)
                    slots = [(0, 5.8589997), (1, 4.2965999)] if port == 1 else [(1, 5.4684)]
                    if raw == 0 and elapsed:
                        self.assertEqual(events, [["advance", motion, 17, 17], ["dispatch", motion, 0, 17]])
                else:
                    raw = tick - release
                    motion, dat, timer = 355, 307, max(0, 4 - raw)
                    slots = []
                observed = r["motion"], r["dat"], r["anim"], r["timer"], r["air"]
                self.assertEqual(observed, (motion, dat, raw, timer, air))
                state = 2 if tick in (start + 16, loop) else 3
                self.assertEqual([h[:4] for h in r["hits"]], [[i, state, 1, radius] for i, radius in slots])
                tested = [i for i, _ in slots if i == 1 or tick < loop or tick >= 230]
                self.assertEqual(r["misses"], tested)
            expected = [170, 181, 193, 205, 217, 229] if port == 1 else [191, 202, 214, 226, 230, 238]
            self.assertEqual(waits, [(t, 12) for t in expected])
            ending = [e[1] for e in rows[release - 150]["events"]]
            self.assertEqual(ending[-4:], ["motion", "disable", "dispatch", "absolute"])
        landing = captures["inhale", 2][230 - 150]
        self.assertEqual(
            [e[1:] for e in landing["events"]][-3:],
            [["motion", 372, 3, 354], ["update_cmd", 354, 3, None], ["relative", 354, 3, 12]],
        )

    def test_inhale_unprojected_csv_and_catalog_heights(self):
        recorded: dict[tuple[int, int], dict[int, float]] = {}
        with files("melee").joinpath("framedata.csv").open(encoding="utf-8") as source:
            for row in csv.DictReader(source):
                if row["character"] == "4" and row["action"] in ("354", "372"):
                    for i in range(4):
                        if row[f"hitbox_{i + 1}_status"] == "True":
                            ys = recorded.setdefault((int(row["action"]), i), {})
                            ys[int(row["frame"])] = float(row[f"hitbox_{i + 1}_y"])
        with files("melee").joinpath("hitbox_catalog.json").open(encoding="utf-8") as source:
            actions = json.load(source)["actions"]
        poses = {
            (motion, g["hitbox_id"]): {f[0]: f[2] for p in g["phases"] for f in p["frames"]}
            for motion in (354, 372)
            for g in actions[f"4:{motion}"]
        }
        for table in (recorded, poses):
            self.assertEqual(set(table), {(354, 0), (354, 1), (372, 1)})
            for ys in table.values():
                self.assertEqual(sorted(ys), list(range(1, 18)))
        for (run, port), rows in windows():
            for r in rows:
                if run != "inhale" or r["motion"] not in (354, 372):
                    continue
                raw = r["anim"]
                for slot, _, _, _, y in r["hits"]:
                    pair = r["motion"], slot
                    with self.subTest(port=port, tick=r["tick"], slot=slot):
                        csv_key = {0: 1, 1: None}.get(raw, raw)
                        for source_y, key in ((recorded[pair], csv_key), (poses[pair], raw or None)):
                            if key is not None:
                                self.assertAlmostEqual(source_y[key], y, delta=0.00001)
                            self.assertGreater(min(abs(z - y) for k, z in source_y.items() if k != key), 0.00005)

    def test_chain_repeated_counter_and_followups(self):
        captures = dict(windows())
        for run, start, disable in (("chain", 151, 183), ("airchain", 161, 192)):
            rows = captures[run, 2]
            aerial = run == "airchain"
            fresh = (182, 194, 199) if aerial else (172, 184, 188)
            heights = []
            for row in rows:
                tick = row["tick"]
                elapsed = tick - start
                if elapsed < 0:
                    self.assertFalse(row["hits"])
                    continue
                if elapsed < 33:
                    motion, dat = (352, 306) if aerial else (349, 303)
                    raw = min(elapsed + 1, 25)
                    timer, active = max(0, 22 - raw), raw >= 22 and tick < disable
                elif not aerial or tick < 199:
                    motion, dat = (353, 308) if aerial else (350, 305)
                    raw, timer, active = elapsed - 33, -1, aerial or tick not in (186, 187)
                else:
                    motion, dat = (354, 307) if tick < 201 else (351, 304)
                    raw, timer, active = tick - 199, 215 - tick, True
                self.assertEqual((row["motion"], row["dat"], row["anim"], row["timer"]), (motion, dat, raw, timer))
                self.assertEqual(row["air"], aerial and tick < 201)
                state = 2 if tick in fresh else 3
                hits = [[i, state, damage, 1.5624] for i, damage in enumerate((3, 3, 3, 5))] if active else []
                self.assertEqual([h[:4] for h in row["hits"]], hits)
                self.assertFalse(row["misses"])
                if raw == 25:
                    events = [e[1:] for e in row["events"]]
                    previous = 24 if elapsed == 24 else 25
                    advance = ["advance", motion, previous, previous]
                    self.assertEqual(events[:2], [advance, ["dispatch", motion, 25, previous]])
                    self.assertEqual(events[2], ["position", motion, 25, [0, 1, 2, 3] if tick <= disable else []])
                    self.assertEqual(events[3:-1], [["disable", motion, 25, None]] if tick == disable else [])
                    self.assertEqual(events[-1], ["grab_process", motion, 25, [h[0] for h in hits]])
                    if active:
                        heights.append(row["hits"][3][4])
            self.assertEqual(len(heights), 7 if aerial else 8)
            self.assertEqual(len(set(heights)), 7 if aerial else 1)
        landing = captures["airchain", 2][201 - 150]
        self.assertEqual(
            [e[1:] for e in landing["events"]][-3:],
            [["motion", 354, 2, 351], ["update_cmd", 351, 2, None], ["absolute", 351, 2, 16]],
        )
