"""The policy chooses tactics. The host owns input execution."""

from typing import Protocol, TypeVar, runtime_checkable

from melee.bot.simple_controls_v2 import SimpleControlsV2

A = TypeVar("A", contravariant=True)


@runtime_checkable
class BotGameplay(Protocol[A]):
    def game_tick(self, controls: SimpleControlsV2, custom: A, /) -> None: ...
