"""Immutable opponent evidence supplied by an embedding runtime before stage select."""

from __future__ import annotations

from dataclasses import dataclass

from melee.enums import Character, Stage


@dataclass(frozen=True)
class StageBan:
    stage: Stage
    bot_id: str | None
    bot_name: str | None
    port: int
    fallback: bool = False


@dataclass(frozen=True)
class StageMatchup:
    round_id: str
    character: Character
    opponents: tuple[Character, ...]
    stage: Stage
    won: bool | None
    dnf: bool
    bans: tuple[StageBan, ...] = ()
    chooser_bot_id: str | None = None
    selected_stage: Stage | None = None


@dataclass(frozen=True)
class CharacterStageWinRate:
    character: Character
    stage: Stage
    wins: int
    losses: int
    dnfs: int

    @property
    def win_rate(self) -> float | None:
        decisive = self.wins + self.losses
        return self.wins / decisive if decisive else None


@dataclass(frozen=True)
class StageSelectionHistory:
    """Recent opponent matchups, lifetime rates, current picks and strikes.

    Crowd Control supplies matchups from the opponent's latest 20 completed
    rounds, oldest first. Win rates span all opponents and revisions and may
    lag recent results during refresh. DNF is never a loss. Rounds recorded
    before stage striking have no ban history.
    """

    opponent_bot_id: str
    opponent_bot_name: str
    player_character: Character
    opponent_character: Character
    matchups: tuple[StageMatchup, ...]
    win_rates: tuple[CharacterStageWinRate, ...]
    current_bans: tuple[StageBan, ...] = ()
