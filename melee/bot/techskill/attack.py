"""Bounded, fresh-edge requests for one ordinary strike."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Final

from melee.bot.character_state import (
    AttackType,
    CharacterState,
    _actions_for_attack_type,
    _AERIAL_ATTACKS,
)
from melee.bot.input_montage import Abort, InputMontage
from melee.bot.simple_controls import AttackFrameData, Hold, SimpleControls
from melee.bot.stateful_input_montage import StatefulInputMontage
from melee.enums import Action, Character
from melee.gamestate import GameState, PlayerState

_TILTS: Final = frozenset({AttackType.FTILT, AttackType.LTILT, AttackType.RTILT})
_NORMALS: Final = _TILTS | _AERIAL_ATTACKS | {
    AttackType.JAB, AttackType.UTILT, AttackType.DTILT, AttackType.DASH_ATTACK,
}
_MARIO_STARTS: Final = {
    AttackType.NEUTRAL_B: (Action.MARIO_SPECIAL_N, Action.MARIO_SPECIAL_AIR_N),
    AttackType.SIDE_B: (Action.MARIO_SPECIAL_S, Action.MARIO_SPECIAL_AIR_S),
    AttackType.UP_B: (Action.MARIO_SPECIAL_HI, Action.MARIO_SPECIAL_AIR_HI),
}
_LANDINGS: Final = frozenset({
    Action.NAIR_LANDING, Action.FAIR_LANDING, Action.BAIR_LANDING,
    Action.UAIR_LANDING, Action.DAIR_LANDING,
})


def _startup_actions(player: PlayerState, move: AttackType) -> frozenset[Action]:
    # DESNOTE(jbarber, 2026-12-26): V1 action families include jab continuations
    # and landing lag. Neither proves a new input started the requested strike.
    # https://git.jacoby6000.com/LiveMindIO/libmelee/issues/68
    if move in _MARIO_STARTS:
        ground, air = _MARIO_STARTS[move]
        return frozenset({ground if player.on_ground else air})
    if move is AttackType.JAB:
        first = Action(341) if player.character is Character.GAMEANDWATCH else Action.NEUTRAL_ATTACK_1
        return frozenset({first})
    if move in _TILTS:
        return frozenset({Action.FTILT_MID})
    actions = _actions_for_attack_type(player.character, move)
    if player.character is Character.GAMEANDWATCH and move in _AERIAL_ATTACKS:
        actions = actions - {Action(350), Action(351), Action(352)}
    return actions - _LANDINGS


@dataclass(frozen=True)
class _Attempt:
    port: int
    character: Character
    stock: int
    on_ground: bool
    starts: frozenset[Action]
    last_frame: int
    requested: bool = False
    pressed: bool = False
    observed: AttackFrameData | None = None


class AttackMontage(StatefulInputMontage[_Attempt | None]):
    """Request one jab opener, tilt, dash attack or standard aerial.

    Kirby's dash attack is unsupported and waits without input.
    Also supports Mario's neutral, side and up specials (ground or air).
    Other characters cannot start these special requests. Other move types
    raise ValueError; use SmashAttackMontage, the fighter's charge montage,
    or a sequence such as SwordDanceMontage instead.

    Check can_start before assigning ownership. Waiting consumes no budget.
    Tick once per game frame with the current port leader and its controls.
    A held input gets a release packet; retries alternate press and release.
    Only a later matching action confirms startup, never contact or damage.
    A listener's explicit EARLY_COMPLETION bypasses observation; check
    get_framedata() for startup evidence when using that override.
    """

    def __init__(self, attack_type: AttackType, frame_limit: int = 12) -> None:
        if attack_type not in _NORMALS and attack_type not in _MARIO_STARTS:
            raise ValueError("unsupported ordinary attack; use the move's specialized controls or montage")
        super().__init__(frame_limit, None, name=attack_type.name.replace("_", " ").title())
        self._attack_type = attack_type

    def get_framedata(self) -> AttackFrameData | None:
        """Return only observed startup metadata, never the requested action."""
        return self._input_state.observed if self._input_state is not None else None

    def can_start(
        self, controls: SimpleControls, player_state: CharacterState, opponent_state: CharacterState, state: GameState,
    ) -> bool:
        del opponent_state
        player = player_state.player()
        if player is None or player.character in {Character.UNKNOWN_CHARACTER, Character.NANA}:
            return False
        # DESNOTE(Jacob Barber, 2026-12-26): Kirby enters 351, not the V1
        # dash family (50). Decline before committing an unverifiable input.
        # https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftKirby/ftkirbyattackdash.c#L24-L42
        if player.character is Character.KIRBY and self._attack_type is AttackType.DASH_ATTACK:
            return False
        return (
            (self._attack_type in _NORMALS or player.character is Character.MARIO)
            and controls._owns_player(player_state, state)
            and player_state.can_attack(self._attack_type)
        )

    def stateful_should_abort(
        self, controls: SimpleControls, player_state: CharacterState, opponent_state: CharacterState,
        state: GameState, input_state: _Attempt | None,
    ) -> Abort | None:
        player = player_state.player()
        if input_state is None and not self.can_start(controls, player_state, opponent_state, state):
            return Abort("attack no longer eligible after handoff")
        if player is None or not controls._owns_player(player_state, state):
            return Abort("attack lost its controlled player")
        if input_state is not None:
            if input_state.port != player_state.port or player.character is not input_state.character:
                return Abort("attack port or character changed")
            if input_state.stock != player.stock:
                return Abort("attack stock changed")
            if state.frame < input_state.last_frame:
                return Abort("attack frame moved backwards")
            if self._attack_type in _NORMALS and player.on_ground != input_state.on_ground:
                return Abort("attack lost its ground or air state")
        return None

    def stateful_on_tick(
        self, controls: SimpleControls, player_state: CharacterState, opponent_state: CharacterState,
        state: GameState, input_state: _Attempt | None,
    ) -> tuple[_Attempt | None, InputMontage | bool | Abort]:
        del opponent_state
        player = player_state.player()
        if player is None:
            return input_state, Abort("attack lost its controlled player")
        move = self._attack_type
        match input_state:
            case None:
                input_state = _Attempt(
                    port=player_state.port,
                    character=player.character,
                    stock=player.stock,
                    on_ground=player.on_ground,
                    starts=_startup_actions(player, move),
                    last_frame=state.frame,
                )
            case _Attempt(last_frame=frame) if frame == state.frame:
                return input_state, self
            case _Attempt(requested=True) if isinstance(player.action, Action) and player.action in input_state.starts:
                if move in {AttackType.LTILT, AttackType.RTILT} and player.facing_right() != (move is AttackType.RTILT):
                    return input_state, Abort("tilt started in the wrong direction")
                controls.release_all()
                observed = AttackFrameData(
                    character=player.character, action=player.action, frame_data=player_state.frame_data,
                )
                return replace(input_state, observed=observed, pressed=False), True

        if player.on_ground != input_state.on_ground or not player_state.can_attack(move):
            return input_state, Abort("attack interrupted before startup")
        if input_state.pressed or controls._attack_edge_held(player, move):
            controls.release_all()
            return replace(input_state, last_frame=state.frame, pressed=False), self

        result = controls.attack(move)
        # DESNOTE(jbarber, 2026-12-26): V1 marks even Mario's fireball as
        # charging. The allowlist above owns move eligibility; a token only
        # acknowledges input. Never use its action or a release as evidence.
        if not isinstance(result, Hold):
            return input_state, Abort("ordinary attack input was not accepted")
        return replace(input_state, last_frame=state.frame, requested=True, pressed=True), self


__all__ = ["AttackMontage"]
