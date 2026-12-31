from dataclasses import FrozenInstanceError, fields, replace
from itertools import combinations
from typing import cast
from unittest import TestCase

from melee.bot.matchup_history import (
    DNF,
    CharacterStageWinRate,
    Draw,
    MatchupHistory,
    Outcome,
    StageBan,
    StageMatchup,
    Winner,
)
from melee.enums import Character, Stage

STAGE = Stage.BATTLEFIELD
SPARSE = StageMatchup(
    STAGE, 4, {1: Character.FOX, 2: None, 3: None, 4: Character.MARTH}, Winner(4)
)


class TestMatchupHistory(TestCase):
    def test_empty_before_character_selection(self) -> None:
        history = MatchupHistory.empty()
        self.assertEqual(history, MatchupHistory())
        self.assertIsNone(history.player_character)
        self.assertIsNone(history.opponent_port)
        self.assertIsNone(history.recent_rate(Character.MARTH, STAGE).win_rate)

    def test_generic_fields(self) -> None:
        forbidden = {
            "bot_id", "bot_name", "opponent_bot_id", "opponent_bot_name",
            "chooser_bot_id", "round_id", "won", "dnf", "opponents",
        }
        for record in (StageBan, StageMatchup, MatchupHistory, CharacterStageWinRate, Winner, DNF, Draw):
            with self.subTest(record=record):
                self.assertTrue(forbidden.isdisjoint(f.name for f in fields(record)))
        self.assertNotIn("character", {f.name for f in fields(StageMatchup)})

    def test_every_active_port_subset_and_singles_perspective(self) -> None:
        ports = range(1, 5)
        for size in ports:
            for active in combinations(ports, size):
                players = {p: Character.FOX if p in active else None for p in ports}
                for port in active:
                    for winner in active:
                        with self.subTest(active=active, port=port, winner=winner):
                            row = StageMatchup(STAGE, port, players, Winner(winner))
                            self.assertEqual(row.players, players)
                            self.assertIsNone(row.chooser_port)
                            self.assertIs(row.perspective_win(), winner == port)

    def test_immutable_snapshot_and_current_bans(self) -> None:
        players = dict(SPARSE.players)
        ban = StageBan(Stage.FINAL_DESTINATION, 4, True)
        bans = [ban]
        row = replace(SPARSE, players=players, chooser_port=1, bans=cast(tuple[StageBan, ...], bans))
        rows = [row]
        history = MatchupHistory(
            matchups=cast(tuple[StageMatchup, ...], rows),
            current_bans=cast(tuple[StageBan, ...], bans),
        )
        players.clear()
        rows.clear()
        bans.clear()
        self.assertEqual(history.matchups, (row,))
        self.assertEqual(row.players[4], Character.MARTH)
        self.assertEqual(row.chooser_port, 1)
        self.assertEqual(row.bans, (ban,))
        self.assertEqual(history.current_bans, (ban,))
        with self.assertRaises(TypeError):
            cast(dict[int, Character | None], row.players)[1] = None
        with self.assertRaises(FrozenInstanceError):
            setattr(ban, "port", 1)
        with self.assertRaises(FrozenInstanceError):
            setattr(history, "matchups", ())

    def test_invalid_ports(self) -> None:
        for port in (-1, 0, 5, True, cast(int, 1.0)):
            with self.subTest(port=port):
                with self.assertRaises(ValueError):
                    Winner(port)
                with self.assertRaises(ValueError):
                    StageBan(STAGE, port)
                with self.assertRaises(ValueError):
                    MatchupHistory(opponent_port=port)
                with self.assertRaises(ValueError):
                    replace(SPARSE, my_port=port)
                with self.assertRaises(ValueError):
                    replace(SPARSE, chooser_port=port)
                with self.assertRaises(ValueError):
                    replace(SPARSE, players={port: Character.FOX, 2: None, 3: None, 4: Character.MARTH})

    def test_missing_or_inactive_slots(self) -> None:
        with self.assertRaises(ValueError):
            replace(SPARSE, players={1: Character.FOX, 4: Character.MARTH})
        with self.assertRaises(ValueError):
            replace(SPARSE, players={**SPARSE.players, 2: cast(Character, "fox")})
        with self.assertRaises(ValueError):
            replace(SPARSE, my_port=2)
        with self.assertRaises(ValueError):
            replace(SPARSE, chooser_port=3)
        with self.assertRaises(ValueError):
            replace(SPARSE, outcome=Winner(2))
        with self.assertRaises(ValueError):
            replace(SPARSE, bans=(StageBan(STAGE, 3),))

    def test_invalid_outcome_and_team(self) -> None:
        with self.assertRaises(ValueError):
            replace(SPARSE, outcome=cast(Outcome, True))
        for team in (-1, False):
            with self.subTest(team=team):
                with self.assertRaises(ValueError):
                    Winner(1, team)
                with self.assertRaises(ValueError):
                    replace(SPARSE, my_team=team, outcome=Draw())
        with self.assertRaises(ValueError):
            replace(SPARSE, my_team=0, outcome=Winner(4, 1))
        with self.assertRaises(ValueError):
            replace(SPARSE, my_team=0, outcome=Winner(1))

    def test_team_perspective(self) -> None:
        row = replace(SPARSE, players={**SPARSE.players, 3: Character.PEACH}, outcome=Winner(3, 0))
        self.assertIsNone(row.perspective_win())
        self.assertIs(replace(row, my_team=0).perspective_win(), True)
        self.assertIs(replace(row, my_team=1).perspective_win(), False)
        self.assertIs(replace(row, my_port=3).perspective_win(), True)

    def test_recent_counts_use_historical_port_and_preserve_lifetime_rates(self) -> None:
        lifetime = CharacterStageWinRate(Character.MARTH, STAGE, 90, 10, 3)
        team = replace(SPARSE, players={**SPARSE.players, 2: Character.PEACH}, outcome=Winner(2, 0))
        history = MatchupHistory(
            opponent_port=1,
            matchups=(
                SPARSE, replace(SPARSE, outcome=Winner(1)), team,
                replace(team, my_team=0), replace(team, my_team=1),
                replace(SPARSE, outcome=Draw()), replace(SPARSE, outcome=DNF()),
                replace(SPARSE, my_port=1), replace(SPARSE, stage=Stage.FINAL_DESTINATION),
            ),
            win_rates=(lifetime,),
        )
        rate = history.recent_rate(Character.MARTH, STAGE)
        self.assertEqual(rate, CharacterStageWinRate(Character.MARTH, STAGE, 2, 2, 1, 1))
        self.assertEqual(rate.win_rate, 0.5)
        self.assertEqual(history.win_rates[0].win_rate, 0.9)

    def test_no_decisive_evidence(self) -> None:
        for outcome in (Draw(), DNF(), Winner(1, 0)):
            with self.subTest(outcome=outcome):
                row = replace(SPARSE, outcome=outcome)
                self.assertIsNone(row.perspective_win())
                rate = MatchupHistory(matchups=(row,)).recent_rate(Character.MARTH, STAGE)
                self.assertIsNone(rate.win_rate)
                self.assertEqual(rate.losses, 0)

    def test_invalid_counts(self) -> None:
        for count in (-1, True, cast(int, 0.5)):
            with self.subTest(count=count), self.assertRaises(ValueError):
                CharacterStageWinRate(Character.MARTH, STAGE, count, 0, 0)
