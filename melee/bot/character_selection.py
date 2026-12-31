"""Character policy; the host owns menu navigation."""

from typing import Protocol, runtime_checkable

from melee.bot.matchup_history import MatchupHistory
from melee.bot.protocol import CharacterSelection


@runtime_checkable
class BotCharacterSelection(Protocol):
    def select_character(
        self, port: int, match_number: int, history: MatchupHistory, /
    ) -> CharacterSelection: ...
