"""Check grounded Reflector jump edges against the preceding public POST and delivered PRE."""

import hashlib
import json
import unittest
from collections import Counter
from itertools import pairwise, product
from pathlib import Path
from typing import NamedTuple

import numpy as np

import melee
from frame_witness import CounterStream
from melee.bot import CharacterState, MultishineMontage, SimpleControls, WavedashDirection, WavedashMontage
from test_wavedash_clocks import RequestPad

FIXTURE = Path(__file__).with_name("test_artifacts") / "reflector_inputs.jsonl"
B, X, Y = 0x200, 0x400, 0x800
FRESH, HELD, RELEASE, LATE = range(4)


class Sample(NamedTuple):
    pre: int
    buttons: int
    post: int
    raw: int
    public: int


def recordings():
    for fighter, trial, port, start, release, standing, rows in map(json.loads, FIXTURE.read_bytes().splitlines()):
        yield fighter, trial, port, start, release - start, standing - start, [Sample(*r) for r in rows]


class ReflectorInputTests(unittest.TestCase):
    def test_complete_mirrored_trials_and_public_counters(self) -> None:
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "867b20f33426bd09debb1e86b50e83ce4c109796d03277dbdaaef8b3e733af16",
        )
        cases = list(recordings())
        self.assertEqual(
            [case[:3] for case in cases],
            [key for key in product((1, 22), range(4), (1, 2)) for _ in range(12 if key[1] == LATE else 14)],
        )
        self.assertEqual(len({case[:4] for case in cases}), 216)
        stream = CounterStream()
        for fighter, trial, port, start, release, standing, samples in cases:
            with self.subTest(fighter=fighter, trial=trial, port=port, start=start):
                self.assertEqual(samples[0][:3], (14, 0, 14))
                self.assertEqual(samples[1], (14, B, 360, 1, 1))
                self.assertEqual([s[2:] for s in samples[2:4]], [(360, 2, 2), (360, 3, 3)])
                self.assertEqual(samples[4].pre, 361)
                self.assertEqual(samples[-1].buttons, 0)
                for t, sample in enumerate(samples, -1):
                    self.assertEqual(bool(sample.buttons & B), 0 <= t < release)
                    actor = stream.step(fighter, sample.post, sample.raw, air=sample.post == 25)
                    self.assertEqual(actor.action_frame, sample.public)
                    self.assertEqual(sample.public, sample.raw + int(sample.post != 360))
                exit_at = next(i for i, s in enumerate(samples, -1) if s.post in (24, 363))
                self.assertEqual(len(samples), max(exit_at, release) + 3)
                self.assertEqual(
                    [s[2:] for s in samples[4 : exit_at + 1]], [(361, i, i + 1) for i in range(exit_at - 3)]
                )
                exit_motion = samples[exit_at + 1].post
                self.assertEqual(samples[exit_at + 1][2:], (exit_motion, 0, 1))
                self.assertEqual(samples[exit_at + 2][2:], (exit_motion, 1, 2))
                recovery = 18 if exit_motion == 363 else 54 if fighter == 1 else 60
                self.assertEqual(standing, exit_at + recovery)

    def test_only_new_jump_bits_on_loop_pre_enter_squat(self) -> None:
        probes = Counter()
        entries = Counter()
        fresh = Counter()
        simultaneous_release = Counter()
        for fighter, trial, port, start, _, _, samples in recordings():
            jump = X if port == 1 else Y
            for t, (before, after) in enumerate(pairwise(samples)):
                buttons = after.buttons & (X | Y)
                if not buttons:
                    self.assertFalse(before.post != 24 and after.post == 24)
                    continue
                with self.subTest(fighter=fighter, trial=trial, port=port, frame=start + t):
                    self.assertIn(buttons, (jump, X | Y))
                    new = buttons & ~before.buttons
                    if not new:
                        kind = "held"
                    elif before.buttons & (X | Y):
                        kind = "opposite"
                        self.assertEqual(new, (X | Y) ^ jump)
                    elif t >= 2 and samples[t - 1].buttons & jump:
                        kind = "reset"
                    else:
                        kind = "fresh"
                    probes[kind, after.post] += 1
                    if new and before.buttons & B and not after.buttons & B:
                        simultaneous_release[kind, after.pre, after.post] += 1
                    if trial == FRESH:
                        self.assertEqual(kind, "fresh")
                        self.assertTrue(before.buttons & B)
                        fresh[t, bool(after.buttons & B), after.post] += 1
                    if trial == HELD and t > 2:
                        self.assertIn(kind, ("held", "opposite", "reset"))
                    self.assertIn(before.post, (360, 361))
                    self.assertEqual(after.post, 24 if new and after.pre == 361 else after.pre)
                    if before.post == 360:
                        self.assertEqual(after.pre, 361 if before.public == 3 else 360)
                    if after.post == 24:
                        entries[before.post, before.public] += 1
        self.assertEqual(
            probes,
            {
                ("fresh", 360): 80,
                ("fresh", 24): 96,
                ("fresh", 363): 16,
                ("held", 361): 300,
                ("opposite", 24): 16,
                ("reset", 24): 28,
                ("reset", 363): 4,
            },
        )
        self.assertEqual(entries.total(), 140)
        self.assertEqual(
            simultaneous_release,
            {("fresh", 360, 360): 8, ("fresh", 361, 24): 32, ("opposite", 361, 24): 4},
        )
        self.assertEqual((entries[360, 3], entries[361, 1], entries[361, 2]), (24, 20, 24))
        self.assertEqual(
            fresh, {(t, held, 360 if t < 3 else 24): 4 for t, held in product((1, 2, 3, 4, 5, 9, 24), (False, True))}
        )

    def test_wavedash_matches_delivered_jump_edges_with_b_held(self) -> None:
        stream = CounterStream()
        frames = melee.FrameData()
        matched = Counter()
        for fighter, trial, port, start, _, _, samples in recordings():
            edge = next((i for i, s in enumerate(samples) if s.post == 24), None)
            if edge is None or not samples[edge].buttons & B or samples[edge].buttons & (X | Y) == X | Y:
                continue
            reset = bool(samples[edge - 2].buttons & (X | Y))
            handoff = edge - 1 - reset
            jump = melee.Button.BUTTON_X if port == 1 else melee.Button.BUTTON_Y
            pad = RequestPad(port)
            pad.press_button(melee.Button.BUTTON_B)
            if reset:
                pad.press_button(jump)
            pad.flush()
            montage = WavedashMontage(WavedashDirection.Right, angle_degrees=30, jump_button=jump)
            with self.subTest(fighter=fighter, trial=trial, port=port, start=start):
                self.assertEqual(samples[handoff].buttons, B | ((X if port == 1 else Y) if reset else 0))
                for i in range(handoff, edge):
                    before = samples[i]
                    actor = stream.step(fighter, before.post, before.raw)
                    actor.stock, actor.jumps_left = 4, 2
                    game = melee.GameState(frame=start + i - 1, players={port: actor, 3 - port: melee.PlayerState()})
                    controls = SimpleControls(game, port, pad, frame_data=frames)
                    opponent = CharacterState(game, 3 - port, frame_data=frames)
                    self.assertIs(montage.tick(controls, controls.character_state, opponent, game), montage)
                    pad.flush()
                    expected = melee.ControllerState()
                    expected.button[melee.Button.BUTTON_B] = True
                    expected.button[jump] = bool(samples[i + 1].buttons & (X | Y))
                    self.assertEqual(pad.prev, expected)
                matched[reset, samples[edge - 1].post, samples[edge - 1].public] += 1
        self.assertEqual(matched[False, 360, 3], 4)
        self.assertEqual(matched[False, 361, 1], 4)
        self.assertEqual(matched[False, 361, 2], 4)
        self.assertEqual(matched[True, 361, 22], 4)
        self.assertEqual(matched.total(), 48)

    def test_multishine_requests_match_an_accepted_recorded_prefix(self) -> None:
        """Compare controller requests through the first X/Y edge, without simulating transport."""
        stream = CounterStream()
        frames = melee.FrameData()
        matched = set()
        for fighter, trial, port, start, _, _, samples in recordings():
            if trial not in (FRESH, RELEASE):
                continue
            jump = melee.Button.BUTTON_X if port == 1 else melee.Button.BUTTON_Y
            montage = MultishineMontage(jump_button=jump)
            pad = RequestPad(port)
            for t, (before, after) in enumerate(pairwise(samples)):
                actor = stream.step(fighter, before.post, before.raw, hurt=2 if t == 1 else 0)
                actor.stock, actor.jumps_left, actor.facing = 4, 2, port == 1
                actor.position.x = np.float32(-60 if port == 1 else 60)
                game = melee.GameState(frame=start + t - 1, stage=melee.Stage.FINAL_DESTINATION)
                game.players = {port: actor, 3 - port: melee.PlayerState()}
                controls = SimpleControls(game, port, pad, frame_data=frames)
                opponent = CharacterState(game, 3 - port, frame_data=frames)
                self.assertIs(montage.tick(controls, controls.character_state, opponent, game), montage)
                pad.flush()
                expected = {melee.Button.BUTTON_B} if after.buttons & B else set()
                if after.buttons & (X | Y):
                    expected.add(jump)
                if {button for button, pressed in pad.prev.button.items() if pressed} != expected:
                    break
                self.assertEqual(pad.prev.main_stick, (0.5, 0 if t == 0 else 0.5))
                self.assertEqual(pad.prev.c_stick, (0.5, 0.5))
                self.assertEqual((pad.prev.l_shoulder, pad.prev.r_shoulder), (0, 0))
                if jump in expected:
                    self.assertEqual((after.pre, after.post, after.public), (361, 24, 1))
                    matched.add((fighter, port))
                    break
        self.assertEqual(matched, set(product((1, 22), (1, 2))))

    def test_release_without_jump_and_after_release_edges(self) -> None:
        controls = Counter()
        edges = Counter()
        for _, trial, _, _, release, standing, samples in recordings():
            if trial != RELEASE:
                continue
            presses = [t for t, s in enumerate(samples, -1) if s.buttons & (X | Y)]
            if not presses:
                end = next(t for t, s in enumerate(samples, -1) if s.post == 363)
                controls[release, end, standing] += 1
                self.assertEqual(samples[end].post, 361)
                self.assertEqual(samples[end + 1], (363, 0, 363, 0, 1))
            else:
                (edge,) = presses
                self.assertLess(release, edge)
                after = samples[edge + 1]
                edges[release, edge, after.pre, after.post] += 1
        self.assertEqual(controls, {**{(r, 21, 39): 4 for r in (1, 3, 4, 8, 12)}, (24, 25, 43): 4})
        accepted = ((1, 3), (1, 4), (2, 3), (3, 4), (4, 5), (8, 9), (12, 13))
        self.assertEqual(edges, {**{(r, t, 361, 24): 4 for r, t in accepted}, (24, 25, 363, 363): 4})

    def test_same_late_public_frame_can_precede_loop_or_end(self) -> None:
        outcomes = Counter()
        for _, trial, _, _, release, _, samples in recordings():
            if trial != LATE:
                continue
            presses = [t for t, s in enumerate(samples, -1) if s.buttons & (X | Y)]
            t = presses[-1]
            before, after = samples[t : t + 2]
            self.assertEqual(before[2:], (361, t - 4, t - 3))
            self.assertFalse(before.buttons & (X | Y))
            reset = len(presses) > 1
            if reset:
                self.assertEqual(presses, [*range(2, 24), 25])
            outcomes[t, release, reset, after.pre, after.post] += 1
        self.assertEqual(
            outcomes,
            {
                **{(20, r, False, 361, 24): 4 for r in (1, 20, 22)},
                **{(21, r, False, 363, 363): 4 for r in (1, 20)},
                **{(21, r, False, 361, 24): 4 for r in (21, 23)},
                **{(25, 24, reset, 363, 363): 4 for reset in (False, True)},
                **{(25, 27, reset, 361, 24): 4 for reset in (False, True)},
                (25, 25, False, 361, 24): 4,
            },
        )
