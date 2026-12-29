"""Collision passes for the two relative waits in docs/sweetspot-roster-audit/rapid-loop-timers.md."""

import hashlib
import json
import unittest
from pathlib import Path
from typing import NamedTuple

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot.hitbox_phases import select_hitbox_phases

FIXTURE = Path(__file__).with_name("test_artifacts") / "relative_passes.jsonl"
F32_MAX = float.fromhex("0x1.fffffep127")


class Pass(NamedTuple):
    fighter: int
    motion: int
    elapsed: int
    tick: int
    raw: int
    dispatch: list[float]
    wait: list[float]
    collision: list[float]
    hits: list[list[int]]


class Loop(NamedTuple):
    fighter: int
    motion: int
    start: int
    passes: int
    period: int
    traversal: int
    duration: int
    damage: tuple[int, ...]
    waiting_cmd: int
    resume_cmd: int


MEWTWO = Loop(16, 48, 169, 188, 51, 51, 1, (2, 2), 32, 48)
GAME_WATCH = Loop(24, 343, 161, 198, 12, 72, 3, (3, 3, 3), 20, 36)


def prediction(loop: Loop, elapsed: int) -> tuple[float, int, list[list[int]]]:
    """Predict from elapsed time alone. The first relative 6 begins at -1 on entry, 0 after resumption."""
    traversal, tick = divmod(elapsed, loop.traversal)
    first = 5 if traversal == 0 else 6
    for pulse in range(7):
        start = first + pulse * (6 + loop.duration)
        if tick < start:
            return start - tick, loop.waiting_cmd, []
        if tick < start + loop.duration:
            state = 2 if tick == start else 3
            hits = [[slot, state, base] for slot, base in enumerate(loop.damage)]
            return start + loop.duration - tick, -12, hits
    return F32_MAX, loop.resume_cmd, []


def observed_pulses(rows: list[Pass]) -> dict[int, int]:
    """Number enabled passes by creation since the last observed script resumption."""
    pulses: dict[int, int] = {}
    pulse = 0
    for row in rows:
        if row.raw == 0 and row.dispatch[1] == F32_MAX:
            pulse = 0
        if row.hits:
            if row.hits[0][1] == 2:
                pulse += 1
            pulses[row.elapsed] = pulse
    return pulses


def prediction_players(rows: list[Pass]) -> list[melee.PlayerState]:
    stream = CounterStream()
    players = [stream.step(row.fighter, row.motion, row.raw) for row in rows]
    for player in players:
        player.facing = True
    return players


