"""Bounded, target-specific evidence for one direct attack. No collision oracle."""

from dataclasses import dataclass, replace
from enum import Enum
from math import isfinite

from melee.bot.attack_variants import resolve_attack_variants
from melee.bot.character_state import (
    _GRABBED_VICTIM_ACTIONS,
    _GROUND_NORMAL_ACTIONS,
    _YOSHI_SHIELD_IDS,
    AttackType,
    CharacterState,
)
from melee.enums import Action, Character, Menu
from melee.gamestate import PlayerState


class ContactOutcome(Enum):
    PENDING = "pending"
    PROBABLE_HIT = "probable_hit"
    PROBABLE_SHIELD = "probable_shield"
    PROBABLE_MISS = "probable_miss"
    INTERRUPTED = "interrupted"
    POSSIBLE_TRADE = "possible_trade"
    AMBIGUOUS = "ambiguous"
    INVALIDATED = "invalidated"


@dataclass(frozen=True, slots=True)
class ContactEvidence:
    """Latest event, not a new hit each time the result is read."""

    game_frame: int
    action_frame: int
    attacker_damage: float
    target_damage: float
    paired_hitlag_onset: bool
    attacker_defender: bool
    attacker_hit_by_port: int | None
    target_defender: bool
    target_hit_by_port: int | None
    shield_stun: bool
    powershield: bool
    competing_source: bool


@dataclass(frozen=True, slots=True)
class ContactResult:
    """Single request identified by match, ports, fighters, move and request tick."""

    match_id: int | str
    attacker_port: int
    target_port: int
    attacker_character: Character
    target_character: Character
    attack_type: AttackType
    request_frame: int
    action: Action | None = None
    outcome: ContactOutcome = ContactOutcome.PENDING
    hit_count: int = 0
    evidence: ContactEvidence | None = None
    finished: bool = False
    reason: str = ""


@dataclass(frozen=True, slots=True)
class _Fighter:
    character: Character
    stock: int
    action: Action
    action_frame: int
    on_ground: bool
    percent: float
    hitlag: bool
    defender: bool
    last_hit_by_port: int | None
    shield_stun: bool
    powershield: bool
    invulnerable: bool

    @property
    def guarding(self) -> bool:
        return Action.SHIELD_START.value <= self.action.value <= Action.SHIELD_REFLECT.value or (
            self.character is Character.YOSHI and self.action.value in _YOSHI_SHIELD_IDS
        )

    @property
    def disrupted(self) -> bool:
        return (
            self.action in _GRABBED_VICTIM_ACTIONS
            or self.action is Action.DAMAGE_GROUND
            or Action.DAMAGE_HIGH_1.value <= self.action.value <= Action.DAMAGE_FLY_ROLL.value
        )

    @classmethod
    def read(cls, player: PlayerState | None) -> "_Fighter | None":
        if (
            player is None
            or player.stock <= 0
            or player.character is Character.UNKNOWN_CHARACTER
            or not isinstance(player.action, Action)
            or player.action.value <= Action.ON_HALO_WAIT.value
            or player.action in {Action.ENTRY, Action.ENTRY_START, Action.ENTRY_END}
            or not isfinite(player.percent)
            or player.is_in_hitlag is None
            or (not player.is_in_hitlag and (player.hitlag_left > 0 or player.is_defender_in_hitlag))
        ):
            return None
        return cls(
            player.character,
            int(player.stock),
            player.action,
            int(player.action_frame),
            bool(player.on_ground),
            float(player.percent),
            bool(player.is_in_hitlag),
            bool(player.is_defender_in_hitlag),
            player.last_hit_by_port,
            player.action is Action.SHIELD_STUN or (player.character is Character.YOSHI and player.action.value == 344),
            bool(player.is_powershield),
            bool(player.invulnerable),
        )


