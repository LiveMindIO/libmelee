"""Offline Screw Attack checks. See docs/sweetspot-roster-audit/samus-clocks.md."""

import unittest
from collections.abc import Iterator

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.framedata_query import get_framedata, get_raw_framedata_csv

RECORDINGS = ((353, 49), (354, 47))


def pulses(motion: int) -> Iterator[tuple[int, int, int]]:
    """First counter, number of slots and base damage from DAT 307/308 waits."""
    raw = 4
    if motion == 353:
        yield raw, 4, 2
        raw += 2
    for _ in range(3 + 8):
        yield raw, 4, 1
        raw += 2
    yield raw, 1, 1


def samus_at(stream: CounterStream, motion: int, raw: int) -> melee.PlayerState:
    """Ground launch goes airborne one tick before the first recorded rise."""
    return stream.step(13, motion, raw, air=motion == 354 or raw >= 4)


class SamusClockTests(unittest.TestCase):
    def test_raw_counters_and_continuous_recorded_slots(self) -> None:
        stream = CounterStream()
        for motion, last in RECORDINGS:
            with self.subTest(motion=motion):
                counts = {n: count for start, count, _ in pulses(motion) for n in (start, start + 1)}
                keys = range(1, last + 1)
                expected = [(n, tuple(i < counts.get(n, 0) for i in range(4))) for n in keys]
                self.assertEqual([samus_at(stream, motion, n).action_frame for n in keys], list(keys))
                raw = get_raw_framedata_csv(13, motion)
                self.assertFalse(raw.truncated)
                recorded: list[tuple[int, tuple[bool, ...]]] = []
                for row in raw.rows:
                    flags = (
                        row["hitbox_1_status"],
                        row["hitbox_2_status"],
                        row["hitbox_3_status"],
                        row["hitbox_4_status"],
                    )
                    recorded.append((int(row["frame"]), tuple(flag == "True" for flag in flags)))
                self.assertEqual(recorded, expected)
                result = get_framedata(13, motion)
                (summary,) = result.resolved_actions
                self.assertEqual((summary.first_hitbox_frame, summary.last_hitbox_frame), (4, max(counts)))
                self.assertFalse(any(s.iasa or s.projectile for s in result.segments))
                self.assertEqual(summary.iasa_frame, last)
                self.assertEqual(
                    [
                        (n, tuple(h.active for h in s.hitboxes))
                        for s in result.segments
                        for n in range(s.start_frame, s.end_frame + 1)
                    ],
                    expected,
                )

    def test_two_frame_phases_and_recorded_geometry(self) -> None:
        for motion, _ in RECORDINGS:
            with self.subTest(motion=motion):
                result = get_framedata(13, motion)
                self.assertCountEqual(
                    [
                        (g.hitbox_id, p.start_frame, p.end_frame, p.combat.damage)
                        for g in result.phase_hitboxes
                        for p in g.phases
                    ],
                    [(i, start, start + 1, damage) for start, count, damage in pulses(motion) for i in range(count)],
                )
                rows = {n: s for s in result.segments for n in range(s.start_frame, s.end_frame + 1)}
                for group in result.phase_hitboxes:
                    for phase in group.phases:
                        self.assertEqual(phase.combat.hit_group, 0)
                        self.assertTrue(phase.combat.hits_grounded and phase.combat.hits_aerial)
                        self.assertEqual([p.frame for p in phase.frames], [phase.start_frame, phase.end_frame])
                        for pose in phase.frames:
                            slot = rows[pose.frame].hitboxes[group.hitbox_id]
                            self.assertTrue(slot.active)
                            self.assertAlmostEqual(slot.x, pose.x, delta=0.000005)
                            self.assertAlmostEqual(slot.y, pose.y, delta=0.000005)
                            self.assertAlmostEqual(slot.size, pose.radius, delta=0.000005)

    def test_overlapping_target_distinguishes_adjacent_phases(self) -> None:
        data = melee.FrameData()
        stream = CounterStream()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        distant = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        distant.position.x = np.float32(1000)
        for motion, last in RECORDINGS:
            active = [n for start, _, _ in pulses(motion) for n in (start, start + 1)]
            for raw in range(1, last + 1):
                with self.subTest(motion=motion, raw=raw):
                    actor = samus_at(stream, motion, raw)
                    expected = next((n for n in active if n > raw), 0)
                    self.assertEqual(data.in_range(actor, target, stage), expected)
            for group in get_framedata(13, motion).phase_hitboxes:
                for phase in group.phases:
                    with self.subTest(motion=motion, phase=phase.phase_id):
                        start = phase.start_frame
                        if start > 4:
                            actor = samus_at(stream, motion, start - 2)
                            self.assertEqual(data.in_range(actor, target, stage, hitbox_id=group.hitbox_id), start - 1)
                            self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), start)
                        for n in (start, start + 1):
                            actor = samus_at(stream, motion, n - 1)
                            self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), n)
                        actor = samus_at(stream, motion, start + 1)
                        self.assertEqual(data.in_range(actor, target, stage, phase_id=phase.phase_id), 0)
                        actor = samus_at(stream, motion, start - 1)
                        self.assertEqual(data.in_range(actor, distant, stage, phase_id=phase.phase_id), 0)
