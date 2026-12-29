""" Gamestate is a single snapshot in time of the game that represents all necessary information
        to make gameplay decisions
"""
import sys
import warnings
from contextlib import suppress
from dataclasses import dataclass, field
from enum import Enum
from threading import local
from types import MemberDescriptorType
from typing import Optional

import numpy as np

import melee
from melee import enums


@dataclass(slots=True, unsafe_hash=True)
class Position:
    """Dataclass for position types. Has (x, y) coords."""
    x: np.float32 = np.float32(0)
    y: np.float32 = np.float32(0)

Speed = Position
Cursor = Position


class StageSurfaceKind(Enum):
    """Interactable stage collision surface categories."""

    SOLID_FLOOR = "solid_floor"
    SEMISOLID = "semisolid"
    LEFT_WALL = "left_wall"
    RIGHT_WALL = "right_wall"


class StageLedgeSide(Enum):
    """The side of a connected floor chain exposed by a grabbable ledge."""

    LEFT = "left"
    RIGHT = "right"


@dataclass(frozen=True, slots=True)
class StagePoint:
    """World-space point in Melee stage coordinates."""

    x: float
    y: float


@dataclass(frozen=True, slots=True)
class StageSegment:
    """One currently enabled interactable collision line."""

    line_id: int
    start: StagePoint
    end: StagePoint
    kind: StageSurfaceKind


@dataclass(frozen=True, slots=True)
class StageSurface:
    """One continuous interactable surface composed of collision segments."""

    kind: StageSurfaceKind
    segments: tuple[StageSegment, ...]

    def __post_init__(self) -> None:
        if not self.segments:
            raise ValueError("stage surface must contain at least one segment")
        if any(segment.kind is not self.kind for segment in self.segments):
            raise ValueError("stage surface segments must have the same kind")


@dataclass(frozen=True, slots=True)
class StageLedge:
    """One currently enabled endpoint eligible for ledge grabs."""

    line_id: int
    position: StagePoint
    side: StageLedgeSide


@dataclass(frozen=True, slots=True)
class StageGeometry:
    """Immutable snapshot of interactable stage collision geometry."""

    stage: enums.Stage
    requested_at_frame: int
    segments: tuple[StageSegment, ...] = ()
    surfaces: tuple[StageSurface, ...] = ()
    ledges: tuple[StageLedge, ...] = ()

@dataclass(slots=True)
class ECB:
    """ECBs (Environmental collision box) info. It's a diamond with four points that define it."""
    top: Position = field(default_factory=Position)
    bottom: Position = field(default_factory=Position)
    left: Position = field(default_factory=Position)
    right: Position = field(default_factory=Position)

@dataclass(slots=True)
class FoDPlatforms:
    """Dataclass for the platforms on the Fountain of Dreams stage."""
    # Initial values are the same each time, found by experimentation and
    # extrapolating backwards after the platforms start moving.
    left: np.float32 = np.float32(20)
    right: np.float32 = np.float32(28)

class WhispyBlowDirection(Enum):
    NONE = np.uint8(0)
    LEFT = np.uint8(1)
    RIGHT = np.uint8(2)

# https://github.com/project-slippi/slippi-wiki/blob/master/SPEC.md#stadium-transformations
class StadiumTransformationEvent(Enum):
    """Pokemon Stadium transformation event types"""
    FINISHED = 0
    INITIALIZE = 2
    ON_MONITOR = 3
    PREVIOUS_RECEDING = 4
    NEW_RISING = 5
    FINALIZE = 6

class StadiumTransformationType(Enum):
    """Pokemon Stadium transformation types"""
    FIRE = 3
    GRASS = 4
    NORMAL = 5
    ROCK = 6
    WATER = 9

@dataclass(slots=True)
class StadiumTransformation:
    """Current Pokemon Stadium transformation state"""
    event: StadiumTransformationEvent = StadiumTransformationEvent.FINISHED
    type: StadiumTransformationType = StadiumTransformationType.NORMAL