@dataclass(frozen=True, slots=True)
class _Tick:
    frame: int
    attacker: _Fighter
    target: _Fighter
    competing_source: bool

    @classmethod
    def read(cls, state: CharacterState, target_port: int) -> "_Tick | None":
        game = state.game_state
        if (
            game.menu_state not in {Menu.IN_GAME, Menu.SUDDEN_DEATH}
            or game.match_pause.match_over
            or game.match_pause.match_end_pending
            or state.player() is not game.players.get(state.port)
        ):
            return None
        attacker = _Fighter.read(state.player())
        target = _Fighter.read(game.players.get(target_port))
        if attacker is None or target is None:
            return None
        # DESNOTE(Jacob Barber, 2026-12-26): DK holds guard at -1 before shield
        # stun starts at public frame 1 (test_game_2.slp, ticks 1098-1099).
        # Only the attacker's animation measures this opener.
        if attacker.action_frame < 1 or (target.action_frame < 1 and not target.guarding):
            return None
        competing = (
            len(game.players) != 2 or bool(game.projectiles) or any(p.nana is not None for p in game.players.values())
        )
        return cls(int(game.frame), attacker, target, competing)

    def event_since(self, previous: "_Tick", attacker_port: int) -> ContactEvidence | None:
        attacker_damage = self.attacker.percent - previous.attacker.percent
        target_damage = self.target.percent - previous.target.percent
        attacker_onset = self.attacker.hitlag and not previous.attacker.hitlag
        target_onset = self.target.hitlag and not previous.target.hitlag
        new_target_source = (
            self.target.last_hit_by_port is not None
            and self.target.last_hit_by_port != previous.target.last_hit_by_port
        )
        new_attacker_source = (
            self.attacker.last_hit_by_port is not None
            and self.attacker.last_hit_by_port != previous.attacker.last_hit_by_port
        )
        if not (
            attacker_onset
            or target_onset
            or target_damage
            or attacker_damage
            or (self.attacker.defender and not previous.attacker.defender)
            or (self.target.defender and not previous.target.defender)
            or (self.target.shield_stun and not previous.target.shield_stun)
            or new_target_source
            or new_attacker_source
            or self.attacker.disrupted
            or (self.target.disrupted and not previous.target.disrupted)
        ):
            return None
        return ContactEvidence(
            self.frame,
            self.attacker.action_frame,
            attacker_damage,
            target_damage,
            attacker_onset and target_onset,
            self.attacker.defender,
            self.attacker.last_hit_by_port,
            self.target.defender,
            self.target.last_hit_by_port,
            self.target.shield_stun,
            self.target.powershield,
            self.competing_source
            or previous.competing_source
            or (new_target_source and self.target.last_hit_by_port != attacker_port)
            or (new_attacker_source and not self.attacker.defender),
        )


