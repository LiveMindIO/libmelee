"""Stage policy; returning None delegates a choice to the host."""

from typing import Protocol, runtime_checkable

from melee.bot.matchup_history import MatchupHistory
from melee.enums import Stage


@runtime_checkable
class BotStageSelection(Protocol):
    """Choose from the legal stages supplied on each call."""

    def ban_stage(self, history: MatchupHistory, remaining: tuple[Stage, ...], /) -> Stage | None:
        """Return one remaining stage to remove, or None to delegate this ban."""
        ...

    def choose_stage(self, history: MatchupHistory, remaining: tuple[Stage, ...], /) -> Stage | None:
        """Return one remaining stage to play, or None to let the host choose."""
        ...