@dataclass(slots=True)
class MatchPauseInfo:
    """Live match pause state from lbl_8046B6A0 and lbl_80479B10 (Extract Menu Info gecko).

    Updated when libmelee receives an Extract Menu Info menu payload (same cadence as
    menu_scene / CSS fields). See vendor/libmelee/melee/GALE01r2.ini payload map.
    """

    raw_pause_slot: int = 0
    """lbl_80479B10.slot low byte. Observed as 0 during normal unpaused play."""
    pauser_port_index: int = -1
    """lbl_8046B6A0.pauser (s8): last port that opened pause (-1 when unset)."""
    pause_open_event: bool = False
    """True only for the explicit pause-open hook payload."""
    pause_close_event: bool = False
    """True only for the explicit pause-close hook payload."""
    pause_timer_frames: int = 0
    """lbl_8046B6A0.pause_timer: frames until unpause is allowed."""
    pause_cooldown_frames: int = 0
    """lbl_8046B6A0.unk_4: frames until pause can open again after unpause."""
    hud_enabled: bool = False
    """lbl_8046B6A0.hud_enabled: match HUD/timer active (required to pause)."""
    match_over: bool = False
    """lbl_8046B6A0.match_over: match finished."""
    match_end_pending: bool = False
    """lbl_8046B6A0.unk_0: match-end load sequence armed."""

    @property
    def is_paused(self) -> bool:
        return self.pause_open_event

    @property
    def pause_port(self) -> int | None:
        """1-based controller port from the raw pause slot, when paused."""
        if not self.is_paused:
            return None
        return self.raw_pause_slot + 1


@dataclass(slots=True)
class GameState:
    """Represents the state of a running game of Melee at a given moment in time"""
    frame: int = -10000
    """int: The current frame number. Monotonically increases. Can be negative."""
    stage: enums.Stage = enums.Stage.FINAL_DESTINATION
    """enums.Stage: The current stage being played on"""

    # Stage-specific state
    whispy: Optional[WhispyBlowDirection] = None
    fod_platforms: Optional[FoDPlatforms] = None
    stadium_transformation: Optional[StadiumTransformation] = None
    stage_geometry: Optional[StageGeometry] = None

    menu_state: enums.Menu = enums.Menu.IN_GAME
    """enums.MenuState: The current menu scene, such as IN_GAME, or STAGE_SELECT"""
    menu_scene: int | None = None
    """Raw 16-bit scene halfword from the latest Extract Menu Info payload (offset 0x1), or None before any menu event."""
    game_mode: enums.GameMode = enums.GameMode.VS
    """enums.GameMode: Current Melee game mode decoded from the low byte of menu_scene."""
    match_pause: MatchPauseInfo = field(default_factory=MatchPauseInfo)
    """Pause bytes at payload 0x4C–0x52 when EXI length exceeds 0x4C (not sent by current gecko build)."""
    submenu: enums.SubMenu = enums.SubMenu.UNKNOWN_SUBMENU
    """(enums.SubMenu): The current sub-menu"""
    players: dict[int, 'PlayerState'] = field(default_factory=dict)
    """(dict of int - gamestate.PlayerState): Dict of PlayerState objects. Key is controller port"""
    projectiles: list['Projectile'] = field(default_factory=list)
    """(list of Projectile): All projectiles (items) currently existing"""
    ready_to_start: bool = False
    """(bool): Is the 'ready to start' banner showing at the character select screen?"""
    is_teams: bool = False
    """(bool): Is this a teams game?"""
    distance: float = 0.0
    """(float): Euclidian distance between the two players. (or just Popo for climbers)"""
    menu_selection: int = 0
    """(int): The index of the selected menu item for when in menus."""
    startAt: str = ""
    """(string): Timestamp string of when the game started. Such as '2018-06-22T07:52:59Z'"""
    playedOn: str = ""
    """(string): Platform the game was played on (values include dolphin, console, and network). Might be blank."""
    consoleNick: str = ""
    """(string): The name of the console the replay was created on. Might be blank."""
    _newframe: bool = True
    custom: dict = field(default_factory=dict)
    """(dict): Custom fields to be added by the user"""