class RelativeWitnessTests(unittest.TestCase):
    def setUp(self) -> None:
        data = FIXTURE.read_bytes()
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), "d9818715d0c07cd6e9f9bb59fea940a0ed8118f0a19bb6a72f50a6a01d080979"
        )
        rows = [Pass(*json.loads(line)) for line in data.splitlines()]
        self.assertEqual(len(rows), MEWTWO.passes + GAME_WATCH.passes)
        self.windows = {MEWTWO: rows[: MEWTWO.passes], GAME_WATCH: rows[MEWTWO.passes :]}

    def test_contiguous_passes_and_parsed_clocks(self) -> None:
        for loop, rows in self.windows.items():
            stream = CounterStream()
            previous = 0.0
            for elapsed, row in enumerate(rows):
                with self.subTest(fighter=loop.fighter, elapsed=elapsed):
                    self.assertEqual((row.fighter, row.motion), (loop.fighter, loop.motion))
                    self.assertEqual(
                        (row.elapsed, row.tick, row.raw), (elapsed, loop.start + elapsed, elapsed % loop.period)
                    )
                    player = stream.step(row.fighter, row.motion, row.raw)
                    self.assertEqual(player.action_frame, elapsed % loop.period + 1)
                    for event in (row.dispatch, row.wait, row.collision):
                        if event:
                            self.assertGreater(event[0], previous)
                            previous = event[0]

    def test_each_dispatch_wait_and_collision(self) -> None:
        for loop, rows in self.windows.items():
            prior = [0, 0, 8 if loop == MEWTWO else 4]
            for elapsed, row in enumerate(rows):
                with self.subTest(fighter=loop.fighter, elapsed=elapsed):
                    timer, cmd, hits = prediction(loop, elapsed)
                    self.assertEqual(row.dispatch[1:], prior)
                    self.assertEqual(row.collision[1:], [timer, cmd])
                    self.assertEqual(row.hits, hits)
                    if elapsed == 0 or timer == 6:
                        self.assertEqual(row.wait[1:], [-1 if elapsed == 0 else 0, loop.waiting_cmd - 4, 6])
                    elif hits and hits[0][1] == 2:
                        self.assertEqual(row.wait[1:], [0, -16, loop.duration])
                    else:
                        self.assertEqual(row.wait, [])
                    prior = [timer, cmd, row.raw]

    def test_wraps_and_pulse_counts(self) -> None:
        for loop, rows in self.windows.items():
            wraps = [r.elapsed for r in rows if r.elapsed and r.raw == 0]
            resumed = [r.elapsed for r in rows if r.raw == 0 and r.dispatch[1] == F32_MAX]
            starts = [r.elapsed for r in rows if r.hits and r.hits[0][1] == 2]
            self.assertEqual(wraps, list(range(loop.period, loop.passes, loop.period)))
            self.assertEqual(resumed, [51, 102, 153] if loop == MEWTWO else [72, 144])
            self.assertEqual(len(starts), 26 if loop == MEWTWO else 20)
            self.assertEqual(sum(bool(r.hits) for r in rows), len(starts) * loop.duration)
        for start in (23, 59):
            pulse = self.windows[GAME_WATCH][start : start + 3]
            self.assertEqual([(r.raw, r.hits[0][1]) for r in pulse], [(11, 2), (0, 3), (1, 3)])

    def test_catalog_slots_follow_script_traversal_not_animation_wrap(self) -> None:
        for loop, rows in self.windows.items():
            groups = select_hitbox_phases(melee.Character(loop.fighter), melee.Action(loop.motion))
            for row in rows:
                traversal, tick = divmod(row.elapsed, loop.traversal)
                # Stored keys count from 0 for Mewtwo and 1 for Game & Watch.
                key = tick + int(loop == GAME_WATCH) - int(traversal > 0)
                with self.subTest(fighter=loop.fighter, elapsed=row.elapsed):
                    expected = [
                        (group.hitbox_id, phase.combat.damage)
                        for group in groups
                        for phase in group.phases
                        if phase.start_frame <= key <= phase.end_frame
                    ]
                    self.assertEqual(expected, [(slot, damage) for slot, _, damage in row.hits])

    def test_mewtwo_static_prediction_is_not_a_fresh_or_resumed_witness(self) -> None:
        rows = self.windows[MEWTWO]
        players = prediction_players(rows)
        pulses = observed_pulses(rows)
        self.assertEqual(set(pulses.values()), set(range(1, 8)))
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        groups = select_hitbox_phases(melee.Character.MEWTWO, melee.Action(48))
        self.assertEqual(len(groups), 2)
        for elapsed, pulse in pulses.items():
            key = 5 + 7 * (pulse - 1)
            gap = 1 if elapsed < MEWTWO.traversal else 2
            early = players[elapsed - gap - 1]
            before = players[elapsed - 1]
            active = players[elapsed].action_frame
            self.assertEqual(active, key + gap)
            self.assertEqual((early.action_frame, before.action_frame), (key - 1, active - 1))
            self.assertFalse(rows[elapsed - gap].hits)
            self.assertIn(active, data.framedata[before.character][before.action])
            for group in groups:
                phase = group.phases[pulse - 1]
                with self.subTest(elapsed=elapsed, phase=phase.phase_id):
                    target.position.x = np.float32(phase.frames[0].x)
                    self.assertEqual(data.in_range(early, target, stage, phase_id=phase.phase_id), key)
                    self.assertEqual(data.in_range(before, target, stage, phase_id=phase.phase_id), 0)
                    for slot in (None, group.hitbox_id):
                        self.assertEqual(
                            data.in_range(before, target, stage, hitbox_id=slot), key + 7 if pulse < 7 else 0
                        )

    def test_game_watch_same_next_key_cannot_identify_the_pulse(self) -> None:
        rows = self.windows[GAME_WATCH]
        players = prediction_players(rows)
        pulses = observed_pulses(rows)
        data = melee.FrameData()
        stage = melee.Stage.FINAL_DESTINATION
        target = melee.PlayerState(character=melee.Character.FOX, on_ground=True)
        groups = select_hitbox_phases(melee.Character.GAMEANDWATCH, melee.Action(343))
        self.assertEqual(len(groups), 3)
        recorded = data.framedata[melee.Character.GAMEANDWATCH][melee.Action(343)]
        self.assertEqual(max(recorded), 11)
        self.assertIn(6, recorded)
        for group in groups:
            self.assertEqual(group.phases[4].start_frame, 42)
        for origin, pulse, state in ((4, 1, 2), (16, None, None), (40, 5, 2), (76, None, None), (88, 2, 3)):
            actor = players[origin]
            self.assertEqual((actor.action_frame, players[origin + 1].action_frame), (5, 6))
            self.assertEqual(pulses.get(origin + 1), pulse)
            self.assertEqual([hit[1] for hit in rows[origin + 1].hits], [] if state is None else [state] * 3)
            for group in groups:
                first, fifth = group.phases[0], group.phases[4]
                with self.subTest(origin=origin, slot=group.hitbox_id):
                    target.position.x = np.float32(first.frames[0].x)
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=first.phase_id), 6)
                    self.assertEqual(data.in_range(actor, target, stage, phase_id=fifth.phase_id), 0)

    def test_replaying_fresh_activity_mispredicts_resumed_slots(self) -> None:
        """Negative controls use only observed slot presence, independently of the timer prediction."""
        for loop, rows in self.windows.items():
            active = [bool(row.hits) for row in rows]
            replay = sum(on != active[i % loop.traversal] for i, on in enumerate(active))
            by_raw = sum(on != active[row.raw] for on, row in zip(active, rows, strict=True))
            self.assertEqual((replay, by_raw), (38, 38) if loop == MEWTWO else (26, 73))
