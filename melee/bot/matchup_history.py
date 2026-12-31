"""Immutable character and stage selection evidence supplied by the host."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import TypeAlias

from melee.enums import Character, Stage

_PORTS = range(1, 5)


def _check_port(port: int) -> None:
    if type(port) is not int or port not in _PORTS:
        raise ValueError("controller port must be an integer from 1 through 4")


def _check_team(team: int | None) -> None:
    if team is not None and (type(team) is not int or team < 0):
        raise ValueError("team must be a nonnegative integer or None")


@dataclass(frozen=True, slots=True)
class StageBan:
    """A strike attributed to a port. ``fallback`` means the host chose the ban."""

    stage: Stage
    port: int
    fallback: bool = False

    def __post_init__(self) -> None:
        _check_port(self.port)


@dataclass(frozen=True, slots=True)
class Winner:
    """The sole winning port, or one winning member and its recorded team ID."""

    port: int
    team: int | None = None

    def __post_init__(self) -> None:
        _check_port(self.port)
        _check_team(self.team)


@dataclass(frozen=True, slots=True)
class DNF:
    """The round did not finish."""


@dataclass(frozen=True, slots=True)
class Draw:
    """The round finished in a tie."""


Outcome: TypeAlias = Winner | DNF | Draw


@dataclass(frozen=True, slots=True)
class StageMatchup:
    """One past round. Look up the represented player with ``players[my_port]``.

    Ports 1–4 refer to that round, not the current match. Inactive slots
    are None. A known stage does not imply a known ``chooser_port``.
    """

    stage: Stage
    my_port: int
    players: Mapping[int, Character | None] = field(hash=False)
    outcome: Outcome
    chooser_port: int | None = None
    bans: tuple[StageBan, ...] = ()
    selected_stage: Stage | None = None
    my_team: int | None = None

    def __post_init__(self) -> None:
        players = dict(self.players)
        for port, character in players.items():
            _check_port(port)
            if character is not None and type(character) is not Character:
                raise ValueError("player slots must contain Character or None")
        if len(players) != len(_PORTS):
            raise ValueError("supply all four physical ports, including inactive slots")
        object.__setattr__(self, "players", MappingProxyType({p: players[p] for p in _PORTS}))
        object.__setattr__(self, "bans", tuple(self.bans))
        self._require_active(self.my_port)
        if self.chooser_port is not None:
            self._require_active(self.chooser_port)
        for ban in self.bans:
            self._require_active(ban.port)
        _check_team(self.my_team)
        if type(self.outcome) not in (Winner, DNF, Draw):
            raise ValueError("expected Winner, DNF or Draw")
        if isinstance(self.outcome, Winner):
            self._require_active(self.outcome.port)
            if self.my_team is not None and (
                self.outcome.team is None
                or (self.outcome.port == self.my_port and self.outcome.team != self.my_team)
            ):
                raise ValueError("winner conflicts with recorded team membership")

    def _require_active(self, port: int) -> None:
        _check_port(port)
        if self.players[port] is None:
            raise ValueError(f"port {port} was inactive")

    def perspective_win(self) -> bool | None:
        """Return None for DNF, draw or insufficient team evidence."""
        if not isinstance(self.outcome, Winner):
            return None
        if self.outcome.port == self.my_port:
            return True
        if self.outcome.team is None:
            return False
        if self.my_team is None:
            return None
        return self.my_team == self.outcome.team


@dataclass(frozen=True, slots=True)
class CharacterStageWinRate:
    """Outcome counts for one character on one stage."""

    character: Character
    stage: Stage
    wins: int
    losses: int
    dnfs: int
    draws: int = 0

    def __post_init__(self) -> None:
        for count in (self.wins, self.losses, self.dnfs, self.draws):
            if type(count) is not int or count < 0:
                raise ValueError("outcome counts must be nonnegative integers")

    @property
    def win_rate(self) -> float | None:
        """Return wins divided by decisive rounds, or None if there were none."""
        decisive = self.wins + self.losses
        return self.wins / decisive if decisive else None


@dataclass(frozen=True, slots=True)
class MatchupHistory:
    """One player's past rounds, host-supplied lifetime rates and current context.

    For stage callbacks, ``player_character`` is the caller's pick and
    ``opponent_port`` identifies the represented opponent in the current
    match. Current picks and bans can be absent during character selection.
    """

    player_character: Character | None = None
    opponent_character: Character | None = None
    matchups: tuple[StageMatchup, ...] = ()
    win_rates: tuple[CharacterStageWinRate, ...] = ()
    current_bans: tuple[StageBan, ...] = ()
    opponent_port: int | None = None

    def __post_init__(self) -> None:
        if self.opponent_port is not None:
            _check_port(self.opponent_port)
        object.__setattr__(self, "matchups", tuple(self.matchups))
        object.__setattr__(self, "win_rates", tuple(self.win_rates))
        object.__setattr__(self, "current_bans", tuple(self.current_bans))

    @classmethod
    def empty(cls) -> MatchupHistory:
        """Use when the host has no selection evidence or current picks."""
        return cls()

    def recent_rate(self, character: Character, stage: Stage) -> CharacterStageWinRate:
        """Count the supplied window only. Omit unresolved team results."""
        wins = losses = dnfs = draws = 0
        for row in self.matchups:
            if row.stage != stage or row.players[row.my_port] != character:
                continue
            if isinstance(row.outcome, DNF):
                dnfs += 1
            elif isinstance(row.outcome, Draw):
                draws += 1
            else:
                result = row.perspective_win()
                if result is True:
                    wins += 1
                elif result is False:
                    losses += 1
        return CharacterStageWinRate(character, stage, wins, losses, dnfs, draws)
