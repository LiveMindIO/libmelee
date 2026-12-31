"""Bot policy composition."""

from dataclasses import dataclass
from typing import Generic, TypeVar

from melee.bot.character_selection import BotCharacterSelection
from melee.bot.gameplay import BotGameplay
from melee.bot.stage_policy import BotStageSelection

A = TypeVar("A")


@dataclass(frozen=True)
class Bot(Generic[A]):
    """Group the three policies the host calls. Reuse an instance to share state across roles."""

    gameplay: BotGameplay[A]
    character_selection: BotCharacterSelection
    stage_selection: BotStageSelection
