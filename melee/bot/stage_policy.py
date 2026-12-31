"""Stage policy; returning None delegates a choice to the host."""

from typing import Protocol, runtime_checkable

from melee.bot.matchup_history import MatchupHistory
from melee.enums import Stage


@runtime_checkable
class BotStageSelection(Protocol):
    def ban_stage(self, history: MatchupHistory, remaining: tuple[Stage, ...], /) -> Stage | None: ...
    def choose_stage(self, history: MatchupHistory, remaining: tuple[Stage, ...], /) -> Stage | None: ...