@dataclass(frozen=True, slots=True)
class UnknownAnimation:
    value: int = -1


_FACING_SERIALIZATION = local()


class _DeprecatedFacing:
    def __init__(self, slot):
        self._slot = slot

    def __get__(self, instance, owner):
        if instance is None:
            return self._slot
        caller = sys._getframe(1)
        dataclass_helper = (
            caller.f_globals.get("__name__") == "dataclasses"
            and caller.f_code.co_name in {"_asdict_inner", "_astuple_inner", "_replace", "replace"}
        )
        if not (
            getattr(_FACING_SERIALIZATION, "depth", 0)
            or dataclass_helper
            or self._is_generated_dataclass_reader(instance, caller)
        ):
            warnings.warn(
                "PlayerState.facing is deprecated; use facing_left(), facing_right(), "
                "or facing_opponent() instead.",
                DeprecationWarning,
                stacklevel=2,
            )
        return self._slot.__get__(instance, owner)

    def __set__(self, instance, value):
        self._slot.__set__(instance, value)

    @staticmethod
    def _is_generated_dataclass_reader(instance, caller) -> bool:
        name = caller.f_code.co_name
        if name not in {"__eq__", "__ge__", "__gt__", "__hash__", "__le__", "__lt__", "__repr__"}:
            return False
        co_qualname = getattr(caller.f_code, "co_qualname", None)
        if co_qualname is not None:
            if co_qualname != f"__create_fn__.<locals>.{name}":
                return False
        elif caller.f_code.co_filename != "<string>":
            return False
        for owner in type(instance).__mro__:
            reader = owner.__dict__.get(name)
            reader = getattr(reader, "__wrapped__", reader)
            if getattr(reader, "__code__", None) is caller.f_code:
                return True
        return False

    def value(self, instance) -> bool:
        for owner in type(instance).__mro__:
            if "facing" not in owner.__dict__:
                continue
            if owner.__dict__["facing"] is not self:
                return bool(instance.facing)
            break
        return bool(self._slot.__get__(instance, type(instance)))