class ContactTracker:
    """Seed before one input request; observe every subsequent game tick.

    Only a fresh, paired hitlag edge during the requested opening animation
    can support direct contact. Track until the opener ends or evidence becomes
    unreliable. The caller supplies the attempt budget, not an animation timer.
    Discard a finished tracker; its last result is for that tick only.
    """

    def __init__(
        self,
        state: CharacterState,
        attack_type: AttackType,
        *,
        match_id: int | str,
        target_port: int,
        max_ticks: int,
    ) -> None:
        if max_ticks < 1:
            raise ValueError("max_ticks must be positive")
        if state.port == target_port or state.port not in range(1, 5) or target_port not in range(1, 5):
            raise ValueError("contact requires distinct ports from 1 through 4")
        self._previous = _Tick.read(state, target_port)
        attacker = state.player()
        target = state.game_state.players.get(target_port)
        self._result = ContactResult(
            match_id,
            state.port,
            target_port,
            attacker.character if attacker else Character.UNKNOWN_CHARACTER,
            target.character if target else Character.UNKNOWN_CHARACTER,
            attack_type,
            int(state.game_state.frame),
        )
        self._deadline = self._result.request_frame + max_ticks
        self._starts = resolve_attack_variants(state, attack_type).start_actions
        if self._previous is None:
            self._stop(ContactOutcome.INVALIDATED, "incomplete baseline")
        elif not self._starts:
            self._stop(ContactOutcome.AMBIGUOUS, "ineligible or unresolved opener")

    @property
    def result(self) -> ContactResult:
        return self._result

    def _stop(self, outcome: ContactOutcome, reason: str, evidence: ContactEvidence | None = None) -> ContactResult:
        self._result = replace(
            self._result,
            outcome=outcome,
            reason=reason,
            evidence=evidence,
            finished=True,
            hit_count=0 if outcome is ContactOutcome.INVALIDATED else self._result.hit_count,
        )
        return self._result

    def observe(self, state: CharacterState, *, match_id: int | str, target_port: int) -> ContactResult:
        """Return a snapshot of the attempt. Replaying an identical tick is idempotent."""
        result = self._result
        if (match_id, state.port, target_port) != (result.match_id, result.attacker_port, result.target_port):
            return self._stop(ContactOutcome.INVALIDATED, "match or port changed")
        previous = self._previous
        current = _Tick.read(state, target_port)
        if previous is None or current is None:
            return self._stop(ContactOutcome.INVALIDATED, "missing or inactive fighter telemetry")
        if current == previous:
            return result
        if result.finished:
            return self._stop(ContactOutcome.INVALIDATED, "attempt already finished")
        for old, new in ((previous.attacker, current.attacker), (previous.target, current.target)):
            if old.character is not new.character or old.stock != new.stock:
                return self._stop(ContactOutcome.INVALIDATED, "character or stock changed")
        self._previous = current
        if current.frame != previous.frame + 1:
            return self._stop(ContactOutcome.AMBIGUOUS, "non-contiguous observations")
        if current.frame > self._deadline:
            return self._stop(ContactOutcome.AMBIGUOUS, "observation budget elapsed")

        actor = current.attacker
        if result.attack_type is AttackType.DASH_ATTACK and actor.action in self._starts and not actor.on_ground:
            return self._stop(ContactOutcome.AMBIGUOUS, "airborne dash attack observation")
        if result.action is None and actor.action in self._starts:
            self._result = replace(result, action=actor.action)
        elif result.action is actor.action and actor.action_frame < previous.attacker.action_frame:
            return self._stop(ContactOutcome.AMBIGUOUS, "animation restarted")
        event = current.event_since(previous, result.attacker_port)
        if event is not None:
            return self._classify(current, event)
        if self._result.action is None:
            if actor.action is not previous.attacker.action:
                return self._stop(ContactOutcome.AMBIGUOUS, "unexpected action before startup")
        elif actor.action is not self._result.action:
            if actor.action not in _GROUND_NORMAL_ACTIONS and actor.action is not Action.FALLING:
                return self._stop(ContactOutcome.AMBIGUOUS, "unresolved action transition")
            if result.outcome is ContactOutcome.PENDING:
                return self._stop(ContactOutcome.PROBABLE_MISS, "opener ended without contact evidence")
            self._result = replace(result, finished=True)
        return self._result

    def _classify(self, tick: _Tick, event: ContactEvidence) -> ContactResult:
        actor = tick.attacker
        result = self._result
        if actor.defender or actor.disrupted:
            if (
                result.action is not None
                and event.attacker_damage > 0
                and event.target_damage > 0
                and event.paired_hitlag_onset
                and actor.defender
                and event.target_defender
                and event.attacker_hit_by_port == result.target_port
                and event.target_hit_by_port == result.attacker_port
                and not event.competing_source
            ):
                return self._stop(ContactOutcome.POSSIBLE_TRADE, "simultaneous reciprocal damage", event)
            return self._stop(ContactOutcome.INTERRUPTED, "attacker took a hit or was grabbed", event)
        if actor.action is not result.action or not event.paired_hitlag_onset or event.attacker_damage:
            return self._stop(ContactOutcome.AMBIGUOUS, "unpaired or unrelated event", event)
        if event.competing_source:
            return self._stop(
                ContactOutcome.AMBIGUOUS, "conflicting hit source, additional port, follower or item", event
            )
        if (
            (event.shield_stun or event.powershield)
            and tick.target.guarding
            and not event.target_defender
            and event.target_damage == 0
        ):
            self._result = replace(result, outcome=ContactOutcome.PROBABLE_SHIELD, evidence=event)
        elif (
            event.target_damage > 0
            and event.target_defender
            and event.target_hit_by_port == result.attacker_port
            and not event.shield_stun
            and not event.powershield
            and not tick.target.guarding
            and not tick.target.invulnerable
        ):
            self._result = replace(
                result, outcome=ContactOutcome.PROBABLE_HIT, evidence=event, hit_count=result.hit_count + 1
            )
        else:
            return self._stop(ContactOutcome.AMBIGUOUS, "incomplete or contradictory target evidence", event)
        return self._result
