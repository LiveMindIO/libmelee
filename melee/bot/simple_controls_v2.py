"""Authors choose actions and advance their own techniques. The host commits inputs."""

from __future__ import annotations

from typing import Literal

from melee.bot.character_state import AttackType, CharacterState, GroundDodgeStickReferenceAxis, StickReferenceAxis
from melee.bot.input_montage import Abort, InputMontage, MontageState
from melee.bot.montage_executor import MontageEnd, MontageExecutor
from melee.bot.simple_controls import LedgeRecoveryOption, SimpleControls
from melee.bot.techskill.attack import AttackMontage
from melee.bot.techskill.smash_attack import SmashAttackMontage
from melee.enums import Character

OrdinaryAttack = Literal[
    AttackType.JAB, AttackType.FTILT, AttackType.LTILT, AttackType.RTILT, AttackType.UTILT, AttackType.DTILT,
    AttackType.DASH_ATTACK, AttackType.NAIR, AttackType.FAIR, AttackType.BAIR, AttackType.UAIR, AttackType.DAIR,
    AttackType.NEUTRAL_B, AttackType.SIDE_B, AttackType.UP_B,
]

__all__ = ["Attempt", "AttackAttempt", "SmashAttempt", "SimpleControlsV2", "OrdinaryAttack"]


class Attempt:
    """One author-owned technique. Zero wait permits an immediate fallback."""

    def __init__(self, technique: InputMontage, *, max_wait_frames: int = 0) -> None:
        self._executor = MontageExecutor(technique, max_wait_frames=max_wait_frames)
        self._owner: tuple[int, int] | None = None

    @property
    def current(self) -> InputMontage | None:
        return self._executor.current

    @property
    def outcome(self) -> MontageEnd | Abort | None:
        return self._executor.outcome


class AttackAttempt(Attempt):
    """Jab, tilt, dash attack, aerial, or Mario's neutral, side or up special."""

    def __init__(self, move: OrdinaryAttack, frame_limit: int = 12, *, max_wait_frames: int = 0) -> None:
        super().__init__(AttackMontage(move, frame_limit), max_wait_frames=max_wait_frames)


class SmashAttempt(Attempt):
    def __init__(self, axis: StickReferenceAxis, max_charge_frames: int = 60, *, max_wait_frames: int = 0) -> None:
        self._smash = SmashAttackMontage(axis, max_charge_frames)
        super().__init__(self._smash, max_wait_frames=max_wait_frames)

    def release_charge(self) -> None:
        self._smash.release_charge()

    def current_power(self) -> float:
        return self._smash.current_power()


class SimpleControlsV2:
    """Frame-local actions. Calls compose in order; no implicit tick or retry."""

    def __init__(self, controls: SimpleControls, opponent: CharacterState, match_number: int) -> None:
        self.player = controls.character_state
        self.opponent = opponent
        self.match_number = match_number
        self._controls = controls
        self._started = False

    def _inputs(self, *, continuing: bool = False) -> SimpleControls:
        if not self._started:
            # Active techniques can intentionally carry held inputs across frames.
            if not continuing:
                self._controls.release_all()
            self._started = True
        return self._controls

    def finish_frame(self) -> None:
        """Host cleanup only. An idle policy must not hold the previous action."""
        if not self._started:
            self._controls.release_all()

    def _advance(self, attempt: Attempt, *, cancel: bool, follow_fallback: bool) -> MontageEnd | Abort | None:
        owner = self.match_number, self.player.port
        if attempt._owner is not None and attempt._owner != owner:
            raise ValueError("attempt belongs to another match or port")
        player = self.player.player()
        if player is None or player.character is Character.NANA:
            raise ValueError("attempts require the port leader")
        attempt._owner = owner
        node = attempt.current
        if node is None:
            return attempt.outcome
        controls = self._inputs(continuing=node.get_montage_state() is MontageState.Active)
        args = controls, self.player, self.opponent, self.player.game_state
        if cancel:
            return attempt._executor.cancel(*args, follow_fallback=follow_fallback)
        return attempt._executor.tick(*args)

    def tick(self, attempt: Attempt) -> MontageEnd | Abort | None:
        """Advance once. None means still live. Finished does not imply contact."""
        return self._advance(attempt, cancel=False, follow_fallback=False)

    def cancel(self, attempt: Attempt, *, follow_fallback: bool = True) -> MontageEnd | Abort | None:
        return self._advance(attempt, cancel=True, follow_fallback=follow_fallback)

    def move_toward(self, x: float, *, strength: float = 1.0) -> None:
        """Request horizontal movement or aerial drift toward a world position."""
        delta = x - self.player.position_x
        axis = StickReferenceAxis.LEFT if delta < 0 else StickReferenceAxis.RIGHT
        self._inputs().tilt_stick(axis, 0, magnitude=strength if delta else 0)

    def jump(self) -> bool:
        return self._inputs().jump()

    def try_attack(self, move: AttackType) -> bool:
        """Request one frame, including specials, grabs and throws. No retry."""
        return self._inputs().try_attack(move)

    def shield(self, strength: float = 1.0) -> bool:
        return self._inputs().shield(strength)

    def dodge(self, direction: GroundDodgeStickReferenceAxis = StickReferenceAxis.DOWN) -> bool:
        return self._inputs().dodge(direction)

    def air_dodge(self, direction: StickReferenceAxis, angle_degrees: float = 0.0, magnitude: float = 1.0) -> bool:
        return self._inputs().air_dodge(direction, angle_degrees, magnitude=magnitude)

    def platform_drop(self) -> bool:
        return self._inputs().platform_drop()

    def ledge_recovery(self, option: LedgeRecoveryOption) -> bool:
        return self._inputs().ledge_recovery(option)

    def taunt(self) -> bool:
        return self._inputs().taunt()