@dataclass(slots=True)
class PlayerState:
    """ Represents the state of a single player """
    # This value is what the character currently is IN GAME
    #   So this will have no meaning while in menus
    #   Also, this will change dynamically if you change characters
    #       IE: Shiek/Zelda
    character: enums.Character = enums.Character.UNKNOWN_CHARACTER
    """(enum.Character): The player's current character"""
    # This value is what character is selected at the character select screen
    #   Don't use this value when in-game
    character_selected: enums.Character = enums.Character.UNKNOWN_CHARACTER
    position: Position = field(default_factory=Position)
    """(Position): x, y character position"""
    percent: float = 0
    """(int): The player's damage"""
    shield_strength: float = 60.
    """(float): The player's shield strength (max 60). Shield breaks at 0"""
    is_powershield: bool = False
    """(bool): Is the current action a Powershield? (not directly determinable via action states)"""
    is_defender_in_hitlag: bool = False
    """(bool): Whether this player is the defender, rather than attacker, in hitlag."""
    stock: int = 0
    """(int): The player's remaining stock count"""
    facing: bool = True
    """Deprecated. Use ``facing_left()``, ``facing_right()``, or ``facing_opponent()``."""
    action: enums.Action | UnknownAnimation = field(default_factory=UnknownAnimation)
    """(enum.Action): The current action (or animation) the character is in"""
    action_frame: int = 0
    """One-based animation frame for known origins, not elapsed game time.

    Counters may freeze, skip or wrap. Unmapped, fractional and sentinel
    counters may still give nonpositive values; do not clamp them.
    """
    neutral_b_charge: Optional[int] = None
    """Character-specific stored neutral-B charge, or None without current Gecko telemetry."""
    nana_mode: Optional[enums.NanaMode] = None
    """Nana's inferred delayed-input mode, or None without a complete follower frame."""
    nana_belay_eligible: Optional[bool] = None
    """Inferred Belay recruitment eligibility, or None without a complete follower frame."""
    nana_squall_hammer_eligible: Optional[bool] = None
    """Inferred Squall recruitment eligibility, or None without a complete follower frame."""
    invulnerable: bool = False
    """Whether Slippi reports the player's current hurtbox as invulnerable or intangible.

    This is not an overall targetability flag: halo descent packets can report
    a vulnerable hurtbox before the post-halo invulnerability begins. Callers
    may separately exclude halo/entry actions from tactical target selection.
    """
    invulnerability_left: int = 0
    """Compatibility attribute that remains ``0`` when populated from Slippi.

    The current Slippi protocol exposes only the current hurtbox collision state,
    not a remaining-frame countdown. Use :attr:`invulnerable` for live telemetry.
    """
    hitlag_left: int = 0
    """(bool): How many more frames of hitlag there is"""
    hitstun_frames_left: int = 0
    """(int): Reported state counter. During DownWait this counts down to
    automatic getup, not the end of hitstun. Use CharacterState.in_hitstun()
    for classification."""
    jumps_left: int = 0
    """(int): Number of jumps available. Including ground jump. Will be 2 for most characters on ground."""
    on_ground: bool = True
    """(bool): Is the character on the ground?"""
    speed_air_x_self: float = 0
    """(float): Self-induced horizontal air speed"""
    speed_y_self: float = 0
    """(float): Self-induced vertical speed"""
    speed_x_attack: float = 0
    """(float): Attack-induced horizontal speed"""
    speed_y_attack: float = 0
    """(float): Attack-induced vertical speed"""
    speed_ground_x_self: float = 0
    """(float): Self-induced horizontal ground speed"""
    nana: Optional['PlayerState'] = None
    """(enums.PlayerState): Additional player state for Nana, if applicable.
            If the character is not Ice Climbers, Nana will be None.
            Will also be None if this player state is Nana itself.
            Lastly, the secondary climber is called 'Nana' here, regardless of the costume used."""
    cursor: Cursor = field(default_factory=Cursor)
    """(Position): x, y cursor position"""
    coin_down: bool = False
    """(bool): Is the player's character selection coin placed down? (Does not work in Slippi selection screen)"""
    controller_status: enums.ControllerStatus = enums.ControllerStatus.CONTROLLER_UNPLUGGED
    """(enums.ControllerStatus): Status of the player's controller."""
    off_stage: bool = False
    """(bool): Helper variable to say if the character is 'off stage'. """
    iasa: int = 0
    moonwalkwarning: bool = False
    """(bool): Helper variable to tell you that if you dash back right now, it'll moon walk"""
    controller_state: 'melee.ControllerState' = field(default_factory=lambda: melee.ControllerState())
    """(controller.ControllerState): What buttons were pressed for this character"""
    ecb: ECB = field(default_factory=ECB)
    ecb_right: tuple = (0, 0)
    """(float, float): Right edge of the ECB. (x, y) offset from player's center."""
    ecb_left: tuple = (0, 0)
    """(float, float): Left edge of the ECB. (x, y) offset from player's center."""
    ecb_top: tuple = (0, 0)
    """(float, float): Top edge of the ECB. (x, y) offset from player's center."""
    ecb_bottom: tuple = (0, 0)
    """(float, float): Bottom edge of the ECB. (x, y) offset from player's center."""
    costume: int = 0
    """(int): Index for which costume the player is wearing"""
    cpu_level: int = 0
    """(int): CPU level of player. 0 for a libmelee-controller bot or human player."""
    is_holding_cpu_slider: bool = False
    """(bool): Is the player holding the CPU slider in the character select screen?"""
    nickName: str = ""
    """(string): The in-game nickname for the player. Might be blank."""
    connectCode: str = ""
    """(string): The rollback connect code for the player. Might be blank."""
    displayName: str = ""
    """(string): The Slippi Online display name for the play. Might be blank"""
    team_id: int = 0
    """(int): The team ID of the player. This is different than costume, and only relevant during teams."""
    last_hit_by_port: int | None = None
    """Last hitter's 1-based port, or None for non-player values. Can persist across ticks."""
    is_in_hitlag: bool | None = None
    """Post-frame hitlag flag for either role, or None if the packet lacks state flags."""

    def facing_left(self) -> bool:
        """Return whether the character faces left, toward negative world X."""
        return not _DEPRECATED_FACING.value(self)

    def facing_right(self) -> bool:
        """Return whether the character faces right, toward positive world X."""
        return _DEPRECATED_FACING.value(self)

    def facing_opponent(self, opponent: 'PlayerState') -> bool:
        """Return whether the character faces the opponent's horizontal position.

        Players at the same X coordinate have no horizontal direction between
        them, so this returns ``False`` in that case.
        """
        if self.position.x < opponent.position.x:
            return self.facing_right()
        if self.position.x > opponent.position.x:
            return self.facing_left()
        return False

    def __getstate__(self):
        """Serialize slots without reading the deprecated public descriptor."""
        depth = getattr(_FACING_SERIALIZATION, "depth", 0)
        _FACING_SERIALIZATION.depth = depth + 1
        try:
            mro = type(self).__mro__
            slot_descriptors = {}
            for owner in mro:
                for name, descriptor in owner.__dict__.items():
                    if isinstance(descriptor, MemberDescriptorType):
                        slot_descriptors.setdefault(name, descriptor)
                if owner is PlayerState:
                    slot_descriptors.setdefault("facing", _DEPRECATED_FACING._slot)
            # DESNOTE(jbarber, 2026-09-07): Match copyreg's best-effort cache;
            # metaclasses may intentionally reject class mutation.
            # https://github.com/python/cpython/blob/v3.13.7/Lib/copyreg.py#L113-L164
            with suppress(Exception):
                type(self).__slotnames__ = list(slot_descriptors)

            for owner in mro[mro.index(PlayerState) + 1:]:
                if "__getstate__" not in owner.__dict__:
                    continue
                if owner is not object:
                    return super(PlayerState, self).__getstate__()
                return object.__getstate__(self)

            instance_dict = getattr(self, "__dict__", None)
            if instance_dict is not None:
                instance_dict = instance_dict.copy()
            slot_state = {}
            for name, descriptor in slot_descriptors.items():
                try:
                    slot_state[name] = descriptor.__get__(self, type(self))  # type: ignore[attr-defined]
                except AttributeError:
                    continue
            return instance_dict, slot_state
        finally:
            _FACING_SERIALIZATION.depth = depth


