"""Grounded wavedash input montage."""

from __future__ import annotations

from enum import Enum, auto
from typing import Final

from melee.bot.character_state import CharacterState
from melee.bot.input_montage import Abort, InputMontage
from melee.bot.simple_controls import SimpleControls
from melee.bot.stateful_input_montage import StatefulInputMontage
from melee.bot.techskill.common import (
    GROUND_MOVEMENT_ACTIONS,
    JUMP_SQUAT_FRAMES,
    SHINE_ACTIONS,
    WavedashDirection,
    apply_wavedash_input,
    clamp_wavedash_angle,
    is_interrupted,
    player,
    validate_button,
)
from melee.enums import Action, Button, Character
from melee.gamestate import GameState, PlayerState


class _WavedashPhase(Enum):
    JumpRequested = auto()
    AirDodgeRequested = auto()
    LandingLag = auto()


_WAVEDASH_START_ACTIONS: Final = GROUND_MOVEMENT_ACTIONS | {
    Action.SHIELD,
    Action.SHIELD_START,
    Action.SHIELD_RELEASE,
    Action.SHIELD_REFLECT,
}


def _can_request_jump(value: PlayerState) -> bool:
    if not value.on_ground:
        return False
    if value.action in _WAVEDASH_START_ACTIONS:
        return True
    if value.character not in (Character.FOX, Character.FALCO):
        return False
    # Startup 3 advances to loop before the next input check. The loop
    # restarts at public 1. See docs/hitbox-phases.md#reflector-jumps.
    return value.action is Action.DOWN_B_GROUND or (
        value.action is Action.DOWN_B_GROUND_START and value.action_frame == 3
    )


class WavedashMontage(StatefulInputMontage[_WavedashPhase]):
    """Jump, air dodge down-diagonally, and finish when grounded actionable.

    A held jump button needs a committed release before the next press.
    From grounded Fox or Falco Reflector, request after startup frame 3
    or in the loop. Preserve held B until squat; an earlier release can
    still end the loop before the jump.
    The air dodge is requested on the character's final jump-squat frame.
    Callers choose the air-dodge angle explicitly; 17.1 degrees is the shallow
    boundary. Boundary requests and one-ULP roundoff are clamped
    to a representable float strictly inside the accepted interval.
    """

    def __init__(
        self,
        direction: WavedashDirection,
        frame_limit: int = 40,
        cancel_montage: InputMontage | None = None,
        *,
        angle_degrees: float,
        jump_button: Button = Button.BUTTON_Y,
        dodge_button: Button = Button.BUTTON_L,
    ) -> None:
        super().__init__(
            frame_limit,
            _WavedashPhase.JumpRequested,
            cancel_montage,
            name="Wavedash",
        )
        safe_angle_degrees = clamp_wavedash_angle(angle_degrees)
        validate_button(jump_button, frozenset({Button.BUTTON_X, Button.BUTTON_Y}), "jump_button")
        validate_button(dodge_button, frozenset({Button.BUTTON_L, Button.BUTTON_R}), "dodge_button")
        self._direction = direction
        self._angle_degrees = safe_angle_degrees
        self._jump_button = jump_button
        self._dodge_button = dodge_button
        self._character: Character | None = None

    def can_start(
        self,
        controls: SimpleControls,
        player_state: CharacterState,
        opponent_state: CharacterState,
        state: GameState,
    ) -> bool:
        del controls, opponent_state, state
        player_state_value = player(player_state)
        if (
            player_state_value is None
            or player_state_value.character not in JUMP_SQUAT_FRAMES
            or player_state_value.off_stage
            or player_state_value.jumps_left <= 0
            or not _can_request_jump(player_state_value)
        ):
            return False
        self._character = player_state_value.character
        return True

    def stateful_should_abort(
        self,
        controls: SimpleControls,
        player_state: CharacterState,
        opponent_state: CharacterState,
        state: GameState,
        input_state: _WavedashPhase,
    ) -> Abort | None:
        del controls, opponent_state, state, input_state
        player_state_value = player(player_state)
        if player_state_value is None:
            return Abort("player state became unavailable")
        if player_state_value.character is not self._character:
            return Abort("player character changed")
        if player_state_value.off_stage:
            return Abort("player moved offstage")
        if is_interrupted(player_state, player_state_value, include_hitlag=True):
            return Abort("player was interrupted")
        return None

    def stateful_on_tick(
        self,
        controls: SimpleControls,
        player_state: CharacterState,
        opponent_state: CharacterState,
        state: GameState,
        input_state: _WavedashPhase,
    ) -> tuple[_WavedashPhase, InputMontage | bool | Abort]:
        del opponent_state, state
        player_state_value = player(player_state)
        if player_state_value is None or self._character is None:
            controls.release_all()
            return input_state, Abort("player state or captured character became unavailable")

        controls.release_all()
        match input_state, player_state_value.action:
            case _WavedashPhase.JumpRequested, Action.KNEE_BEND:
                jump_squat_frames = JUMP_SQUAT_FRAMES[self._character]
                if player_state_value.action_frame < jump_squat_frames:
                    return input_state, self
                if player_state_value.action_frame > jump_squat_frames:
                    return input_state, Abort("final jump-squat frame was missed")
                apply_wavedash_input(controls, self._direction, self._angle_degrees, self._dodge_button)
                return _WavedashPhase.AirDodgeRequested, self
            case _WavedashPhase.JumpRequested, action if _can_request_jump(player_state_value):
                if action in SHINE_ACTIONS and controls._button_was_held(Button.BUTTON_B):
                    controls.press_button(Button.BUTTON_B)
                if not controls._button_was_held(self._jump_button):
                    controls.press_button(self._jump_button)
                return input_state, self
            case _WavedashPhase.JumpRequested, _:
                return input_state, Abort("jump squat did not begin")
            case _WavedashPhase.AirDodgeRequested, Action.LANDING_SPECIAL if player_state_value.on_ground:
                return _WavedashPhase.LandingLag, self
            case _WavedashPhase.AirDodgeRequested, Action.AIRDODGE:
                return input_state, self
            case _WavedashPhase.AirDodgeRequested, _:
                return input_state, Abort("air dodge did not begin")
            case _WavedashPhase.LandingLag, Action.LANDING_SPECIAL if player_state_value.on_ground:
                return input_state, self
            case _WavedashPhase.LandingLag, action:
                if player_state_value.on_ground and action in GROUND_MOVEMENT_ACTIONS:
                    return input_state, True
                return input_state, Abort("landing lag ended outside actionable ground movement")


__all__ = ["WavedashDirection", "WavedashMontage"]
