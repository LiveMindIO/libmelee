"""Exercise the executor through the real InputMontage lifecycle."""

import unittest

from melee.bot import Abort, CharacterState, InputMontage, MontageEnd, MontageExecutor, MontageState, SimpleControls
from melee.enums import Action, Button, Character
from melee.framedata import FrameData
from melee.gamestate import GameState, PlayerState


class _Controls(SimpleControls):
    def __init__(self) -> None:
        self.inputs: list[Button | None] = []

    def press_button(self, button: Button) -> None:
        self.inputs.append(button)

    def release_all(self) -> None:
        self.inputs.append(None)


class _Probe(InputMontage):
    def __init__(self, *, ready: bool = True, fallback: InputMontage | None = None) -> None:
        super().__init__(2, cancel_montage=fallback)
        self.ready = ready
        self.starts: list[int] = []
        self.ticks: list[int] = []
        self.result: InputMontage | Abort | bool = self

    def can_start(
        self, controls: SimpleControls, player_state: CharacterState, opponent_state: CharacterState, state: GameState
    ) -> bool:
        self.starts.append(state.frame)
        return self.ready

    def should_abort(
        self, controls: SimpleControls, player_state: CharacterState, opponent_state: CharacterState, state: GameState
    ) -> None:
        return None

    def on_tick(
        self, controls: SimpleControls, player_state: CharacterState, opponent_state: CharacterState, state: GameState
    ) -> InputMontage | Abort | bool:
        self.ticks.append(state.frame)
        controls.press_button(Button.BUTTON_X)
        return self.result


class MontageExecutorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.frame_data = FrameData()

    def setUp(self) -> None:
        self.controls = _Controls()

    def frame(self, number: int) -> tuple[SimpleControls, CharacterState, CharacterState, GameState]:
        game = GameState(frame=number)
        player = CharacterState(game, 1, frame_data=self.frame_data)
        opponent = CharacterState(game, 2, frame_data=self.frame_data)
        return self.controls, player, opponent, game

    def test_zero_requires_immediate_start_and_negative_is_invalid(self) -> None:
        with self.assertRaises(ValueError):
            MontageExecutor(_Probe(), max_wait_frames=-1)
        self.assertIsNone(MontageExecutor(_Probe(), max_wait_frames=0).tick(*self.frame(0)))
        blocked = MontageExecutor(_Probe(ready=False), max_wait_frames=0)
        self.assertIs(blocked.tick(*self.frame(1)), MontageEnd.WaitingTimeout)
        self.assertEqual(self.controls.inputs, [Button.BUTTON_X])

    def test_wait_timeout_and_wait_cancellation_preserve_unrelated_input(self) -> None:
        self.controls.press_button(Button.BUTTON_B)
        for cancel in (False, True):
            with self.subTest(cancel=cancel):
                node = _Probe(ready=False, fallback=_Probe())
                run = MontageExecutor(node, max_wait_frames=2)
                for frame in (-3, -3, -4, -1):
                    self.assertIsNone(run.tick(*self.frame(frame)))
                self.assertIs(run.current, node)
                result = run.cancel(*self.frame(0)) if cancel else run.tick(*self.frame(0))
                self.assertIs(result, MontageEnd.Cancelled if cancel else MontageEnd.WaitingTimeout)
                self.assertIsNone(run.current)
                node.ready = True
                self.assertIs(run.tick(*self.frame(1)), result)
                self.assertEqual(node.starts, [-3, -1] if cancel else [-3, -1, 0])
                self.assertEqual(node.ticks, [])
                self.assertEqual(self.controls.inputs, [Button.BUTTON_B])

    def test_last_start_attempt_still_has_full_active_budget(self) -> None:
        node = _Probe(ready=False)
        run = MontageExecutor(node, max_wait_frames=1)
        self.assertIsNone(run.tick(*self.frame(9)))
        node.ready = True
        for frame in (10, 10, 9, 11):
            self.assertIsNone(run.tick(*self.frame(frame)))
        self.assertIs(run.tick(*self.frame(12)), MontageEnd.ActiveTimeout)
        self.assertIs(run.cancel(*self.frame(13)), MontageEnd.ActiveTimeout)
        self.assertEqual(node.ticks, [10, 11])
        self.assertEqual(node.get_montage_state(), MontageState.TimedOut)
        self.assertEqual(self.controls.inputs, [Button.BUTTON_X, Button.BUTTON_X, None])

    def test_jab_counter_repeat_skip_and_wrap_do_not_change_tick_budgets(self) -> None:
        node = _Probe(ready=False)
        run = MontageExecutor(node, max_wait_frames=1)
        for frame, counter in ((10, 31), (10, 32), (11, 31), (16, 36), (17, 1)):
            controls, player, opponent, game = self.frame(frame)
            game.players[1] = PlayerState(
                character=Character.FOX, action=Action.LOOPING_ATTACK_MIDDLE, action_frame=counter
            )
            node.ready = frame > 10
            result = run.tick(controls, player, opponent, game)
            self.assertIs(result, MontageEnd.ActiveTimeout if frame == 17 else None)
        self.assertEqual(node.starts, [10, 11])
        self.assertEqual(node.ticks, [11, 16])
        self.assertEqual(self.controls.inputs, [Button.BUTTON_X, Button.BUTTON_X, None])

    def test_ordered_branch_is_selected_once_and_success_keeps_input_held(self) -> None:
        opening, first, selected, last = _Probe(), _Probe(ready=False), _Probe(), _Probe()
        opening.result = selected.result = True
        opening.add_branch(first).add_branch(selected).add_branch(last)
        run = MontageExecutor(opening, max_wait_frames=0)
        self.assertIsNone(run.tick(*self.frame(1)))
        self.assertIs(run.current, selected)
        self.assertIsNone(run.tick(*self.frame(1)))
        self.assertIsNone(run.cancel(*self.frame(1)))
        self.assertEqual(self.controls.inputs, [Button.BUTTON_X])
        self.assertIs(run.tick(*self.frame(2)), MontageEnd.Finished)
        self.assertIsNone(run.current)
        self.assertEqual((first.starts, selected.starts, last.starts), ([1], [1], []))
        self.assertEqual(selected.ticks, [2])
        self.assertEqual(self.controls.inputs, [Button.BUTTON_X, Button.BUTTON_X])

    def test_direct_handoff_and_fallback_each_get_a_fresh_wait_budget(self) -> None:
        fallback = _Probe(ready=False)
        next_node = _Probe(ready=False, fallback=fallback)
        opening = _Probe(ready=False)
        opening.result = next_node
        run = MontageExecutor(opening, max_wait_frames=1)
        for frame, node in ((0, opening), (2, next_node), (5, fallback)):
            self.assertIs(run.current, node)
            self.assertIsNone(run.tick(*self.frame(frame)))
            node.ready = True
            self.assertIsNone(run.tick(*self.frame(frame + 1)))
            if node is next_node:
                self.assertIsNone(run.cancel(*self.frame(4)))
                self.assertIsNone(run.tick(*self.frame(4)))
        self.assertEqual((opening.starts, next_node.starts, fallback.starts), ([0, 1], [2, 3], [5, 6]))
        self.assertIs(next_node.get_montage_state(), MontageState.Cancelled)
        self.assertEqual(self.controls.inputs, [Button.BUTTON_X, Button.BUTTON_X, None, Button.BUTTON_X])

    def test_recovery_cancellation_discards_fallback(self) -> None:
        fallback = _Probe()
        run = MontageExecutor(_Probe(fallback=fallback), max_wait_frames=0)
        run.tick(*self.frame(10))
        self.assertIs(run.cancel(*self.frame(11), follow_fallback=False), MontageEnd.Cancelled)
        self.assertIs(run.tick(*self.frame(12)), MontageEnd.Cancelled)
        self.assertEqual(fallback.starts, [])
        self.assertEqual(self.controls.inputs, [Button.BUTTON_X, None])

    def test_abort_observers_see_neutral_input_before_detach(self) -> None:
        node = _Probe()
        abort = Abort("interrupted")
        node.result = abort
        run = MontageExecutor(node, max_wait_frames=0)
        observed: list[Abort] = []

        def observe(result: Abort) -> None:
            self.assertIs(run.current, node)
            self.assertEqual(self.controls.inputs, [Button.BUTTON_X, None])
            observed.append(result)

        node.add_abort_listener(observe)
        with self.assertLogs("melee.bot.input_montage", level="WARNING"):
            self.assertIs(run.tick(*self.frame(1)), abort)
        self.assertIs(run.tick(*self.frame(2)), abort)
        self.assertIsNone(run.current)
        self.assertEqual(observed, [abort])

    def test_reused_terminal_handoff_fails_without_stale_input(self) -> None:
        finished = _Probe()
        finished.result = True
        finished.tick(*self.frame(0))
        with self.assertRaises(ValueError):
            MontageExecutor(finished, max_wait_frames=0)
        opening = _Probe()
        opening.result = finished
        run = MontageExecutor(opening, max_wait_frames=0)
        with self.assertRaises(ValueError):
            run.tick(*self.frame(1))
        self.assertIs(run.outcome, MontageEnd.Error)
        self.assertIsNone(run.current)
        self.assertIsNone(self.controls.inputs[-1])
