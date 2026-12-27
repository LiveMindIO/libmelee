"""Wavedash activation and jump edges at controller flush boundaries."""

import io
import unittest
from itertools import product

import melee
from melee.bot import Abort, CharacterState, MontageState, SimpleControls, WavedashDirection, WavedashMontage
from melee.bot.input_montage import InputMontage
from melee.enums import Action, Button, Character

X, Y = Button.BUTTON_X, Button.BUTTON_Y
B = Button.BUTTON_B
REFLECTOR_FIGHTERS = (Character.FOX, Character.FALCO)


class RequestPad(melee.Controller):
    def __init__(self) -> None:
        self.port = 1
        self.prev = melee.ControllerState()
        self.current = melee.ControllerState()
        self.logger = None
        self.pipe = io.StringIO()
        self._fix_analog_inputs = False

    def _write(self, command: str) -> None:
        assert self.pipe is not None
        self.pipe.write(command)


class WavedashInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.frames = melee.FrameData()
        cls.addClassCleanup(delattr, cls, "frames")

    def _reset(self, fighter: Character = Character.FOX, jump: Button = Y) -> None:
        self.pad = RequestPad()
        self.player = melee.PlayerState(character=fighter, jumps_left=2, stock=4)
        self.state = melee.GameState(frame=0, players={1: self.player, 2: melee.PlayerState()})
        self.montage = WavedashMontage(WavedashDirection.Right, angle_degrees=30, jump_button=jump)

    def _step(
        self, action: Action = Action.STANDING, at: int = 1, *, cancel: bool = False
    ) -> InputMontage | bool | Abort | None:
        self.state.frame += 1
        self.player.action, self.player.action_frame = action, at
        controls = SimpleControls(self.state, 1, self.pad, frame_data=self.frames)
        opponent = CharacterState(self.state, 2, frame_data=self.frames)
        previous = self.pad.prev
        advance = self.montage.cancel if cancel else self.montage.tick
        result = advance(controls, controls.character_state, opponent, self.state)
        self.assertIs(self.pad.prev, previous, "montage flushed the controller")
        self.pad.flush()
        self.assertEqual(self.pad.prev, self.pad.current)
        return result

    def _packet(self, button: Button | None = None, *, keep_b: bool = False) -> None:
        expected = melee.ControllerState()
        expected.button[B] = keep_b
        if button is not None:
            expected.button[button] = True
        self.assertEqual(self.pad.prev, expected)

    def _start(self, fighter: Character = Character.FOX) -> None:
        self._reset(fighter)
        self.assertIs(self._step(), self.montage)
        self._packet(Y)

    def _assert_abort(self, action: Action, at: int) -> None:
        with self.assertLogs("melee.bot.input_montage", "WARNING"):
            self.assertIsInstance(self._step(action, at), Abort)
        self.assertIs(self.montage.get_montage_state(), MontageState.Aborted)
        self._packet()

    def test_start_uses_only_the_committed_jump_bit(self) -> None:
        for jump, held, change_pending in product((X, Y), ((), (X,), (Y,), (X, Y)), (False, True)):
            with self.subTest(jump=jump, held=held, change_pending=change_pending):
                self._reset(jump=jump)
                for button in held:
                    self.pad.press_button(button)
                self.pad.flush()
                if change_pending:
                    self.pad.release_all()
                    if jump not in held:
                        self.pad.press_button(jump)
                if jump in held:
                    self.assertIs(self._step(), self.montage)
                    self._packet()
                self.assertIs(self._step(at=2), self.montage)
                self._packet(jump)

    def test_unconfirmed_jump_retries_with_a_fresh_edge(self) -> None:
        for jump in (X, Y):
            with self.subTest(jump=jump):
                self._reset(jump=jump)
                for frame, button in enumerate((jump, None, jump), 1):
                    self.assertIs(self._step(at=frame), self.montage)
                    self._packet(button)

    def test_squat_stops_retries_and_schedules_only_the_final_dodge(self) -> None:
        self._start()
        for frame in (1, 2):
            self.assertIs(self._step(Action.KNEE_BEND, frame), self.montage)
            self._packet()
        self.assertIs(self._step(Action.KNEE_BEND, 3), self.montage)
        self.assertEqual([b for b, down in self.pad.prev.button.items() if down], [Button.BUTTON_L])
        self.assertGreater(self.pad.prev.main_stick[0], 0.5)
        self.assertAlmostEqual(self.pad.prev.main_stick[1], 0.25)
        self.assertIs(self._step(Action.LANDING_SPECIAL), self.montage)
        self._packet()
        self.assertIs(self._step(), True)
        self._packet()

    def test_hitlag_or_missed_squat_aborts_and_neutralizes(self) -> None:
        for action, frame, hitlag in ((Action.STANDING, 2, 1), (Action.KNEE_BEND, 4, 0)):
            with self.subTest(action=action):
                self._start()
                self.player.hitlag_left = hitlag
                self._assert_abort(action, frame)

    def test_cancel_releases_jump(self) -> None:
        self._start()
        self.assertIsNone(self._step(cancel=True))
        self.assertIs(self.montage.get_montage_state(), MontageState.Cancelled)
        self._packet()

    def test_retries_use_the_original_frame_budget(self) -> None:
        self._start()
        for frame in range(2, 41):
            self.assertIs(self._step(at=frame), self.montage)
        self.pad.press_button(Y)
        self.pad.tilt_analog(Button.BUTTON_MAIN, 1, 0)
        self.assertIs(self._step(at=41), False)
        self.assertIs(self.montage.get_montage_state(), MontageState.TimedOut)
        self._packet()

    def _check_excluded(self, fighter: Character, motion: int, *, grounded: bool, at: int = 3) -> None:
        with self.subTest(fighter=fighter, motion=motion, grounded=grounded, at=at):
            with self.subTest(retry=False):
                self._reset(fighter)
                self.player.on_ground = grounded
                self.pad.press_button(Button.BUTTON_A)
                self.assertIs(self._step(Action(motion), at), self.montage)
                self.assertIs(self.montage.get_montage_state(), MontageState.Waiting)
                self._packet(Button.BUTTON_A)
            with self.subTest(retry=True):
                self._start(fighter)
                self.player.on_ground = grounded
                self._assert_abort(Action(motion), at)

    def test_other_fighters_cannot_use_reflector_aliases(self) -> None:
        for fighter, motion in product(map(Character, range(27)), (360, 361, 364, 365, 366)):
            if fighter not in REFLECTOR_FIGHTERS:
                self._check_excluded(fighter, motion, grounded=True)

    def test_only_final_ground_startup_and_ground_loop_allow_reflector_jumps(self) -> None:
        for fighter in REFLECTOR_FIGHTERS:
            for motion in range(360, 370):
                self._check_excluded(fighter, motion, grounded=False)
            for motion in range(362, 370):
                self._check_excluded(fighter, motion, grounded=True)
            for frame in (1, 2, 4):
                self._check_excluded(fighter, 360, grounded=True, at=frame)

    def test_reflector_attempts_preserve_only_an_existing_b_hold_until_squat(self) -> None:
        starts = ((360, 3), (361, 1), (361, 2), (361, 18), (361, 22))
        for fighter, jump, (motion, at), keep_b in product(REFLECTOR_FIGHTERS, (X, Y), starts, (False, True)):
            with self.subTest(fighter=fighter, jump=jump, motion=motion, at=at, keep_b=keep_b):
                self._reset(fighter, jump)
                if keep_b:
                    self.pad.press_button(B)
                self.pad.press_button(jump)
                self.pad.flush()
                self.assertIs(self._step(Action(motion), at), self.montage)
                self._packet(keep_b=keep_b)
                self.assertIs(self._step(Action.DOWN_B_GROUND, 1 if motion == 360 else at + 1), self.montage)
                self._packet(jump, keep_b=keep_b)
                self.assertIs(self._step(Action.KNEE_BEND), self.montage)
                self._packet()

    def test_reflector_release_before_confirmation_aborts_instead_of_starting_another_move(self) -> None:
        for fighter in REFLECTOR_FIGHTERS:
            self._reset(fighter)
            self.pad.press_button(B)
            self.pad.flush()
            self.assertIs(self._step(Action.DOWN_B_GROUND_START, 3), self.montage)
            self._packet(Y, keep_b=True)
            self._assert_abort(Action(363), 1)
