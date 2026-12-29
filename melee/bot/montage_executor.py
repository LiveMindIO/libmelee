"""Optional, single-owner execution of an InputMontage chain."""

from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

from melee.bot.input_montage import Abort, InputMontage, MontageState

if TYPE_CHECKING:
    from melee.bot.character_state import CharacterState
    from melee.bot.simple_controls import SimpleControls
    from melee.gamestate import GameState


class MontageEnd(Enum):
    """Terminal outcomes other than the montage's own reason-bearing Abort."""

    Finished = "montage finished"
    Cancelled = "montage cancelled"
    WaitingTimeout = "montage start deadline expired"
    ActiveTimeout = "montage active frame limit reached"
    Error = "montage execution raised an exception"

    @property
    def reason(self) -> str:
        return self.value


class MontageExecutor:
    """Retain one chain, accepting only the first tick or cancel per advancing frame.

    Each node may wait through ``max_wait_frames`` unsuccessful start attempts.
    The next attempt must start; zero requires an immediate start. Skipped frames
    do not count. Each montage retains its own active ``frame_limit``.
    """

    def __init__(self, montage: InputMontage, *, max_wait_frames: int) -> None:
        if max_wait_frames < 0:
            raise ValueError("max_wait_frames must be nonnegative")
        self._max_wait_frames = max_wait_frames
        self._last_frame: int | None = None
        self._outcome: MontageEnd | Abort | None = None
        self._current: InputMontage | None = None
        self._retain(montage)

    @property
    def current(self) -> InputMontage | None:
        """Node to mirror to Strategy, including a waiting or deferred node."""
        return self._current

    @property
    def outcome(self) -> MontageEnd | Abort | None:
        """Stable terminal result, or None while the chain is live."""
        return self._outcome

    def _retain(self, montage: InputMontage) -> None:
        if montage.get_montage_state() not in (MontageState.Waiting, MontageState.Active):
            raise ValueError("cannot execute a terminal montage")
        self._current = montage
        self._waited = 0

    def _take_frame(self, frame: int) -> InputMontage | None:
        if self._last_frame is not None and frame <= self._last_frame:
            return None
        self._last_frame = frame
        return self._current

    def _finish(self, result: MontageEnd | Abort) -> MontageEnd | Abort:
        self._current = None
        self._outcome = result
        return result

    def tick(
        self,
        controls: SimpleControls,
        player_state: CharacterState,
        opponent_state: CharacterState,
        state: GameState,
    ) -> MontageEnd | Abort | None:
        """Advance at most one node. A successful node may leave input held."""
        node = self._take_frame(state.frame)
        if node is None:
            return self._outcome
        try:
            result = node.tick(controls, player_state, opponent_state, state)
            match result:
                case Abort():
                    return self._finish(result)
                case True:
                    return self._finish(MontageEnd.Finished)
                case False:
                    return self._finish(MontageEnd.ActiveTimeout)
                case InputMontage():
                    if result is not node:
                        self._retain(result)
                    elif node.get_montage_state() is MontageState.Waiting:
                        if self._waited >= self._max_wait_frames:
                            return self._finish(MontageEnd.WaitingTimeout)
                        self._waited += 1
            return None
        except Exception:
            self._finish(MontageEnd.Error)
            if node.get_montage_state() in (MontageState.Active, MontageState.Finished):
                controls.release_all()
            raise

    def cancel(
        self,
        controls: SimpleControls,
        player_state: CharacterState,
        opponent_state: CharacterState,
        state: GameState,
        *,
        follow_fallback: bool = True,
    ) -> MontageEnd | Abort | None:
        """Drop waiting work or cancel active input. Pass follow_fallback=False to switch to recovery."""
        node = self._take_frame(state.frame)
        if node is None:
            return self._outcome
        if node.get_montage_state() is MontageState.Active:
            try:
                fallback = node.cancel(controls, player_state, opponent_state, state)
                if follow_fallback and fallback is not None:
                    self._retain(fallback)
                    return None
            except Exception:
                self._finish(MontageEnd.Error)
                controls.release_all()
                raise
        return self._finish(MontageEnd.Cancelled)


__all__ = ["MontageEnd", "MontageExecutor"]