_DEPRECATED_FACING = _DeprecatedFacing(PlayerState.facing)
PlayerState.facing = _DEPRECATED_FACING  # type: ignore[assignment]


@dataclass(slots=True)
class UnknownProjectileType:
    """ Represents an unknown projectile type """
    value: np.uint16

@dataclass(slots=True, unsafe_hash=True)
class Projectile:
    """ Represents the state of a projectile (items, lasers, etc...) """
    # frame: int = 0
    position: Position = field(default_factory=Position)
    """(Position): x, y projectile position"""
    speed: Speed = field(default_factory=Speed)
    """(Position): x, y projectile speed"""
    owner: int = -1
    """(int): Player port of the projectile's owner. -1 for no owner"""
    type: enums.ProjectileType | UnknownProjectileType = enums.ProjectileType.UNKNOWN_PROJECTILE
    """(enums.ProjectileType): Which actual projectile type this is"""
    expiration_frames: float = 0
    """(int): How long the item has been out"""
    subtype: int = 0
    """(int): The subtype of the item. Many projectiles have 'subtypes' that make them different. They're all different, so it's not an enum"""
    spawn_id: np.uint32 = np.uint32(0)

def port_detector(gamestate, character, costume):
    """Autodiscover what port the given character is on

    Slippi Online assigns us a random port when playing online. Find out which we are

    Returns:
        [1-4]: The given character belongs to the returned port
        0: We don't know.

    Args:
        gamestate: Current gamestate
        character: The character we know we picked
        costume: Costume index we picked
    """
    detected_port = 0
    for i, player in gamestate.players.items():
        if player.character == character and player.costume == costume:
            if detected_port > 0:
                return 0
            detected_port = i

    return detected_port
