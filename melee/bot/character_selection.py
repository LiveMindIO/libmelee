"""Character policy; the host owns menu navigation."""

from typing import Protocol, runtime_checkable

from melee.bot.matchup_history import MatchupHistory
from melee.bot.protocol import CharacterSelection


@runtime_checkable
class BotCharacterSelection(Protocol):
    """Choose a fighter before play. The host handles menu inputs."""

    def select_character(
        self, port: int, match_number: int, history: MatchupHistory, /
    ) -> CharacterSelection:
        """Return a pick for this port even when the host supplies empty history."""
        ...
