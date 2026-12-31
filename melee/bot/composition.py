"""Explicit policy composition. Pass the same object to share state across roles."""

from dataclasses import dataclass
from typing import Generic, TypeVar

from melee.bot.character_selection import BotCharacterSelection
from melee.bot.gameplay import BotGameplay
from melee.bot.stage_policy import BotStageSelection

A = TypeVar("A")


@dataclass(frozen=True)
class Bot(Generic[A]):
    gameplay: BotGameplay[A]
    character_selection: BotCharacterSelection
    stage_selection: BotStageSelection
