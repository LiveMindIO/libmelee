"""Offline NTSC-U 1.02 grab scans, later collision passes and synthetic Console inputs."""

import json
import struct
import unittest
from pathlib import Path
from typing import NamedTuple

import melee
from melee.bot.hitbox_phases import HitboxPhaseError, get_hitbox_phases
from melee.slippstream import EventType
from melee.slpfilestreamer import SLPFileStreamer


class Catch(NamedTuple):
    kind: int
    grab: int
    raw: int
    slot: int
    hurt: int
    misses: int
    pull_raw: int
    wait_tick: int


CASES = {
    "catch_6_0_13_12": Catch(6, 212, 10, 1, 0, 9, 10, 243),
    "catch_6_0_2_6": Catch(6, 212, 13, 0, 3, 84, 13, 248),
    "catch_6_1_9_12": Catch(6, 214, 11, 1, 0, 9, 11, 244),
    "catch_13_0_7_12": Catch(13, 212, 17, 0, 0, 0, 17, 250),
    "catch_13_0_2_6": Catch(13, 212, 17, 0, 3, 3, 17, 250),
    "catch_13_1_7_12": Catch(13, 214, 17, 0, 0, 0, 17, 250),
    "catch_14_0_7_12": Catch(14, 212, 17, 1, 0, 0, 44, 251),
    "catch_14_0_3_6": Catch(14, 212, 19, 1, 9, 43, 40, 257),
    "catch_14_0_3_5": Catch(14, 212, 20, 1, 9, 52, 38, 260),
    "catch_14_0_2_6": Catch(14, 212, 21, 1, 9, 61, 36, 263),
    "catch_14_0_2_5": Catch(14, 212, 22, 1, 9, 70, 34, 266),
    "catch_14_1_8_12": Catch(14, 214, 10, 1, 5, 5, 10, 247),
}


EVENT_SIZES = ((EventType.PRE_FRAME, 0x41), (EventType.POST_FRAME, 0x6D), (EventType.FRAME_BOOKEND, 5))


def append_frame(contents: bytearray, frame: int, kind: int, motion: int, raw: int) -> None:
    for event, size in EVENT_SIZES:
        payload = bytearray(size)
        struct.pack_into(">Bi", payload, 0, event.value, frame)
        if event == EventType.POST_FRAME:
            struct.pack_into(">BH", payload, 7, kind, motion)
            struct.pack_into(">f", payload, 0x22, raw)
        contents.extend(payload)


class GrabWitnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        artifacts = Path(__file__).with_name("test_artifacts")
        with (artifacts / "grab_passes.jsonl").open(encoding="utf-8") as source:
            cls.rows = [json.loads(line) for line in source]
        cls.runs = {row["run"]: row for row in cls.rows}
        cls.whiff = cls.runs["whiff_0"]
        cls.data = melee.FrameData()

    def test_complete_runs(self):
        self.assertCountEqual([row["run"] for row in self.rows], [*CASES, "whiff_0"])
        self.assertCountEqual(
            [(s["kind"], s["motion"]) for s in self.whiff["passes"]],
            [(6, 212), (6, 214), (13, 212), (13, 214)],
        )

    def test_ground_scan_tests_only_eligible_slots_until_first_intersection(self):
        for run, case in CASES.items():
            with self.subTest(run=run):
                item = self.runs[run]
                grab, pull = item["passes"][:2]
                scans = item["scans"]
                self.assertEqual([s["raw"] for s in scans], [f[0] for f in grab["frames"] if f[1:]] + [case.raw])
                misses = 0
                previous = grab["seq"]
                for scan in scans:
                    raw = scan["raw"]
                    self.assertEqual(scan["tick"], 231 + raw)
                    self.assertEqual((scan["motion"], scan["dat"]), (case.grab, grab["dat"]))
                    ids = [slot for slot, _, _ in scan["caps"]]
                    if raw < case.raw:
                        self.assertEqual(grab["frames"][raw], [raw, *ids])
                    pairs = []
                    for slot, element, mask in scan["caps"]:
                        self.assertEqual(element, 8)
                        self.assertIn(mask, (1, 2, 3))
                        if mask & 1:
                            pairs.extend((slot, hurt) for hurt in (0, 1, 2, 3, 4, 5, 8, 9, 12))
                    expected = [(slot, hurt, 0) for slot, hurt in pairs]
                    if raw == case.raw:
                        expected = expected[: pairs.index((case.slot, case.hurt))]
                        expected.append((case.slot, case.hurt, 1))
                    self.assertEqual([(slot, hurt, ok) for _, slot, hurt, ok in scan["tests"]], expected)
                    misses += sum(t[3] == 0 for t in scan["tests"])
                    order = [previous, scan["seq"], *(t[0] for t in scan["tests"]), scan["later"]]
                    self.assertEqual(order, sorted(set(order)))
                    previous = scan["later"]
                self.assertEqual(misses, case.misses)
                self.assertEqual(previous, pull["seq"])

    def test_acceptance_precedes_victim_capture_and_empty_pull_pass(self):
        for run, case in CASES.items():
            with self.subTest(run=run):
                item = self.runs[run]
                scan = item["scans"][-1]
                events = item["contact"]["events"]
                self.assertEqual(item["contact"]["tick"], scan["tick"])
                order = [scan["tests"][-1][0], *(e[1] for e in events)]
                self.assertEqual(order, sorted(set(order)))
                grab, raw, pull = case.grab, case.raw, case.grab + 1
                self.assertEqual(
                    [(tag, *values) for tag, _, *values in events[:4]],
                    [
                        ("reject_result", grab, raw, 0),
                        ("candidate", grab, raw, case.slot),
                        ("accept", grab, raw),
                        ("pull", grab, raw),
                    ],
                )
                self.assertEqual(
                    [(tag, *values) for tag, _, *values in events[-6:]],
                    [
                        ("update_cmd", pull, case.pull_raw),
                        ("captured",),
                        ("victim_motion", 14, 226),
                        ("collision", pull, case.pull_raw),
                        ("late", pull, case.pull_raw),
                        ("victim", 226, 0),
                    ],
                )
                self.assertEqual(events[-3][1], item["passes"][1]["seq"])
                self.assertEqual(item["passes"][1]["frames"][0], [case.pull_raw])
                (motion,) = (e for e in events if e[0] == "motion")
                self.assertEqual(motion[1], item["changes"][1][0])
                self.assertEqual(motion[2:], item["changes"][1][2:4])

    def test_pull_seeks_retractions_and_completion(self):
        for run, case in CASES.items():
            with self.subTest(run=run):
                item = self.runs[run]
                pull = item["passes"][1]["frames"]
                middle = [(tag, *values) for tag, _, *values in item["contact"]["events"][4:-6]]
                if case.kind == 14:
                    self.assertNotIn("completion", item)
                    if case.grab == 214:
                        self.assertEqual(middle, [("motion", 214, 10), ("disable", 215, 10, "0x800694c0")])
                    else:
                        rate = case.raw - 16
                        outgoing = case.raw + rate
                        self.assertEqual(middle[0], ("advance", 212, case.raw, rate))
                        motion = ("motion", 212, outgoing)
                        if outgoing < 23:
                            self.assertEqual(middle[1:], [motion, ("disable", 213, outgoing, "0x800694c0")])
                        else:
                            self.assertEqual(middle[1:], [("disable", 212, outgoing, "0x800717f0"), motion])
                else:
                    retract, caller = (
                        (("retract_hook", "0x800d9ddc"), "0x802a7870")
                        if case.kind == 6
                        else (("retract_grapple", "0x800d9df4"), "0x802baac4")
                    )
                    self.assertEqual(
                        middle, [retract, ("disable", case.grab, case.raw, caller), ("motion", case.grab, case.raw)]
                    )
                    self.assertEqual(item["completion"], [0] * (len(pull) - 1) + [1])
                if case.kind == 13:
                    self.assertEqual(item["samus"], {"spawn": 238, "counter": 0, "modes": [0] * 12})
                else:
                    self.assertNotIn("samus", item)
                restored = run == "catch_6_1_9_12"
                self.assertEqual(item["pull_creates"], [[243, 12, 0, 0]] if restored else [])
                self.assertEqual([f for f in pull if f[1:]], [[12, 0]] if restored else [])

    def test_motion_changes_dat_and_both_wait_resets(self):
        for run, case in CASES.items():
            with self.subTest(run=run):
                item = self.runs[run]
                passes = item["passes"]
                dat = 242 if case.grab == 212 else 243
                accept = 231 + case.raw
                reset = 293 if case.kind == 6 else 292
                ticks = [231, accept, case.wait_tick]
                motions = [case.grab, case.grab + 1, 216]
                animations = [dat, dat, 244]
                callers = ["0x800d8c90", "0x800d9e44", "0x800da214"]
                if case.wait_tick < 265:
                    ticks.extend([265, reset])
                    motions.extend([217, 216])
                    animations.extend([245, 244])
                    callers.extend(["0x800da530", "0x800da2e0"])
                ticks.append(304)
                self.assertEqual([s["motion"] for s in passes], motions)
                self.assertEqual([s["dat"] for s in passes], animations)
                self.assertEqual([s["tick"] for s in passes], ticks[:-1])
                changes = item["changes"]
                self.assertEqual([c[-1] for c in changes], callers)
                previous = 14 if case.grab == 212 else 20
                for i, (span, change) in enumerate(zip(passes, changes, strict=True)):
                    seq, tick, source, raw, rate, target, _ = change
                    self.assertEqual((tick, source, target), (ticks[i], previous, motions[i]))
                    self.assertLess(seq, span["seq"])
                    self.assertEqual(span["kind"], case.kind)
                    seek = i == 1 and case.kind == 14 and case.grab == 212
                    self.assertEqual(rate, case.raw - 16 if seek else 1)
                    if i >= 2:
                        self.assertEqual(raw, passes[i - 1]["frames"][-1][0] + 1)
                    start = case.pull_raw if i == 1 else 0
                    count = ticks[i + 1] - tick
                    counters = list(range(start, start + count))
                    if target == 217:
                        counters = [*range(9), 9, 9, 9, 9, *range(10, count - 3)]
                    if target == 216:
                        counters = [n % 30 for n in counters]
                    self.assertEqual([f[0] for f in span["frames"]], counters)
                    if target == 216:
                        self.assertEqual(span["frames"], [[n] for n in counters])
                    previous = target

    def test_one_pummel_result_during_four_passes_at_raw_nine(self):
        for run, case in CASES.items():
            with self.subTest(run=run):
                item = self.runs[run]
                if case.wait_tick > 265:
                    self.assertNotIn("pummel", item)
                    self.assertEqual(item["passes"][-1]["frames"][29:32], [[29], [0], [1]])
                    continue
                span = item["passes"][3]
                active = [(span["tick"] + i, f) for i, f in enumerate(span["frames"]) if f[1:]]
                self.assertEqual(active, [(tick, [9, 0]) for tick in range(274, 278)])
                self.assertEqual(span["frames"][278 - span["tick"]], [10])
                self.assertEqual(
                    item["pummel"],
                    {
                        "tick": 274,
                        "motion": 217,
                        "anim": 9,
                        "port": 1,
                        "target": 2,
                        "id": 0,
                        "hurt_id": 0 if case.kind == 14 else 1,
                        "result": 1,
                        "pending": [0, 3],
                        "before": [227, 0],
                        "victim": [228, 3, 4],
                        "lag": [[274, 4], [275, 3], [276, 2], [277, 1]],
                    },
                )

    def test_console_projects_native_counters_once(self):
        console = melee.Console(is_dolphin=False, path="synthetic.slp")
        stream = console._slippstream
        if not isinstance(stream, SLPFileStreamer):
            self.fail("expected offline replay reader")
        contents = bytearray([EventType.PAYLOADS.value, 1 + 3 * len(EVENT_SIZES)])
        for event, size in EVENT_SIZES:
            contents.extend(struct.pack(">BH", event.value, size - 1))
        stream._contents = contents
        frame = 0
        for row in self.rows:
            for span in row["passes"]:
                kind, motion = span["kind"], span["motion"]
                with self.subTest(run=row["run"], motion=motion, tick=span["tick"]):
                    counters = [f[0] for f in span["frames"]]
                    counters.extend(s["raw"] for s in row.get("scans", []) if s["motion"] == motion)
                    for raw in counters:
                        frame += 1
                        append_frame(contents, frame, kind, motion, raw)
                        state = console.step()
                        if state is None:
                            self.fail(f"missing synthetic frame {frame}")
                        player = state.players[1]
                        self.assertEqual((player.character.value, player.action.value), (kind, motion))
                        self.assertEqual(player.action_frame, raw + 1)

    def recorded_slots(self, kind, motion):
        samples = self.data.framedata[melee.Character(kind)].get(melee.Action(motion), {})
        return {key: [i for i in range(4) if sample[f"hitbox_{i + 1}_status"]] for key, sample in samples.items()}

    def test_recorded_grabs_cover_scan_activity_without_inventing_pull_or_pummel_rows(self):
        for run, case in CASES.items():
            with self.subTest(run=run):
                recorded = self.recorded_slots(case.kind, case.grab)
                for scan in self.runs[run]["scans"]:
                    public = scan["raw"] + 1
                    ids = [c[0] for c in scan["caps"]]
                    self.assertEqual(recorded.get(public), ids)
                    if case.kind == 14:
                        groups = get_hitbox_phases(case.kind, case.grab)
                        self.assertEqual(
                            [g.hitbox_id for g in groups for p in g.phases if p.start_frame <= public <= p.end_frame],
                            ids,
                        )
                for motion in (case.grab + 1, 216, 217):
                    self.assertEqual(self.recorded_slots(case.kind, motion), {})
                    self.assertFalse(get_hitbox_phases(case.kind, motion))

    def test_whiff_activity_and_recording_differences(self):
        windows = {
            (6, 212): [(10, 12, [0, 1, 2]), (13, 16, [0])],
            (6, 214): [(11, 11, [0, 1]), (12, 16, [0])],
            (13, 212): [(17, 19, [0, 1]), (20, 35, [0])],
            (13, 214): [(17, 19, [0, 1]), (20, 26, [0]), (29, 32, [0])],
        }
        self.assertNotIn("scans", self.whiff)
        self.assertNotIn("samus", self.whiff)
        for span in self.whiff["passes"]:
            kind, motion = span["kind"], span["motion"]
            with self.subTest(kind=kind, motion=motion):
                tick, count = (151, 47) if motion == 212 else (260, 46)
                self.assertEqual(span["tick"], tick)
                self.assertIsNone(span["dat"])
                active = {n: ids for first, last, ids in windows[kind, motion] for n in range(first, last + 1)}
                self.assertEqual(span["frames"], [[n, *active.get(n, [])] for n in range(count)])
                recorded = self.recorded_slots(kind, motion)
                differences = {
                    n: (ids, recorded.get(n + 1)) for n, *ids in span["frames"] if n and ids != recorded.get(n + 1)
                }
                extra = 36 if motion == 212 else 27
                self.assertEqual(differences, {extra: ([], [0])} if kind == 13 else {})
                self.assertNotIn(1, recorded)
                with self.assertRaises(HitboxPhaseError):
                    get_hitbox_phases(kind, motion)

    def test_whiff_article_disables_precede_script_clear(self):
        for kind, motion, raw, caller, clear in (
            (6, 212, 17, "0x802a771c", 18),
            (6, 214, 17, "0x802a771c", 18),
            (13, 212, 36, "0x802ba9e8", 41),
        ):
            with self.subTest(kind=kind, motion=motion):
                disables = [r[2:] for r in self.whiff["disables"] if r[:2] == [kind, motion]]
                self.assertEqual(disables[-2:], [[raw, caller, [0]], [clear, "0x800717f0", []]])
