"""Author intent and resulting packets, without a console or emulator."""

import unittest
from copy import deepcopy

from melee.bot import (
    Abort, AttackAttempt, AttackType, Attempt, CharacterState, InitiateDashMontage,
    MontageEnd, SimpleControls, SimpleControlsV2, SmashAttempt, StickReferenceAxis as Axis,
    WavedashDirection, WavedashMontage,
)
from melee.enums import Action, Button, Character
from melee.framedata import FrameData
from melee.gamestate import GameState, PlayerState
from test_wavedash_inputs import RequestPad


class Pad(RequestPad):
    def flush(self) -> None:
        raise AssertionError("the host owns packet commits")


class SimpleControlsV2Tests(unittest.TestCase):
    frames: FrameData

    @classmethod
    def setUpClass(cls) -> None:
        cls.frames = FrameData()

    def setUp(self) -> None:
        self.pad = Pad()
        self.player = PlayerState(character=Character.MARIO, action=Action.STANDING, on_ground=True, jumps_left=2)

    def snapshot(self, frame: int, port: int = 1, match: int = 1) -> SimpleControlsV2:
        game = GameState(frame=frame, players={port: self.player, 3: PlayerState()})
        opponent = CharacterState(game, 3, frame_data=self.frames)
        return SimpleControlsV2(SimpleControls(game, port, self.pad, frame_data=self.frames), opponent, match)

    def test_no_button_or_packet_interface(self) -> None:
        controls = self.snapshot(0)
        for name in ("controller", "press_button", "tilt_stick", "tilt_analog", "release_all", "flush", "check_hold"):
            with self.subTest(name=name):
                self.assertFalse(hasattr(controls, name))

    def test_rejected_attack_allows_author_selected_defense_and_movement(self) -> None:
        c = self.snapshot(0)
        self.assertIs(c.tick(AttackAttempt(AttackType.FAIR)), MontageEnd.WaitingTimeout)
        c.move_toward(30, strength=0.5)
        self.assertTrue(c.shield())
        c.finish_frame()
        self.assertEqual(self.pad.current.main_stick, (0.75, 0.5))
        self.assertTrue(self.pad.current.button[Button.BUTTON_L])
        self.snapshot(1).finish_frame()
        self.assertFalse(self.pad.current.button[Button.BUTTON_L])
        self.assertEqual(self.pad.current.main_stick, (0.5, 0.5))

    def test_author_controls_wait_budget_and_when_to_tick(self) -> None:
        attempt = AttackAttempt(AttackType.JAB, max_wait_frames=1)
        self.player.hitlag_left = 1
        self.assertIsNone(self.snapshot(0).tick(attempt))
        self.player.hitlag_left = 0
        self.snapshot(1).finish_frame()
        self.assertFalse(self.pad.current.button[Button.BUTTON_A])
        for frame, pressed in enumerate((True, False, True), 2):
            c = self.snapshot(frame)
            self.assertIsNone(c.tick(attempt))
            self.assertIsNone(c.cancel(attempt))
            self.assertEqual(self.pad.current.button[Button.BUTTON_A], pressed)
            self.pad.prev = deepcopy(self.pad.current)
        self.player.action = Action.NEUTRAL_ATTACK_1
        self.assertIs(self.snapshot(5).tick(attempt), MontageEnd.Finished)
        self.assertFalse(self.pad.current.button[Button.BUTTON_A])
        self.assertIs(attempt.outcome, MontageEnd.Finished)

    def test_author_releases_smash_and_framework_confirms_start(self) -> None:
        attempt = SmashAttempt(Axis.UP)
        self.assertIsNone(self.snapshot(0).tick(attempt))
        self.player.action = Action.UPSMASH
        self.player.action_frame = 7
        for frame in (1, 2):
            self.assertIsNone(self.snapshot(frame).tick(attempt))
        attempt.release_charge()
        self.assertTrue(self.pad.current.button[Button.BUTTON_A])
        self.assertIsNone(self.snapshot(3).tick(attempt))
        self.assertFalse(self.pad.current.button[Button.BUTTON_A])
        self.assertGreater(attempt.current_power(), 1)
        self.player.action_frame = 8
        self.assertIs(self.snapshot(4).tick(attempt), MontageEnd.Finished)

    def test_author_decides_whether_to_follow_fallback(self) -> None:
        for follow in (True, False):
            with self.subTest(follow=follow):
                fallback = InitiateDashMontage(Axis.LEFT)
                attempt = Attempt(WavedashMontage(WavedashDirection.Right, angle_degrees=30, cancel_montage=fallback))
                self.assertIsNone(self.snapshot(0).tick(attempt))
                result = self.snapshot(1).cancel(attempt, follow_fallback=follow)
                self.assertIs(result, None if follow else MontageEnd.Cancelled)
                self.assertIs(attempt.current, fallback if follow else None)
                self.assertFalse(any(self.pad.current.button.values()))

    def test_interrupt_neutralizes_attack(self) -> None:
        attempt = AttackAttempt(AttackType.JAB)
        self.assertIsNone(self.snapshot(0).tick(attempt))
        self.player.action = Action.DAMAGE_HIGH_1
        self.player.hitstun_frames_left = 8
        self.assertIsInstance(self.snapshot(1).tick(attempt), Abort)
        self.assertFalse(self.pad.current.button[Button.BUTTON_A])

    def test_attempt_cannot_cross_ports_or_matches(self) -> None:
        attempt = SmashAttempt(Axis.UP)
        self.assertIsNone(self.snapshot(0).tick(attempt))
        for port, match in ((2, 1), (1, 2)):
            with self.subTest(port=port, match=match), self.assertRaises(ValueError):
                self.snapshot(1, port, match).cancel(attempt)
        self.assertTrue(self.pad.current.button[Button.BUTTON_A])
        self.assertIs(self.snapshot(1).cancel(attempt), MontageEnd.Cancelled)
        self.assertFalse(self.pad.current.button[Button.BUTTON_A])

    def test_only_popo_can_confirm(self) -> None:
        self.player.character = Character.POPO
        self.player.nana = PlayerState(character=Character.NANA, action=Action.NEUTRAL_ATTACK_1)
        attempt = AttackAttempt(AttackType.JAB)
        self.assertIsNone(self.snapshot(0).tick(attempt))
        self.assertIsNone(self.snapshot(1).tick(attempt))
        self.player.action = Action.NEUTRAL_ATTACK_1
        self.assertIs(self.snapshot(2).tick(attempt), MontageEnd.Finished)

    def test_jump_uses_available_edge_and_respects_hitlag(self) -> None:
        self.pad.prev.button[Button.BUTTON_X] = True
        self.player.hitlag_left = 1
        self.assertFalse(self.snapshot(0).jump())
        self.player.hitlag_left = 0
        self.assertTrue(self.snapshot(1).jump())
        self.assertTrue(self.pad.current.button[Button.BUTTON_Y])
        self.pad.prev.button[Button.BUTTON_Y] = True
        self.assertFalse(self.snapshot(2).jump())

    def test_one_frame_requests_rearm_without_an_author_managing_inputs(self) -> None:
        for move, button in ((AttackType.GRAB, Button.BUTTON_Z), (AttackType.UP_B, Button.BUTTON_B),
                             (AttackType.JAB, Button.BUTTON_A)):
            with self.subTest(move=move):
                self.pad = Pad()
                for frame, expected in enumerate((True, False, True)):
                    self.assertEqual(self.snapshot(frame).try_attack(move), expected)
                    self.assertEqual(self.pad.current.button[button], expected)
                    self.pad.prev = deepcopy(self.pad.current)

    def test_throw_requires_a_grab(self) -> None:
        controls = self.snapshot(0)
        self.assertFalse(controls.try_attack(AttackType.UTHROW))
        self.player.action = Action.GRAB_WAIT
        self.assertTrue(self.snapshot(1).try_attack(AttackType.UTHROW))
        self.assertEqual(self.pad.current.main_stick, (0.5, 1.0))
