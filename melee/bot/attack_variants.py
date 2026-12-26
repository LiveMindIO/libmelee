"""Read-only move identities for choosing an input, independent of CSV coverage."""

from dataclasses import dataclass
from typing import Final

from melee.bot.character_state import (
    _AIR_ATTACKS,
    _CHARACTER_SPECIAL_ACTIONS,
    _GROUND_ATTACKS,
    AttackType,
    CharacterState,
    HorizontalStickReferenceAxis,
    StickReferenceAxis,
    _actions_for_attack_type,
    _relative_attack_type,
)
from melee.enums import Action, Character
from melee.gamestate import PlayerState


@dataclass(frozen=True, slots=True)
class AttackVariants:
    """Eligible input and candidate starts, not a forecast of execution or contact.

    ``family_actions`` includes recognition variants such as follow-ups and
    landings. Only ``start_actions`` are supported initial states from this
    snapshot. An eligible request can still have no reviewed start identity.
    ``horizontal_axis`` describes directional intent, not resulting facing.
    """

    character: Character
    attack_type: AttackType
    eligible: bool
    horizontal_axis: HorizontalStickReferenceAxis | None
    start_actions: frozenset[Action]
    family_actions: frozenset[Action]


# DESNOTE(Jacob Barber, 2026-12-26): A special slot includes later motion states.
# Use explicit ground/air entry pairs, never the first available CSV row.
# https://github.com/doldecomp/melee/tree/a983c0f9cd41d4a46001c493a1929891ac80f9ab/src/melee/ft/chara
_UP_B_STARTS: Final = {
    Character.LINK: (Action.LINK_SPECIAL_HI, Action.LINK_SPECIAL_AIR_HI),
    Character.YLINK: (Action.YLINK_SPECIAL_HI, Action.YLINK_SPECIAL_AIR_HI),
    Character.FOX: (Action.FOX_SPECIAL_HI_HOLD, Action.FOX_SPECIAL_HI_HOLD_AIR),
    Character.FALCO: (Action.FALCO_SPECIAL_HI_HOLD, Action.FALCO_SPECIAL_HI_HOLD_AIR),
    Character.MARTH: (Action.MARTH_SPECIAL_HI, Action.MARTH_SPECIAL_AIR_HI),
    Character.ROY: (Action.ROY_SPECIAL_HI, Action.ROY_SPECIAL_AIR_HI),
}


def _horizontal_axis(state: CharacterState, attack: AttackType) -> HorizontalStickReferenceAxis | None:
    if attack in {AttackType.LTILT, AttackType.LSMASH, AttackType.LSPECIAL}:
        return StickReferenceAxis.LEFT
    if attack in {AttackType.RTILT, AttackType.RSMASH, AttackType.RSPECIAL}:
        return StickReferenceAxis.RIGHT
    if attack in {AttackType.BAIR, AttackType.BTHROW}:
        return state.backward_axis()
    if attack in {
        AttackType.FTILT,
        AttackType.FSMASH,
        AttackType.FAIR,
        AttackType.DASH_ATTACK,
        AttackType.SIDE_B,
        AttackType.FTHROW,
    }:
        return state.forward_axis()
    return None


def _starts(player: PlayerState, move: AttackType, family: frozenset[Action]) -> frozenset[Action]:
    character = player.character
    if move is AttackType.UP_B and character in _UP_B_STARTS:
        ground, air = _UP_B_STARTS[character]
        return family & {ground if player.on_ground else air}
    if move is AttackType.JAB:
        return family & {Action(341) if character is Character.GAMEANDWATCH else Action.NEUTRAL_ATTACK_1}
    if move is AttackType.FTILT:
        return family & {Action.FTILT_MID}
    if move is AttackType.DASH_ATTACK and character is Character.KIRBY:
        return family & {Action(351)}
    if move is AttackType.FSMASH and Action.FSMASH_MID in family:
        return family & {Action.FSMASH_MID}
    if character is Character.NESS and move in {AttackType.USMASH, AttackType.DSMASH}:
        return family & {Action(342), Action(345)}
    if move in _AIR_ATTACKS:
        if character is Character.PEACH and player.action.value == 341:
            return frozenset(action for action in family if 344 <= action.value <= 348)
        if character is Character.GAMEANDWATCH and move in {AttackType.NAIR, AttackType.BAIR, AttackType.UAIR}:
            return family & {Action(347), Action(348), Action(349)}
        return frozenset(action for action in family if Action.NAIR.value <= action.value <= Action.DAIR.value)
    if move in _GROUND_ATTACKS or move is AttackType.DASH_ATTACK:
        return family
    return frozenset()


def resolve_attack_variants(state: CharacterState, attack_type: AttackType) -> AttackVariants:
    """Resolve reviewed opening variants without creating inputs or loading framedata."""
    player = state.player()
    character = player.character if player else Character.UNKNOWN_CHARACTER
    if player is None or character not in _CHARACTER_SPECIAL_ACTIONS:
        return AttackVariants(character, attack_type, False, None, frozenset(), frozenset())
    eligible = not player.is_in_hitlag and state.can_attack(attack_type)
    family = _actions_for_attack_type(character, attack_type)
    if character is Character.KIRBY and attack_type is AttackType.DASH_ATTACK:
        # DESNOTE(jbarber, 2026-12-26): Legacy recognition uses common 50.
        # Kirby starts on grounded 351 and carries the animation off a ledge on 352.
        # https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftKirby/ftkirbyattackdash.c#L24-L71
        family = frozenset({Action(351), Action(352)})
    starts = _starts(player, _relative_attack_type(attack_type), family) if eligible else frozenset()
    return AttackVariants(character, attack_type, eligible, _horizontal_axis(state, attack_type), starts, family)
