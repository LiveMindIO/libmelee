"""Compare the public squat and landing clocks with delivered Y/L edges."""

import hashlib
import io
import json
import struct
import unittest
from itertools import product
from pathlib import Path

import melee
from frame_witness import CounterStream
from melee.bot import CharacterState, SimpleControls, WavedashDirection, WavedashMontage

FIXTURE = Path(__file__).with_name("test_artifacts") / "wavedash_clocks.jsonl"
SQUAT = {1: 3, 9: 5, 19: 6}
OFFSETS = {50: 0, 150: -1, 250: 1, 350: 5}


class RequestPad(melee.Controller):
    """Keep the controller's request coordinates, without a Dolphin pipe."""

    def __init__(self, port: int) -> None:
        self.port = port
        self.prev = melee.ControllerState()
        self.current = melee.ControllerState()
        self.logger = None
        self.pipe = io.StringIO()
        self._fix_analog_inputs = False

    def _write(self, command: str) -> None:
        self.pipe.write(command)


class WavedashClockTests(unittest.TestCase):
    def test_public_frames_and_delivered_edges_on_both_ports(self) -> None:
        data = FIXTURE.read_bytes()
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), "02ef36cff4c80babaa4f42a6e93d4d1cc2085bc6a3cfbdee332b18affd07cfd3"
        )
        trials = list(map(json.loads, data.splitlines()))
        self.assertEqual([tuple(row[:3]) for row in trials], list(product(SQUAT, (1, 2), OFFSETS)))
        stream = CounterStream()
        for fighter, port, jump, dodge, offset, x, y, samples in trials:
            with self.subTest(fighter=fighter, port=port, jump=jump):
                self.assertEqual(offset, OFFSETS[jump])
                self.assertEqual(dodge, jump + SQUAT[fighter] + offset)
                self.assertEqual(x > 0.5, (port == 1) != (offset == 5))
                self.assertAlmostEqual(y, 0.25)
                expected = [(14, int(samples[0][2]) + 1)]
                expected.extend((24, i + 1) for i in range(SQUAT[fighter]))
                if offset == -1:
                    expected.extend((25, i + 1) for i in range({1: 21, 9: 42, 19: 47}[fighter]))
                    expected.extend((42, i + 1) for i in range(30))
                else:
                    expected.extend((25, i + 1) for i in range(offset))
                    duration = {1: 32, 9: 10, 19: 11}[fighter] if offset == 5 else offset
                    expected.extend((236, i + 1) for i in range(duration))
                    expected.extend((43, i) for i in range(1, 29, 3))
                expected.append((14, 1))
                start_x = samples[0][3]
                for index, (sample, clock) in enumerate(zip(samples, expected, strict=True)):
                    frame, motion, raw, px, _, air, jumps, buttons = sample
                    self.assertEqual(frame, jump - 1 + index)
                    self.assertEqual(buttons, {jump: 0x800, dodge: 0x40}.get(frame, 0))
                    player = stream.step(fighter, motion, raw, air=bool(air))
                    self.assertEqual((motion, player.action_frame), clock)
                    if motion == 43:
                        tick = (clock[1] - 1) // 3
                        self.assertEqual(raw, struct.unpack(">f", struct.pack(">f", tick * 30.1 / 10))[0])
                    self.assertEqual(player.on_ground, motion not in (25, 236))
                    self.assertEqual(jumps, 2 if player.on_ground else 1)
                    if frame < max(dodge, jump + SQUAT[fighter]):
                        self.assertEqual(px, start_x)
                    else:
                        self.assertGreater((px - start_x) * (x - 0.5), 0)

    def test_montage_matches_each_on_time_request_until_standing(self) -> None:
        frames = melee.FrameData()
        for fighter, port, _, dodge, offset, x, y, samples in map(json.loads, FIXTURE.read_bytes().splitlines()):
            if offset:
                continue
            with self.subTest(fighter=fighter, port=port):
                stream = CounterStream()
                pad = RequestPad(port)
                direction = WavedashDirection.Right if port == 1 else WavedashDirection.Left
                montage = WavedashMontage(direction, angle_degrees=30)
                for index, (frame, motion, raw, px, py, air, jumps, _) in enumerate(samples):
                    actor = stream.step(fighter, motion, raw, air=bool(air))
                    actor.position.x, actor.position.y = px, py
                    actor.jumps_left, actor.stock, actor.facing = jumps, 4, port == 1
                    state = melee.GameState(frame=frame, stage=melee.Stage.FINAL_DESTINATION)
                    state.players = {port: actor, 3 - port: melee.PlayerState()}
                    controls = SimpleControls(state, port, pad, frame_data=frames)
                    opponent = CharacterState(state, 3 - port, frame_data=frames)
                    result = montage.tick(controls, controls.character_state, opponent, state)
                    pad.flush()
                    last = index == len(samples) - 1
                    self.assertIs(result, True if last else montage)
                    next_buttons = 0 if last else samples[index + 1][-1]
                    pressed = [button for button, held in pad.prev.button.items() if held]
                    self.assertEqual(
                        pressed, {0: [], 0x800: [melee.Button.BUTTON_Y], 0x40: [melee.Button.BUTTON_L]}[next_buttons]
                    )
                    if frame == dodge - 1:
                        self.assertEqual((motion, actor.action_frame), (24, SQUAT[fighter]))
                        self.assertAlmostEqual(pad.prev.main_stick[0], x)
                        self.assertAlmostEqual(pad.prev.main_stick[1], y)
                    else:
                        self.assertEqual(pad.prev.main_stick, (0.5, 0.5))
