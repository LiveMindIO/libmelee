"""Stateful, composable in-game bot strategies."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar

from melee.bot.character_state import CharacterState
from melee.bot.input_montage import InputMontage
from melee.bot.simple_controls import SimpleControls
from melee.bot.simple_controls_v2 import SimpleControlsV2
from melee.controller import Controller
from melee.framedata import FrameData
from melee.gamestate import GameState
from melee.utils.listener import Listener, ListenerOrCallable, Listeners

A = TypeVar("A")


@dataclass(frozen=True)
class Continue:
    """Signal that the active strategy should receive the next game tick."""


@dataclass(frozen=True)
class Exit:
    """Signal that the active strategy has exited for ``reason``."""

    reason: str


class StrategyState:
    """Per-strategy state and listeners. Retire the instance after ``Exit``."""

    def __init__(self, name: str, description: str) -> None:
        self._name = name
        self._description = description
        self._active_montage: InputMontage | None = None
        self._exit_listeners: Listeners[[Exit], None] = Listeners()
        self._montage_changed_listeners: Listeners[[InputMontage | None, InputMontage | None], None] = Listeners()

    def get_name(self) -> str:
        """Return this strategy instance's display name."""
        return self._name

    def get_description(self) -> str:
        """Return this strategy instance's description."""
        return self._description

    def get_active_montage(self) -> InputMontage | None:
        """Return the input montage currently owned by this strategy, if any."""
        return self._active_montage

    def add_montage_changed_listener(
        self,
        listener: ListenerOrCallable[[InputMontage | None, InputMontage | None], None],
    ) -> Listener[[InputMontage | None, InputMontage | None], None]:
        """Register and return a montage-change listener."""
        return self._montage_changed_listeners.add(listener)

    def get_montage_changed_listeners(
        self,
    ) -> Listeners[[InputMontage | None, InputMontage | None], None]:
        """Return the montage-change listener collection."""
        return self._montage_changed_listeners

    def set_active_montage(self, montage: InputMontage | None) -> None:
        """Report a montage change. For attempt tracking, pass ``attempt.current`` after each tick or cancel."""
        previous = self._active_montage
        if previous is montage:
            return
        self._active_montage = montage
        for listener in self._montage_changed_listeners.get_all():
            listener(previous, montage)

    def add_exit_listener(self, listener: ListenerOrCallable[[Exit], None]) -> Listener[[Exit], None]:
        """Register and return a listener notified when this strategy exits."""
        return self._exit_listeners.add(listener)

    def get_exit_listeners(self) -> Listeners[[Exit], None]:
        """Return this strategy's exit-listener collection."""
        return self._exit_listeners

    def _notify(self, result: Continue | Exit) -> Continue | Exit:
        if isinstance(result, Exit):
            for listener in self._exit_listeners.get_all():
                listener(result)
        return result


class StrategyV2(StrategyState, ABC, Generic[A]):
    """Implement ``tick`` but call ``game_tick`` so exit listeners run."""

    def game_tick(self, controls: SimpleControlsV2, custom: A, /) -> Continue | Exit:
        """Run one frame. On Exit, the caller must clear or replace the strategy."""
        return self._notify(self.tick(controls, custom))

    @abstractmethod
    def tick(self, controls: SimpleControlsV2, custom: A, /) -> Continue | Exit:
        """Request actions and return Continue for another frame or Exit with a reason."""


class Strategy(StrategyState, ABC, Generic[A]):
    """V1 strategy. Call ``game_tick`` to run ``tick`` and notify exit listeners."""

    def game_tick(
        self,
        port: int,
        match_number: int,
        game_state: GameState,
        controller: Controller,
        simple_controls: SimpleControls,
        frame_data: FrameData,
        player_state: CharacterState,
        opponent_state: CharacterState,
        custom: A,
        /,
    ) -> Continue | Exit:
        """Run one frame and notify exit listeners when this strategy exits."""
        result = self.tick(
            port,
            match_number,
            game_state,
            controller,
            simple_controls,
            frame_data,
            player_state,
            opponent_state,
            custom,
        )
        return self._notify(result)

    @abstractmethod
    def tick(
        self,
        port: int,
        match_number: int,
        game_state: GameState,
        controller: Controller,
        simple_controls: SimpleControls,
        frame_data: FrameData,
        player_state: CharacterState,
        opponent_state: CharacterState,
        custom: A,
        /,
    ) -> Continue | Exit:
        """Implement one frame of strategy logic."""


__all__ = ["Continue", "Exit", "Strategy", "StrategyV2", "StrategyState"]
