#!/usr/bin/python3
import copy
import dataclasses
import hashlib
import inspect
import math
import pickle
import sys
import unittest
import warnings
from dataclasses import dataclass
from typing import get_args, get_type_hints
from unittest.mock import patch
from uuid import UUID

import numpy as np
from typing_extensions import get_overloads

import melee
from frame_witness import CounterStream
from test_action_dispositions import ActionDispositionTests as ActionDispositionTests
from test_attack_preview import AttackPreviewTests as AttackPreviewTests
from test_attack_variants import AttackVariantTests as AttackVariantTests
from test_bowser_clocks import BowserClockTests as BowserClockTests
from test_capture_clocks import CaptureClockTests as CaptureClockTests
from test_collision_clocks import CollisionClockTests as CollisionClockTests
from test_cargo_clocks import CargoClockTests as CargoClockTests
from test_charge_witnesses import ChargeWitnessTests as ChargeWitnessTests
from test_climber_clocks import ClimberClockTests as ClimberClockTests
from test_collision_witnesses import CollisionWitnessTests as CollisionWitnessTests
from test_contact import ContactTrackerTests as ContactTrackerTests
from test_dance_witnesses import DanceWitnessTests as DanceWitnessTests
from test_dk_clocks import DonkeyKongClockTests as DonkeyKongClockTests
from test_falcon_clocks import FalconClockTests as FalconClockTests
from test_framedata_resolution import FramedataResolutionTests as FramedataResolutionTests
from test_game_watch_clocks import GameWatchClockTests as GameWatchClockTests
from test_grab_witnesses import GrabWitnessTests as GrabWitnessTests
from test_guard_clocks import GuardClockTests as GuardClockTests
from test_hand_slap_witnesses import HandSlapWitnessTests as HandSlapWitnessTests
from test_hitbox_phases import HitboxPhaseTests as HitboxPhaseTests
from test_hitbox_phases import PhaseLabelCsvTests as PhaseLabelCsvTests
from test_inhale_clocks import InhaleClockTests as InhaleClockTests
from test_jump_witnesses import JumpWitnessTests as JumpWitnessTests
from test_knockdown_clocks import KnockdownClockTests as KnockdownClockTests
from test_landing_clocks import LandingClockTests as LandingClockTests
from test_launch_witnesses import LaunchWitnessTests as LaunchWitnessTests
from test_montage_executor import MontageExecutorTests as MontageExecutorTests
from test_link_clocks import LinkClockTests as LinkClockTests
from test_listener_imports import ListenerImportTests as ListenerImportTests
from test_matchup_history import TestMatchupHistory as TestMatchupHistory
from test_simple_controls_v2 import SimpleControlsV2Tests as SimpleControlsV2Tests
from test_loop_witnesses import LoopWitnessTests as LoopWitnessTests
from test_luigi_clocks import LuigiClockTests as LuigiClockTests
from test_mewtwo_clocks import MewtwoClockTests as MewtwoClockTests
from test_ness_clocks import NessClockTests as NessClockTests
from test_peach_clocks import PeachClockTests as PeachClockTests
from test_pikachu_witnesses import PikachuWitnessTests as PikachuWitnessTests
from test_platform_drop_clocks import PlatformDropClocks as PlatformDropClocks
from test_pass_movement import PassMovementTests as PassMovementTests
from test_sleep_clocks import SleepClockTests as SleepClockTests
from test_shouldered_wait import ShoulderedWaitTests as ShoulderedWaitTests
from test_plumber_clocks import PlumberClockTests as PlumberClockTests
from test_puff_clocks import PuffClockTests as PuffClockTests
from test_recorder_origins import RecorderOriginTests as RecorderOriginTests
from test_reflector_inputs import ReflectorInputTests as ReflectorInputTests
from test_relative_witnesses import RelativeWitnessTests as RelativeWitnessTests
from test_respawn_witnesses import RespawnWitnessTests as RespawnWitnessTests
from test_rollout_witnesses import RolloutWitnessTests as RolloutWitnessTests
from test_samus_clocks import SamusClockTests as SamusClockTests
from test_sheik_clocks import SheikClockTests as SheikClockTests
from test_sing_clocks import SingClockTests as SingClockTests
from test_space_animal_clocks import SpaceAnimalClockTests as SpaceAnimalClockTests
from test_sparse_framedata import SparseFrameDataTests as SparseFrameDataTests
from test_special_witnesses import SpecialWitnessTests as SpecialWitnessTests
from test_squall_clocks import SquallClockTests as SquallClockTests
from test_sword_special_clocks import SwordSpecialClockTests as SwordSpecialClockTests
from test_wavedash_clocks import WavedashClockTests as WavedashClockTests
from test_wavedash_inputs import WavedashInputTests as WavedashInputTests
from test_yoshi_clocks import YoshiClockTests as YoshiClockTests
from test_zelda_clocks import ZeldaClockTests as ZeldaClockTests
from melee.bot import (
    MIN_SHIELD,
    NANA_INPUT_DELAY_FRAMES,
    Abort,
    ActionFrameData,
    AnonymousInputMontage,
    AttackFrameData,
    AttackMontage,
    AttackType,
    BaseBot,
    BotLogger,
    BotProtocol,
    CharacterSelection,
    CharacterState,
    CharacterStatus,
    ChargeStoreInput,
    Continue,
    ControllerPacket,
    CrowdControl,
    DonkeyKongGiantPunchMontage,
    DoubleJumpCancelMontage,
    Exit,
    FlareBladeMontage,
    GroundDodgeStickReferenceAxis,
    Hold,
    HorizontalStickReferenceAxis,
    IceClimbersControls,
    InitiateDashMontage,
    InputMontage,
    JigglypuffRolloutMontage,
    LedgedashMontage,
    LedgeRecoveryOption,
    LinkBowMontage,
    LinkForwardSmashMontage,
    LuigiGreenMissileMontage,
    MewtwoShadowBallMontage,
    MontageState,
    MultishineMontage,
    NanaActionStatus,
    NanaMode,
    PerfectPivotMontage,
    PlatformDropFastFallMontage,
    PreTickResult,
    QuickAttackDirection,
    QuickAttackMontage,
    SamusChargeShotMontage,
    SDIMontage,
    SheikNeedleStormMontage,
    ShieldBreakerMontage,
    SimpleControls,
    SkullBashMontage,
    SmashAttackMontage,
    SmashTurnJumpMontage,
    StatefulInputMontage,
    StickReferenceAxis,
    Strategy,
    SuperWavedashMontage,
    SWDType,
    SwordDanceMontage,
    WavedashDirection,
    WavedashMontage,
    YoshiEggThrowMontage,
    calculate_packet_intent,
    can_air_attack,
    can_airdodge,
    can_attack,
    can_dodge,
    can_grab,
    can_jump,
    stick_coordinates,
)
from melee.bot.framedata_query import (
    _SPECIAL_SLOT_ACTION_IDS,
    FramedataQueryError,
    get_framedata,
)
from melee.bot.techskill.common import (
    WAVEDASH_MAX_ANGLE_DEGREES,
    WAVEDASH_MIN_ANGLE_DEGREES,
    clamp_wavedash_angle,
)
from melee.bot.stage_selection import CharacterStageWinRate, StageBan, StageMatchup, StageSelectionHistory
from melee.controller import fix_analog_stick
from melee.ice_climbers import (
    NANA_BELAY_RADIUS,
    NANA_FOLLOW_DISTANCE,
    NANA_FOLLOW_MAX_RELATIVE_SPEED,
    NANA_SQUALL_HAMMER_RADIUS,
    derive_ice_climbers_state,
)
from melee.slippstream import EventType
from melee.utils.listener import Listener, Listeners, SimpleListener


class RecordingBot(BaseBot[object]):
    def game_tick(self, *args, **kwargs):
        pass

    def select_character(self, port, match_number, match_history):
        return CharacterSelection(character=melee.Character.FOX)


class RecordingStrategy(Strategy[object]):
    def __init__(self, result=None):
        super().__init__("recording", "Records strategy lifecycle behavior.")
        self.result = Continue() if result is None else result

    def tick(self, *args, **kwargs):
        return self.result


class PlayerStateStateMixin:
    def __getstate__(self):
        return "wrapped", super().__getstate__()

    def __setstate__(self, payload):
        tag, state = payload
        if tag != "wrapped":
            raise ValueError(f"unexpected tag: {tag!r}")
        instance_dict, slot_state = state
        if instance_dict:
            self.__dict__.update(instance_dict)
        for name, value in slot_state.items():
            setattr(self, name, value)


class MixedPlayerState(melee.PlayerState, PlayerStateStateMixin):
    marker: str
    __slots__ = iter(("marker",))


class IteratorSlottedPlayerState(melee.PlayerState):
    marker: str
    __slots__ = iter(("marker",))


class SlotCacheRejectingMeta(type):
    def __setattr__(cls, name, value):
        if name == "__slotnames__":
            raise TypeError("class metadata is frozen")
        super().__setattr__(name, value)


class SlotCacheRejectingPlayerState(melee.PlayerState, metaclass=SlotCacheRejectingMeta):
    marker: str
    __slots__ = ("marker",)


class PlayerFacingTests(unittest.TestCase):
    def test_absolute_facing_methods_return_builtin_booleans(self):
        right = melee.PlayerState(facing=True)
        left = melee.PlayerState(facing=False)
        right.facing = np.bool_(True)  # type: ignore[assignment]

        self.assertIs(right.facing_right(), True)
        self.assertIs(right.facing_left(), False)
        self.assertIs(left.facing_right(), False)
        self.assertIs(left.facing_left(), True)

    def test_facing_opponent_uses_world_x_direction(self):
        opponent_left = melee.PlayerState(position=melee.Position(x=np.float32(-5.0)))
        opponent_right = melee.PlayerState(position=melee.Position(x=np.float32(5.0)))

        self.assertTrue(melee.PlayerState(facing=True).facing_opponent(opponent_right))
        self.assertFalse(melee.PlayerState(facing=True).facing_opponent(opponent_left))
        self.assertTrue(melee.PlayerState(facing=False).facing_opponent(opponent_left))
        self.assertFalse(melee.PlayerState(facing=False).facing_opponent(opponent_right))

    def test_facing_opponent_is_false_at_the_same_x_position(self):
        player = melee.PlayerState(facing=True, position=melee.Position(x=np.float32(2.0)))
        opponent = melee.PlayerState(position=melee.Position(x=np.float32(2.0)))

        self.assertFalse(player.facing_opponent(opponent))

    def test_facing_attribute_remains_mutable_but_is_deprecated(self):
        player = melee.PlayerState(facing=False)

        with self.assertWarnsRegex(DeprecationWarning, "PlayerState.facing is deprecated"):
            self.assertFalse(player.facing)

        player.facing = True
        self.assertTrue(player.facing_right())

    def test_implicit_dataclass_operations_do_not_warn(self):
        player = melee.PlayerState(facing=False)

        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            self.assertIn("facing=False", repr(player))
            self.assertEqual(player, melee.PlayerState(facing=False))
            self.assertFalse(dataclasses.asdict(player)["facing"])
            dataclasses.astuple(player)
            self.assertEqual(dataclasses.replace(player), player)
            self.assertEqual(copy.copy(player), player)
            self.assertEqual(copy.deepcopy(player), player)
            self.assertEqual(pickle.loads(pickle.dumps(player)), player)

    def test_facing_methods_honor_subclass_field_override(self):
        @dataclass
        class DerivedPlayerState(melee.PlayerState):
            facing: bool = False

        player = DerivedPlayerState()

        self.assertIs(player.facing_left(), True)
        self.assertIs(player.facing_right(), False)

    def test_generated_subclass_comparisons_do_not_warn(self):
        @dataclass(order=True, unsafe_hash=True)
        class OrderedPlayerState(melee.PlayerState):
            pass

        left = OrderedPlayerState(facing=False)
        right = OrderedPlayerState(facing=True)

        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            self.assertTrue(left < right)
            with self.assertRaises(TypeError):
                hash(left)

    def test_delegated_generated_subclass_repr_does_not_warn(self):
        @dataclass
        class DelegatingPlayerState(melee.PlayerState):
            def __repr__(self):
                return super().__repr__()

        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            self.assertIn("facing=True", repr(DelegatingPlayerState()))

    def test_copy_preserves_subclass_slots(self):
        class SlottedPlayerState(melee.PlayerState):
            __slots__ = ("__marker", "facing")

            def __init__(self):
                super().__init__(facing=False)
                self.__marker = "preserved"

            def marker(self):
                return self.__marker

        player = SlottedPlayerState()

        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            for copied in (copy.copy(player), copy.deepcopy(player)):
                self.assertIs(copied.facing_left(), True)
                self.assertEqual(copied.marker(), "preserved")

    def test_defaultless_facing_override_is_rejected(self):
        with self.assertRaises(TypeError):
            dataclasses.make_dataclass(
                "DefaultlessPlayerState",
                [("facing", bool)],
                bases=(melee.PlayerState,),
            )

    def test_serialization_uses_cooperative_state_mixin(self):
        player = MixedPlayerState(facing=False)
        player.marker = "preserved"

        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            for copied in (
                copy.copy(player),
                copy.deepcopy(player),
                pickle.loads(pickle.dumps(player)),
            ):
                self.assertIs(copied.facing_left(), True)
                self.assertEqual(copied.marker, "preserved")

    def test_serialization_preserves_iterator_declared_slots(self):
        player = IteratorSlottedPlayerState(facing=False)
        player.marker = "preserved"

        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            for copied in (
                copy.copy(player),
                copy.deepcopy(player),
                pickle.loads(pickle.dumps(player)),
            ):
                self.assertIs(copied.facing_left(), True)
                self.assertEqual(copied.marker, "preserved")

    def test_serialization_tolerates_rejected_slot_cache(self):
        player = SlotCacheRejectingPlayerState(facing=False)
        player.marker = "preserved"

        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            for copied in (
                copy.copy(player),
                copy.deepcopy(player),
                pickle.loads(pickle.dumps(player)),
            ):
                self.assertIs(copied.facing_left(), True)
                self.assertEqual(copied.marker, "preserved")


class StageGeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame_data = melee.FrameData()

    def test_game_state_defaults_to_no_geometry(self):
        self.assertIsNone(melee.GameState().stage_geometry)

    def test_geometry_snapshot_is_immutable(self):
        point = melee.StagePoint(x=-10.0, y=0.0)
        segment = melee.StageSegment(
            line_id=7,
            start=point,
            end=melee.StagePoint(x=10.0, y=0.0),
            kind=melee.StageSurfaceKind.SOLID_FLOOR,
        )
        surface = melee.StageSurface(
            kind=melee.StageSurfaceKind.SOLID_FLOOR,
            segments=(segment,),
        )
        geometry = melee.StageGeometry(
            stage=melee.Stage.FINAL_DESTINATION,
            requested_at_frame=120,
            segments=(segment,),
            surfaces=(surface,),
        )

        with self.assertRaises(AttributeError):
            geometry.requested_at_frame = 121

    def test_surface_requires_same_kind_nonempty_segments(self):
        solid = self._segment(1, (-10.0, 0.0), (0.0, 0.0), melee.StageSurfaceKind.SOLID_FLOOR)
        semisolid = self._segment(2, (0.0, 5.0), (10.0, 5.0), melee.StageSurfaceKind.SEMISOLID)

        with self.assertRaisesRegex(ValueError, "at least one"):
            melee.StageSurface(kind=melee.StageSurfaceKind.SOLID_FLOOR, segments=())
        with self.assertRaisesRegex(ValueError, "same kind"):
            melee.StageSurface(
                kind=melee.StageSurfaceKind.SOLID_FLOOR,
                segments=(solid, semisolid),
            )

    def test_character_state_exposes_nearest_stage_geometry(self):
        geometry, expected = self._geometry()
        game_state = melee.GameState(
            players={
                1: melee.PlayerState(
                    position=melee.Position(x=4.0, y=0.0),
                    on_ground=True,
                )
            },
            stage_geometry=geometry,
        )
        character = CharacterState(game_state, 1, frame_data=self.frame_data)

        self.assertIs(character.nearest_grabbable_ledge, expected["right_ledge"])
        self.assertIs(character.nearest_platform, expected["solid_surface"])
        self.assertIs(character.nearest_solid_platform, expected["solid_surface"])
        self.assertIs(character.nearest_semisolid_platform, expected["semisolid_surface"])
        self.assertIs(character.nearest_left_wall, expected["left_wall_surface"])
        self.assertIs(character.nearest_right_wall, expected["right_wall_surface"])
        self.assertIs(character.nearest_wall, expected["right_wall_surface"])
        self.assertIs(character.current_stage_segment, expected["right_floor_segment"])
        self.assertIs(character.current_stage_surface, expected["solid_surface"])
        self.assertEqual(character.left_ledge_distance, 14.0)
        self.assertEqual(character.right_ledge_distance, 6.0)
        self.assertEqual(character.left_segment_edge_distance, 4.0)
        self.assertEqual(character.right_segment_edge_distance, 6.0)

    def test_current_stage_geometry_is_none_while_airborne(self):
        geometry, expected = self._geometry()
        game_state = melee.GameState(
            players={
                1: melee.PlayerState(
                    position=melee.Position(x=4.0, y=2.0),
                    on_ground=False,
                )
            },
            stage_geometry=geometry,
        )
        character = CharacterState(game_state, 1, frame_data=self.frame_data)

        self.assertIsNone(character.current_stage_segment)
        self.assertIsNone(character.current_stage_surface)
        self.assertIsNone(character.left_ledge_distance)
        self.assertIsNone(character.right_ledge_distance)
        self.assertIsNone(character.left_segment_edge_distance)
        self.assertIsNone(character.right_segment_edge_distance)
        self.assertIs(character.nearest_platform, expected["solid_surface"])

    def test_current_stage_geometry_uses_nearest_segment_when_grounded(self):
        geometry, expected = self._geometry()
        game_state = melee.GameState(
            players={
                1: melee.PlayerState(
                    position=melee.Position(x=100.0, y=100.0),
                    on_ground=True,
                )
            },
            stage_geometry=geometry,
        )
        character = CharacterState(game_state, 1, frame_data=self.frame_data)

        self.assertIs(character.current_stage_segment, expected["right_floor_segment"])
        self.assertIs(character.current_stage_surface, expected["solid_surface"])

    def test_grounded_surface_without_grabbable_ledges_has_no_ledge_distance(self):
        geometry, expected = self._geometry()
        game_state = melee.GameState(
            players={
                1: melee.PlayerState(
                    position=melee.Position(x=0.0, y=6.0),
                    on_ground=True,
                )
            },
            stage_geometry=geometry,
        )
        character = CharacterState(game_state, 1, frame_data=self.frame_data)

        self.assertIs(character.current_stage_surface, expected["semisolid_surface"])
        self.assertIsNone(character.left_ledge_distance)
        self.assertIsNone(character.right_ledge_distance)
        self.assertEqual(character.left_segment_edge_distance, 3.0)
        self.assertEqual(character.right_segment_edge_distance, 3.0)

    def test_can_platform_drop_requires_actionable_grounded_semisolid(self):
        geometry, _ = self._geometry()
        for action, on_ground, y, expected in (
            (melee.Action.STANDING, True, 6.0, True),
            (melee.Action.RUN_BRAKE, True, 6.0, True),
            (melee.Action.SHIELD, True, 6.0, False),
            (melee.Action.KNEE_BEND, True, 6.0, False),
            (melee.Action.LANDING, True, 6.0, False),
            (melee.Action.NEUTRAL_ATTACK_1, True, 6.0, False),
            (melee.Action.STANDING, False, 6.0, False),
            (melee.Action.STANDING, True, 0.0, False),
        ):
            with self.subTest(action=action, on_ground=on_ground, y=y):
                game_state = melee.GameState(
                    players={
                        1: melee.PlayerState(
                            position=melee.Position(x=0.0, y=y),
                            action=action,
                            on_ground=on_ground,
                        )
                    },
                    stage_geometry=geometry,
                )
                character = CharacterState(game_state, 1, frame_data=self.frame_data)
                self.assertIs(character.can_platform_drop(), expected)

    def test_simple_controls_platform_drop_is_one_main_stick_input(self):
        geometry, _ = self._geometry()
        game_state = melee.GameState(
            players={
                1: melee.PlayerState(
                    position=melee.Position(x=0.0, y=6.0),
                    action=melee.Action.STANDING,
                    on_ground=True,
                )
            },
            stage_geometry=geometry,
        )
        controller = RecordingSimpleController()
        controls = SimpleControls(
            game_state,
            1,
            controller,
            frame_data=self.frame_data,
        )

        self.assertTrue(controls.platform_drop())
        self.assertEqual(controller.main_stick, (0.5, 0.0))
        self.assertEqual(controller.c_stick, (0.5, 0.5))

    def test_stage_queries_require_geometry_and_bound_player(self):
        geometry, _ = self._geometry()
        without_geometry = CharacterState(
            melee.GameState(players={1: melee.PlayerState()}),
            1,
            frame_data=self.frame_data,
        )
        without_player = CharacterState(
            melee.GameState(stage_geometry=geometry),
            1,
            frame_data=self.frame_data,
        )

        for character in (without_geometry, without_player):
            self.assertIsNone(character.nearest_grabbable_ledge)
            self.assertIsNone(character.nearest_platform)
            self.assertIsNone(character.nearest_solid_platform)
            self.assertIsNone(character.nearest_semisolid_platform)
            self.assertIsNone(character.nearest_left_wall)
            self.assertIsNone(character.nearest_right_wall)
            self.assertIsNone(character.nearest_wall)
            self.assertIsNone(character.current_stage_segment)
            self.assertIsNone(character.current_stage_surface)
            self.assertIsNone(character.left_ledge_distance)
            self.assertIsNone(character.right_ledge_distance)
            self.assertIsNone(character.left_segment_edge_distance)
            self.assertIsNone(character.right_segment_edge_distance)

    @staticmethod
    def _segment(line_id, start, end, kind):
        return melee.StageSegment(
            line_id=line_id,
            start=melee.StagePoint(*start),
            end=melee.StagePoint(*end),
            kind=kind,
        )

    @classmethod
    def _geometry(cls):
        solid_left = cls._segment(1, (-10.0, 0.0), (0.0, 0.0), melee.StageSurfaceKind.SOLID_FLOOR)
        solid_right = cls._segment(2, (0.0, 0.0), (10.0, 0.0), melee.StageSurfaceKind.SOLID_FLOOR)
        semisolid = cls._segment(3, (-3.0, 6.0), (3.0, 6.0), melee.StageSurfaceKind.SEMISOLID)
        left_wall = cls._segment(4, (-10.0, -10.0), (-10.0, 0.0), melee.StageSurfaceKind.LEFT_WALL)
        right_wall = cls._segment(5, (10.0, 0.0), (10.0, -10.0), melee.StageSurfaceKind.RIGHT_WALL)
        solid_surface = melee.StageSurface(
            kind=melee.StageSurfaceKind.SOLID_FLOOR,
            segments=(solid_left, solid_right),
        )
        semisolid_surface = melee.StageSurface(
            kind=melee.StageSurfaceKind.SEMISOLID,
            segments=(semisolid,),
        )
        left_wall_surface = melee.StageSurface(
            kind=melee.StageSurfaceKind.LEFT_WALL,
            segments=(left_wall,),
        )
        right_wall_surface = melee.StageSurface(
            kind=melee.StageSurfaceKind.RIGHT_WALL,
            segments=(right_wall,),
        )
        left_ledge = melee.StageLedge(
            line_id=1,
            position=melee.StagePoint(x=-10.0, y=0.0),
            side=melee.StageLedgeSide.LEFT,
        )
        right_ledge = melee.StageLedge(
            line_id=2,
            position=melee.StagePoint(x=10.0, y=0.0),
            side=melee.StageLedgeSide.RIGHT,
        )
        segments = (solid_left, solid_right, semisolid, left_wall, right_wall)
        surfaces = (
            solid_surface,
            semisolid_surface,
            left_wall_surface,
            right_wall_surface,
        )
        geometry = melee.StageGeometry(
            stage=melee.Stage.FINAL_DESTINATION,
            requested_at_frame=100,
            segments=segments,
            surfaces=surfaces,
            ledges=(left_ledge, right_ledge),
        )
        return geometry, {
            "right_floor_segment": solid_right,
            "solid_surface": solid_surface,
            "semisolid_surface": semisolid_surface,
            "left_wall_surface": left_wall_surface,
            "right_wall_surface": right_wall_surface,
            "right_ledge": right_ledge,
        }


class ListenerTests(unittest.TestCase):
    def test_simple_listener_constructor_accepts_identifier_before_callback(self):
        listener = SimpleListener("double", lambda value: value * 2)

        self.assertEqual(listener.identifier, "double")
        self.assertEqual(listener(3), 6)

    def test_listener_create_wraps_callable_with_identifier(self):
        listener = Listener.create("double", lambda value: value * 2)

        self.assertIsInstance(listener, Listener)
        self.assertIsInstance(listener, SimpleListener)
        self.assertEqual(listener.identifier, "double")
        self.assertEqual(listener(3), 6)

    def test_listeners_replace_identifier_in_place(self):
        listeners = Listeners()
        first = Listener.create("shared", lambda: "first")
        middle = Listener.create("middle", lambda: "middle")
        replacement = Listener.create("shared", lambda: "replacement")
        listeners.add(first)
        listeners.add(middle)
        original_order = listeners.get_all()

        listeners.add(replacement)

        self.assertIs(listeners.get("shared"), replacement)
        self.assertEqual(listeners.get_all(), (replacement, middle))
        self.assertIs(listeners.get_all(), listeners.get_all())
        self.assertIsNot(listeners.get_all(), original_order)
        self.assertEqual(original_order, (first, middle))

    def test_plain_callable_receives_uuid_identifier(self):
        listeners = Listeners()

        listener = listeners.add(lambda: None)

        self.assertEqual(UUID(listener.identifier).version, 4)
        self.assertIs(listeners.get(listener.identifier), listener)

    def test_remove_and_clear_keep_lookup_and_order_in_sync(self):
        listeners = Listeners()
        first = Listener.create("first", lambda: None)
        second = Listener.create("second", lambda: None)
        listeners.add(first)
        listeners.add(second)

        self.assertIs(listeners.remove("first"), first)
        self.assertIsNone(listeners.get("first"))
        self.assertEqual(listeners.get_all(), (second,))
        self.assertIsNone(listeners.remove("missing"))
        listeners.clear()

        self.assertEqual(len(listeners), 0)
        self.assertEqual(listeners.get_all(), ())


class BotProtocolTests(unittest.TestCase):
    def test_strategy_tick_matches_bot_tick_parameters(self):
        strategy_parameters = inspect.signature(Strategy.game_tick).parameters
        implementation_parameters = inspect.signature(Strategy.tick).parameters
        bot_parameters = inspect.signature(BotProtocol.game_tick).parameters
        base_bot_parameters = inspect.signature(BaseBot.game_tick).parameters

        self.assertEqual(list(strategy_parameters.values()), list(bot_parameters.values()))
        self.assertEqual(list(implementation_parameters.values()), list(bot_parameters.values()))
        self.assertEqual(list(base_bot_parameters.values()), list(bot_parameters.values()))
        self.assertTrue(
            all(parameter.kind is inspect.Parameter.POSITIONAL_ONLY for parameter in bot_parameters.values())
        )

    def test_strategy_metadata_and_exit_listener(self):
        strategy = RecordingStrategy(Exit("spacing lost"))
        exits = []
        exit_listener = strategy.add_exit_listener(lambda result: exits.append(result.reason))

        result = strategy.game_tick(None, None, None, None, None, None, None, None, None)

        self.assertEqual(strategy.get_name(), "recording")
        self.assertEqual(strategy.get_description(), "Records strategy lifecycle behavior.")
        self.assertEqual(result, Exit("spacing lost"))
        self.assertEqual(exits, ["spacing lost"])
        self.assertIs(strategy.get_exit_listeners().get(exit_listener.identifier), exit_listener)

    def test_strategy_continue_does_not_notify_exit_listeners(self):
        strategy = RecordingStrategy()
        exits = []
        strategy.add_exit_listener(exits.append)

        result = strategy.game_tick(None, None, None, None, None, None, None, None, None)

        self.assertEqual(result, Continue())
        self.assertEqual(exits, [])

    def test_strategy_active_montage_notifies_on_identity_changes(self):
        strategy = RecordingStrategy()
        first = RecordingMontage()
        second = RecordingMontage()
        changes = []
        change_listener = strategy.add_montage_changed_listener(
            lambda previous, current: changes.append((previous, current))
        )

        strategy.set_active_montage(first)
        strategy.set_active_montage(first)
        strategy.set_active_montage(second)
        strategy.set_active_montage(None)

        self.assertIsNone(strategy.get_active_montage())
        self.assertIsNone(strategy._active_montage)
        self.assertEqual(changes, [(None, first), (first, second), (second, None)])
        self.assertIs(
            strategy.get_montage_changed_listeners().get(change_listener.identifier),
            change_listener,
        )

    def test_strategy_montage_notifications_use_listener_snapshot(self):
        strategy = RecordingStrategy()
        montage = RecordingMontage()
        calls = []

        def clear_listeners(previous, current):
            calls.append("clear")
            strategy.get_montage_changed_listeners().clear()

        strategy.add_montage_changed_listener(clear_listeners)
        strategy.add_montage_changed_listener(lambda previous, current: calls.append("second"))

        strategy.set_active_montage(montage)
        strategy.set_active_montage(None)

        self.assertEqual(calls, ["clear", "second"])

    def test_crowd_control_is_deprecated_protocol_alias(self):
        self.assertIs(CrowdControl, BotProtocol)

    def test_base_bot_explicitly_implements_bot_protocol(self):
        self.assertIn(BotProtocol, BaseBot.__mro__)

    def test_base_bot_stage_hooks_request_runtime_default(self):
        history = StageSelectionHistory(
            "opponent", "Opponent", melee.Character.FOX, melee.Character.FALCO, (), ()
        )
        remaining = (melee.Stage.BATTLEFIELD, melee.Stage.FINAL_DESTINATION)
        bot = RecordingBot()
        self.assertIsNone(bot.ban_stage(history, remaining))
        self.assertIsNone(bot.choose_stage(history, remaining))

    def test_stage_history_is_immutable_and_dnfs_are_not_losses(self):
        rate = CharacterStageWinRate(melee.Character.FOX, melee.Stage.BATTLEFIELD, 2, 1, 8)
        self.assertEqual(rate.win_rate, 2 / 3)
        self.assertIsNone(CharacterStageWinRate(melee.Character.FOX, melee.Stage.BATTLEFIELD, 0, 0, 8).win_rate)
        ban = StageBan(melee.Stage.FINAL_DESTINATION, "actor", "Actor", 1, True)
        matchup = StageMatchup(
            "round", melee.Character.FOX, (melee.Character.FALCO,), melee.Stage.BATTLEFIELD,
            None, True, (ban,), "actor", melee.Stage.BATTLEFIELD,
        )
        history = StageSelectionHistory(
            "opponent", "Opponent", melee.Character.FALCO, melee.Character.FOX,
            (matchup,), (rate,), (ban,),
        )
        for value, field, replacement in (
            (rate, "wins", 9), (ban, "port", 2), (matchup, "won", True),
            (history, "current_bans", ()),
        ):
            with self.assertRaises(dataclasses.FrozenInstanceError):
                setattr(value, field, replacement)
        self.assertEqual(history.matchups[0].bans, (ban,))

    def test_base_bot_stores_injected_logger(self):
        bot = RecordingBot()
        logger = BotLogger("recording")

        with self.assertRaisesRegex(RuntimeError, "has not been configured"):
            bot.get_logger()
        bot.set_logger(logger)

        self.assertIs(bot.get_logger(), logger)
        self.assertIsInstance(bot, BotProtocol)
        self.assertEqual(len(bot.get_strategy_changed_listeners()), 1)

    def test_active_strategy_notifies_on_identity_changes(self):
        bot = RecordingBot()
        first = RecordingStrategy()
        second = RecordingStrategy()
        changes = []
        change_listener = bot.add_strategy_changed_listener(
            lambda previous, current: changes.append((previous, current))
        )

        bot.set_active_strategy(first)
        bot.set_active_strategy(first)
        bot.set_active_strategy(second)
        bot.set_active_strategy(None)

        self.assertIsNone(bot.get_active_strategy())
        self.assertIsNone(bot._active_strategy)
        self.assertEqual(changes, [(None, first), (first, second), (second, None)])
        self.assertIs(
            bot.get_strategy_changed_listeners().get(change_listener.identifier),
            change_listener,
        )

    def test_active_strategy_changes_and_exit_reason_log_at_debug(self):
        bot = RecordingBot()
        strategy = RecordingStrategy(Exit("spacing lost"))

        with self.assertLogs("melee.bot.base_bot", level="DEBUG") as captured:
            bot.set_active_strategy(strategy)
            strategy.game_tick(None, None, None, None, None, None, None, None, None)
            bot.set_active_strategy(None)

        self.assertEqual(
            captured.output,
            [
                "DEBUG:melee.bot.base_bot:Active strategy changed: None -> recording",
                "DEBUG:melee.bot.base_bot:Strategy recording exited: spacing lost",
                "DEBUG:melee.bot.base_bot:Active strategy changed: recording -> None",
            ],
        )

    def test_active_strategy_montage_propagates_to_bot(self):
        bot = RecordingBot()
        strategy = RecordingStrategy()
        first = RecordingMontage()
        second = RecordingMontage()
        changes = []
        strategy.set_active_montage(first)
        bot.add_montage_changed_listener(lambda previous, current: changes.append((previous, current)))

        bot.set_active_strategy(strategy)
        strategy.set_active_montage(second)
        strategy.set_active_montage(None)

        self.assertIsNone(bot.get_active_montage())
        self.assertEqual(changes, [(None, first), (first, second), (second, None)])

    def test_strategy_change_observers_see_propagated_montage(self):
        bot = RecordingBot()
        strategy = RecordingStrategy()
        montage = RecordingMontage()
        observed_montages = []
        strategy.set_active_montage(montage)
        bot.add_strategy_changed_listener(lambda previous, current: observed_montages.append(bot.get_active_montage()))

        bot.set_active_strategy(strategy)

        self.assertEqual(observed_montages, [montage])

    def test_replaced_strategy_cannot_update_bot_montage(self):
        bot = RecordingBot()
        previous = RecordingStrategy()
        current = RecordingStrategy()
        previous_montage = RecordingMontage()
        current_montage = RecordingMontage()
        stale_montage = RecordingMontage()
        next_montage = RecordingMontage()
        previous.set_active_montage(previous_montage)
        current.set_active_montage(current_montage)

        bot.set_active_strategy(previous)
        self.assertEqual(len(previous.get_montage_changed_listeners()), 1)
        self.assertEqual(len(previous.get_exit_listeners()), 1)
        bot.set_active_strategy(current)
        previous.set_active_montage(stale_montage)

        self.assertEqual(len(previous.get_montage_changed_listeners()), 0)
        self.assertEqual(len(previous.get_exit_listeners()), 0)
        self.assertEqual(len(current.get_exit_listeners()), 1)
        self.assertIs(bot.get_active_montage(), current_montage)

        current.set_active_montage(next_montage)
        self.assertIs(bot.get_active_montage(), next_montage)

        bot.set_active_strategy(None)
        self.assertIsNone(bot.get_active_montage())

    def test_change_notifications_use_listener_snapshot(self):
        bot = RecordingBot()
        strategy = RecordingStrategy()
        calls = []

        def clear_listeners(previous, current):
            calls.append("clear")
            bot.get_strategy_changed_listeners().clear()

        bot.add_strategy_changed_listener(clear_listeners)
        bot.add_strategy_changed_listener(lambda previous, current: calls.append("second"))

        bot.set_active_strategy(strategy)
        bot.set_active_strategy(None)

        self.assertEqual(calls, ["clear", "second"])

    def test_active_montage_notifies_on_identity_changes(self):
        bot = RecordingBot()
        first = RecordingMontage()
        second = RecordingMontage()
        changes = []
        change_listener = bot.add_montage_changed_listener(
            lambda previous, current: changes.append((previous, current))
        )

        bot.set_active_montage(first)
        bot.set_active_montage(first)
        bot.set_active_montage(second)
        bot.set_active_montage(None)

        self.assertIsNone(bot.get_active_montage())
        self.assertIsNone(bot._active_montage)
        self.assertEqual(changes, [(None, first), (first, second), (second, None)])
        self.assertIs(
            bot.get_montage_changed_listeners().get(change_listener.identifier),
            change_listener,
        )

    def test_active_montage_changes_log_names_at_debug(self):
        bot = RecordingBot()
        first = RecordingMontage(name="approach")
        second = RecordingMontage(name="punish")

        with self.assertLogs("melee.bot.base_bot", level="DEBUG") as captured:
            bot.set_active_montage(first)
            bot.set_active_montage(second)
            bot.set_active_montage(None)

        self.assertEqual(
            captured.output,
            [
                "DEBUG:melee.bot.base_bot:Active montage changed: None -> approach",
                "DEBUG:melee.bot.base_bot:Active montage changed: approach -> punish",
                "DEBUG:melee.bot.base_bot:Active montage changed: punish -> None",
            ],
        )


class PostFrameParsingTests(unittest.TestCase):
    def setUp(self):
        self.console = object.__new__(melee.Console)
        self.console._current_stage = melee.Stage.FINAL_DESTINATION
        self.console._is_teams = False
        self.console._prev_gamestate = melee.GameState()
        self.console._use_manual_bookends = False
        self.console._costumes = [0, 1, 2, 3]
        self.console._cpu_level = [1, 2, 3, 4]
        self.console._team_id = [0, 1, 0, 1]

    def post_frame_payload(self):
        payload = bytearray(0x6D)
        payload[1:5] = (0).to_bytes(4, "big", signed=True)
        payload[5] = 0
        payload[7] = melee.Character.FOX.value
        payload[8:10] = melee.Action.STANDING.value.to_bytes(2, "big")
        return payload

    def parse_post_frame(self, game_state, payload):
        self.console._Console__post_frame(game_state, payload)

    def test_nana_post_frame_preserves_pre_frame_state(self) -> None:
        game_state = melee.GameState(frame=0)
        pre_payload = bytearray(0x41)
        pre_payload[1:5] = (0).to_bytes(4, "big", signed=True)
        pre_payload[5] = 0
        pre_payload[6] = 1
        pre_payload[0x31:0x33] = (0x0100).to_bytes(2, "big")
        self.console._Console__pre_frame(game_state, pre_payload)
        nana = game_state.players[1].nana
        self.assertIsNotNone(nana)

        post_payload = self.post_frame_payload()
        post_payload[6] = 1
        post_payload[7] = melee.Character.NANA.value
        self.parse_post_frame(game_state, post_payload)

        self.assertIs(game_state.players[1].nana, nana)
        self.assertTrue(nana.controller_state.button[melee.Button.BUTTON_A])
        self.assertEqual(nana.costume, 0)
        self.assertEqual(nana.cpu_level, 1)
        self.assertEqual(nana.team_id, 0)

    def test_nana_state_is_derived_after_both_post_frames(self) -> None:
        for nana_first in (False, True):
            with self.subTest(nana_first=nana_first):
                game_state = melee.GameState(frame=0)
                leader_payload = self.post_frame_payload()
                leader_payload[7] = melee.Character.POPO.value
                nana_payload = self.post_frame_payload()
                nana_payload[6] = 1
                nana_payload[7] = melee.Character.NANA.value
                payloads = (nana_payload, leader_payload) if nana_first else (leader_payload, nana_payload)

                for payload in payloads:
                    self.parse_post_frame(game_state, payload)

                self.assertIsNone(game_state.players[1].nana_mode)
                derive_ice_climbers_state(game_state, melee.GameState(frame=-1))
                self.assertIs(
                    game_state.players[1].nana_mode,
                    NanaMode.CPU_RETURNING,
                )
                self.assertTrue(game_state.players[1].nana_belay_eligible)
                self.assertTrue(game_state.players[1].nana_squall_hammer_eligible)

    def test_defender_hitlag_flag_sets_and_clears_on_reused_player(self):
        game_state = melee.GameState(frame=0)
        payload = self.post_frame_payload()
        payload[0x27] = 0x10

        self.parse_post_frame(game_state, payload)
        self.assertTrue(game_state.players[1].is_defender_in_hitlag)

        payload[0x27] = 0
        self.parse_post_frame(game_state, payload)
        self.assertFalse(game_state.players[1].is_defender_in_hitlag)

    def test_legacy_post_frame_resets_defender_hitlag_flag(self):
        game_state = melee.GameState(
            frame=0,
            players={1: melee.PlayerState(is_defender_in_hitlag=True, is_in_hitlag=True)},
        )

        self.parse_post_frame(game_state, self.post_frame_payload()[:0x27])

        self.assertFalse(game_state.players[1].is_defender_in_hitlag)
        self.assertIsNone(game_state.players[1].is_in_hitlag)

    def test_batched_legacy_post_frame_cannot_read_hitlag_from_next_command(self):
        game = melee.GameState(frame=0)
        payload = self.post_frame_payload()[:0x27]
        payload[0] = EventType.POST_FRAME.value
        self.console._events_this_frame = []
        self.console.eventsize = {EventType.POST_FRAME.value: len(payload), EventType.GAME_END.value: 2}
        self.console._Console__handle_slippstream_events(payload + bytes([EventType.GAME_END.value, 0]), game)
        self.assertIsNone(game.players[1].is_in_hitlag)
        self.assertFalse(game.players[1].is_defender_in_hitlag)

    def test_post_frame_hitter_port_and_hitlag_roles(self):
        game = melee.GameState(frame=0)
        payload = self.post_frame_payload()
        for index, port in ((0, 1), (1, 2), (2, 3), (3, 4), (4, None), (6, None), (255, None)):
            payload[0x20] = index
            for flags in (0x30, 0x20, 0):
                with self.subTest(index=index, flags=flags):
                    payload[0x27] = flags
                    self.parse_post_frame(game, payload)
                    player = game.players[1]
                    self.assertEqual(player.last_hit_by_port, port)
                    self.assertIs(player.is_in_hitlag, flags != 0)
                    self.assertIs(player.is_defender_in_hitlag, flags == 0x30)

    def test_hurtbox_state_sets_boolean_without_countdown(self):
        for hurtbox_state, expected_invulnerable in ((0, False), (1, True), (2, True)):
            with self.subTest(hurtbox_state=hurtbox_state):
                game_state = melee.GameState(frame=0)
                payload = self.post_frame_payload()
                payload[0x34] = hurtbox_state

                self.parse_post_frame(game_state, payload)

                player = game_state.players[1]
                self.assertIs(player.invulnerable, expected_invulnerable)
                self.assertEqual(player.invulnerability_left, 0)

    def test_respawn_descent_preserves_reported_hurtbox_state(self):
        # Replay d0db14e5 reports state 0 during halo descent and state 1 only
        # after leaving the halo. The boolean must not invent a halo timer.
        game_state = melee.GameState(frame=0)
        for action, hurtbox_state, expected in (
            (melee.Action.ON_HALO_DESCENT, 0, False),
            (melee.Action.ON_HALO_WAIT, 0, False),
            (melee.Action.FALLING, 1, True),
            (melee.Action.FAIR, 0, False),
        ):
            with self.subTest(action=action, hurtbox_state=hurtbox_state):
                payload = self.post_frame_payload()
                payload[7] = melee.Character.GANONDORF.value
                payload[8:10] = action.value.to_bytes(2, "big")
                payload[0x34] = hurtbox_state
                self.parse_post_frame(game_state, payload)
                self.assertIs(game_state.players[1].invulnerable, expected)
                self.assertEqual(game_state.players[1].invulnerability_left, 0)

    def test_halo_descent_and_wait_have_independent_zero_origins(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in (12, 13):
                with self.subTest(fighter=fighter, motion=motion):
                    for raw in (0, 1, 59):
                        player = stream.step(fighter, motion, raw, air=True)
                        self.assertEqual(player.action_frame, raw + 1)
                        self.assertFalse(player.invulnerable)
                        self.assertEqual(player.invulnerability_left, 0)
        for fighter, after_59 in ((17, 0), (12, 60), (23, 60)):
            for raw in (59, after_59, after_59 + 1):
                self.assertEqual(stream.step(fighter, 13, raw, air=True).action_frame, raw + 1)
        self.assertEqual(stream.step(17, 17, 0.370291).action_frame, 0)
        self.assertEqual(stream.step(17, 0, -1).action_frame, -1)

    def test_entry_fall_landing_and_standing_preserve_repeats_and_skips(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in (323, 29, 42, 14):
                with self.subTest(fighter=fighter, motion=motion):
                    self.assertEqual(stream.step(fighter, motion, 0).action_frame, 1)
        for fighter, motion, raw, expected in (
            (19, 323, (0, 1, 9, 10, 10), (1, 2, 10, 11, 11)),
            (19, 29, (6, 7, 0, 1), (7, 8, 1, 2)),
            (9, 29, (0, 1, 3, 5, 7, 1), (1, 2, 4, 6, 8, 2)),
            (19, 42, (0, 1, 2, 3), (1, 2, 3, 4)),
            (19, 14, (0, 1, 2), (1, 2, 3)),
        ):
            with self.subTest(fighter=fighter, motion=motion):
                self.assertEqual(tuple(stream.step(fighter, motion, n).action_frame for n in raw), expected)
        for motion in (322, 324):
            self.assertEqual(stream.step(19, motion, -1).action_frame, -1)

    def test_air_dodge_advances_on_entry_but_special_landing_restarts_at_zero(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            with self.subTest(fighter=fighter):
                self.assertEqual(stream.step(fighter, 236, 1, air=True).action_frame, 1)
                self.assertEqual(
                    [stream.step(fighter, 43, raw).action_frame for raw in (0, 3.01, 6.02, 27.09)],
                    [1, 4, 7, 28],
                )
                self.assertEqual([stream.step(fighter, 43, raw).action_frame for raw in (0, 0.7525, 1.505)], [1, 1, 2])

    def test_dk_cargo_squat_jump_fall_and_landing_freeze_at_one(self) -> None:
        stream = CounterStream()
        for motion in (356, 357, 358, 359):
            with self.subTest(motion=motion):
                self.assertEqual(
                    [stream.step(3, motion, 0, air=motion in (357, 358)).action_frame for _ in range(3)],
                    [1, 1, 1],
                )
        self.assertEqual(stream.step(3, 360, 0).action_frame, 0)
        for fighter, expected in ((1, (1, 1)), (13, (2, 1)), (18, (2, 2))):
            with self.subTest(fighter=fighter):
                self.assertEqual(tuple(stream.step(fighter, m, 1).action_frame for m in (357, 359)), expected)

    def test_shouldered_walk_and_turn_restart_independently_of_the_carrier(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in (267, 268, 270):
                with self.subTest(fighter=fighter, motion=motion):
                    self.assertEqual(
                        [stream.step(fighter, motion, raw).action_frame for raw in (0, 1, 1, 2)],
                        [1, 2, 2, 3],
                    )
            for motion in (269, 271, 272, 273, 274):
                with self.subTest(fighter=fighter, motion=motion):
                    self.assertEqual(
                        [stream.step(fighter, motion, raw).action_frame for raw in (0, 1, 2)],
                        [0, 1, 2],
                    )
        self.assertEqual([stream.step(1, 268, raw).action_frame for raw in (33, 34, 0, 1)], [34, 35, 1, 2])

    def test_shouldered_wait_preserves_advanced_entry_and_wrap(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            with self.subTest(fighter=fighter):
                for first in (0, 1):
                    stream.step(fighter, 270, 10)
                    raw = (first, first + 1, 12.5, 12.5, 49, 0)
                    self.assertEqual(
                        [stream.step(fighter, 266, t).action_frame for t in raw],
                        [first + 1, first + 2, 13, 13, 50, 1],
                    )

    def test_cargo_throw_transfers_and_fractional_throws_keep_the_supplied_clock(self) -> None:
        stream = CounterStream()
        for ground in range(361, 365):
            air = ground + 4
            for motion, raw in ((ground, 1), (ground, 7), (air, 7), (air, 8), (ground, 8)):
                with self.subTest(motion=motion, raw=raw):
                    self.assertEqual(stream.step(3, motion, raw, air=motion == air).action_frame, raw)
        for fighter, motion in ((18, 219), (18, 221), (3, 239), (3, 241)):
            with self.subTest(fighter=fighter, motion=motion):
                self.assertEqual(
                    [
                        stream.step(fighter, motion, raw).action_frame
                        for raw in (0.877193, 1.754386, 7.017544, 7.894737)
                    ],
                    [0, 1, 7, 7],
                )

    def test_common_shield_release_and_stun_restart_without_advancing(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            if fighter == melee.Character.YOSHI.value:
                continue
            for motion, counters, expected in (
                (180, (0, 1, 2), [1, 2, 3]),
                (181, (0, 0, 0, 3.322314, 6.644628), [1, 1, 1, 4, 7]),
            ):
                with self.subTest(fighter=fighter, motion=motion):
                    self.assertEqual([stream.step(fighter, motion, raw).action_frame for raw in counters], expected)

    def test_guard_sentinels_and_ground_dodges_do_not_share_the_release_clock(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            with self.subTest(fighter=fighter):
                for motion in (233, 234, 235):
                    self.assertEqual(stream.step(fighter, motion, 1).action_frame, 1)
                if fighter == melee.Character.YOSHI.value:
                    for motion, raw, expected in ((341, 1, 1), (342, -1, -1), (343, 0, 1), (345, 1, 1)):
                        self.assertEqual(stream.step(fighter, motion, raw).action_frame, expected)
                else:
                    for motion, raw in ((178, -1), (179, -1), (182, -1), (182, -2)):
                        self.assertEqual(stream.step(fighter, motion, raw).action_frame, raw)

    def test_common_jumps_restart_independently_of_jump_squat(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in (24, 25, 26, 27, 28, 32):
                if (motion in (27, 28) and fighter in (4, 15)) or (motion == 28 and fighter == 14):
                    continue
                with self.subTest(fighter=fighter, motion=motion):
                    self.assertEqual(
                        [stream.step(fighter, motion, raw, air=motion != 24).action_frame for raw in (0, 1, 1, 3)],
                        [1, 2, 2, 4],
                    )

    def test_run_ledge_wait_and_tumble_use_animation_time_not_entry_age(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in (21, 253, 38):
                with self.subTest(fighter=fighter, motion=motion):
                    self.assertEqual(
                        [stream.step(fighter, motion, t, air=motion != 21).action_frame for t in (0, 1, 7, 0)],
                        [1, 2, 8, 1],
                    )
        for fighter in (9, 19):
            self.assertEqual(stream.step(fighter, 20, 1).action_frame, 1)
            self.assertEqual(stream.step(fighter, 252, 1, air=True).action_frame, 1)
            self.assertEqual(stream.step(fighter, 17, 0.5).action_frame, 0)
            self.assertEqual(
                [stream.step(fighter, 21, t).action_frame for t in (7.5, 19.57143, 0.047621, 0.523811)],
                [8, 20, 1, 1],
            )

    def test_frame_index_normalization_includes_nana(self) -> None:
        game_state = melee.GameState(frame=0)
        payload = self.post_frame_payload()
        payload[7] = melee.Character.POPO.value
        payload[8:10] = melee.Action.LANDING.value.to_bytes(2, "big")
        payload[0x22:0x26] = np.asarray([4.0], dtype=">f4").tobytes()
        self.parse_post_frame(game_state, payload)

        payload[6] = 1
        payload[7] = melee.Character.NANA.value
        self.parse_post_frame(game_state, payload)
        self.console.zero_indices = {
            melee.Character.POPO.value: {melee.Action.LANDING.value},
            melee.Character.NANA.value: {melee.Action.LANDING.value},
        }

        self.console._Console__fixframeindexing(game_state)

        popo = game_state.players[1]
        self.assertEqual(popo.action_frame, 5)
        self.assertIsNotNone(popo.nana)
        self.assertEqual(popo.nana.action_frame, 5)
        frame_data = melee.FrameData()
        popo_state = CharacterState(game_state, 1, frame_data=frame_data)
        nana_state = popo_state.get_nana()
        self.assertTrue(popo_state.can_jump())
        self.assertIsNotNone(nana_state)
        self.assertTrue(nana_state.can_jump())

    def test_capture_wait_transitions_keep_the_same_animation_clock(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in (218, 224, 225, 227, 228, 229, 230):
                with self.subTest(fighter=fighter, motion=motion):
                    for raw in (0, 1, 1, 3, 11, 0):
                        self.assertEqual(stream.step(fighter, motion, raw).action_frame, raw + 1)
            for motion in (223, 226):
                for raw in (1, 2):
                    self.assertEqual(stream.step(fighter, motion, raw).action_frame, raw)
        for fighter in range(27):
            with self.subTest(transfer=fighter):
                for motion in (224, 227, 224, 225, 228, 225):
                    self.assertEqual(stream.step(fighter, motion, 6).action_frame, 7)

    def test_grab_clocks_keep_pull_time_and_restart_wait_and_pummel(self) -> None:
        console = melee.Console(is_dolphin=False, path="test_artifacts/test_game_2.slp", allow_old_version=True)
        for character in melee.Character:
            player = melee.PlayerState(character=character)
            state = melee.GameState(players={1: player})
            for action in range(212, 218):
                with self.subTest(character=character, action=action):
                    player.action = melee.Action(action)
                    zero_based = character.value in range(27)
                    for raw in (0, 7, 7, 10, 17, 29, 0, 44):
                        player.action_frame = raw
                        console._Console__fixframeindexing(state)
                        self.assertEqual(player.action_frame, raw + int(zero_based))

    def test_climbers_use_independent_counters_on_the_common_jab_and_grab_paths(self) -> None:
        console = melee.Console(is_dolphin=False, path="test_artifacts/test_game_2.slp", allow_old_version=True)
        popo = melee.PlayerState(character=melee.Character.POPO)
        nana = melee.PlayerState(character=melee.Character.NANA)
        popo.nana = nana
        state = melee.GameState(players={1: popo})
        for action in (45, 212, 213, 214, 215, 216, 217):
            with self.subTest(action=action):
                popo.action = nana.action = melee.Action(action)
                popo.action_frame, nana.action_frame = 6, 8
                console._Console__fixframeindexing(state)
                self.assertEqual((popo.action_frame, nana.action_frame), (7, 9))

    def test_ground_side_special_detection_restarts_only_the_activated_counter(self) -> None:
        console = melee.Console(is_dolphin=False, path="test_artifacts/test_game_1.slp")
        for character in (melee.Character.CPTFALCON, melee.Character.GANONDORF):
            player = melee.PlayerState(character=character)
            state = melee.GameState(players={1: player})
            for action, raw, expected in (
                (349, (1, 34), (1, 34)),
                (350, (0, 1, 2, 3, 3, 7, 8), (1, 2, 3, 4, 4, 8, 9)),
                (351, (1, 18), (1, 18)),
                (352, (0, 3), (0, 3)),
            ):
                with self.subTest(character=character, action=action):
                    player.action = melee.Action(action)
                    observed = []
                    for counter in raw:
                        player.action_frame = counter
                        console._Console__fixframeindexing(state)
                        observed.append(player.action_frame)
                    self.assertEqual(tuple(observed), expected)

    def test_missed_tech_bounces_and_waits_have_different_origins(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for bounce, wait in ((183, 184), (191, 192)):
                with self.subTest(fighter=fighter, bounce=bounce):
                    self.assertEqual(
                        [stream.step(fighter, bounce, raw).action_frame for raw in (0, 1, 25)], [1, 2, 26]
                    )
                    self.assertEqual(
                        [stream.step(fighter, wait, raw).action_frame for raw in (1, 2, 0, 1)], [1, 2, 0, 1]
                    )

    def test_common_down_stand_starts_at_one_for_both_orientations(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in (186, 194):
                with self.subTest(fighter=fighter, motion=motion):
                    counters = [stream.step(fighter, motion, raw).action_frame for raw in (0, 1, 1, 9)]
                    self.assertEqual(counters, [1, 2, 2, 10])

    def test_giant_punch_start_loop_cancel_and_release_use_separate_clocks(self) -> None:
        stream = CounterStream()
        for ground, start in ((369, 1), (370, 0), (371, 0), (372, 1), (373, 1)):
            for air in (False, True):
                with self.subTest(ground=ground, air=air):
                    for raw, airborne in ((start, air), (5, air), (5, not air), (6, not air)):
                        player = stream.step(3, ground + 5 * airborne, raw, air=airborne)
                        self.assertEqual(player.action_frame, raw + 1 - start)
        for motion in (370, 375):
            with self.subTest(motion=motion):
                counters = [stream.step(3, motion, raw, air=motion == 375).action_frame for raw in (10, 11, 0, 1)]
                self.assertEqual(counters, [11, 12, 1, 2])

    def test_cutter_landing_and_frozen_stone_do_not_share_their_startup_origin(self) -> None:
        stream = CounterStream()
        for motion, raw, expected in (
            (385, 1, 1), (389, 1, 1), (390, 0, 1), (390, 1, 2), (390, 33, 34),
            (391, 0, 1), (388, 0, 1), (388, 5, 6), (392, 6, 7), (388, 7, 8),
            (396, 1, 1), (397, 0, 1), (397, 0, 1), (394, 0, 1), (394, 0, 1),
        ):
            with self.subTest(motion=motion, raw=raw):
                player = stream.step(4, motion, raw, air=motion not in (385, 388, 394))
                self.assertEqual(player.action_frame, expected)

    def test_inhale_starts_at_one_then_wraps_the_zero_based_loop(self) -> None:
        stream = CounterStream()
        for start in (353, 371):
            air = start == 371
            for raw in (1, 17, 19):
                self.assertEqual(stream.step(4, start, raw, air=air).action_frame, raw)
            for raw in (0, 1, 2, 17, 0, 1, 2):
                self.assertEqual(stream.step(4, start + 1, raw, air=air).action_frame, raw + 1)
        self.assertEqual(stream.step(4, 354, 3).action_frame, 4)

    def test_brake_reversal_and_ledge_movement_keep_their_clocks(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in (19, 23, 40, 245, 251):
                with self.subTest(fighter=fighter, motion=motion):
                    for raw in (0, 1, 2):
                        self.assertEqual(stream.step(fighter, motion, raw).action_frame, raw + 1)
            with self.subTest(reversal=fighter):
                for motion in (23, 19):
                    self.assertEqual(stream.step(fighter, motion, 11).action_frame, 12)
        for fighter, motion in ((3, 16), (16, 17)):
            self.assertEqual(stream.step(fighter, motion, 0).action_frame, 0)

    def test_sleep_and_bind_preserve_wait_wrap_and_repeated_keys(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            for motion in (297, 298, 299, 300):
                with self.subTest(fighter=fighter, motion=motion):
                    for raw in (0, 1, 1, 2):
                        self.assertEqual(stream.step(fighter, motion, raw).action_frame, raw + 1)
            with self.subTest(wrap=fighter):
                for raw in (109, 0, 1):
                    self.assertEqual(stream.step(fighter, 298, raw).action_frame, raw + 1)

    def test_reaction_clocks_do_not_shift_unrelated_aliases(self) -> None:
        stream = CounterStream()
        for fighter, motions in (
            (2, (6, 7, 203)), (16, (6, 7)), (20, (203, 247, 249)),
            (3, (238, 249)), (13, (264,)), (15, (326, 345)), (11, (365,)),
        ):
            for motion in motions:
                with self.subTest(fighter=fighter, motion=motion):
                    for raw in (0, 0, 2, 4):
                        self.assertEqual(stream.step(fighter, motion, raw).action_frame, raw + 1)
        for fighter, motion in ((15, 325), (10, 365), (1, 365), (0, 345)):
            self.assertEqual(stream.step(fighter, motion, 1).action_frame, 1)

    def test_platform_drop_starts_at_one_for_every_fighter(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            with self.subTest(fighter=fighter):
                for raw in (0, 1, 1, 3, 21, 0):
                    self.assertEqual(stream.step(fighter, 244, raw, air=True).action_frame, raw + 1)

    def test_puff_platform_drop_and_helpless_fall_use_their_own_clocks(self) -> None:
        stream = CounterStream()
        for raw in range(22):
            self.assertEqual(stream.step(15, 244, raw, air=True).action_frame, raw + 1)
        for end in (360, 361):
            self.assertEqual(stream.step(15, end, 31, air=True).action_frame, 32)
            for raw in (0, 1, 2, 7, 0, 1):
                self.assertEqual(stream.step(15, 35, raw, air=True).action_frame, raw + 1)

    def test_rollout_freezes_at_one_and_advances_only_on_startup_and_end(self) -> None:
        stream = CounterStream()
        for motion in (346, 347, 354, 355):
            for raw in (1, 2, 15):
                self.assertEqual(stream.step(15, motion, raw, air=motion >= 354).action_frame, raw)
        for route in ((348, 349, 350, 351, 359, 351, 350, 358), (356, 357, 358, 350, 362)):
            for motion in route:
                with self.subTest(motion=motion):
                    for _ in range(3):
                        self.assertEqual(stream.step(15, motion, 0, air=motion >= 354).action_frame, 1)
        for ground, air in ((352, 360), (353, 361)):
            for start, carry in ((ground, air), (air, ground)):
                for motion, raw in ((start, 0), (start, 1), (carry, 2), (carry, 2), (carry, 31)):
                    with self.subTest(motion=motion, raw=raw):
                        self.assertEqual(stream.step(15, motion, raw, air=motion == air).action_frame, raw + 1)

    def test_shadow_ball_preserves_charge_time_through_promotion_and_wrap(self) -> None:
        stream = CounterStream()
        for loop in (342, 347):
            with self.subTest(loop=loop):
                air = loop == 347
                self.assertEqual(stream.step(16, loop - 1, 1, air=air).action_frame, 1)
                for raw in range(7):
                    self.assertEqual(stream.step(16, loop, raw, air=air).action_frame, raw + 1)
                for raw in (7, 7, 0, 1, 2):
                    self.assertEqual(stream.step(16, loop + 1, raw, air=air).action_frame, raw + 1)
                other_full = 343 if air else 348
                self.assertEqual(stream.step(16, other_full, 3, air=not air).action_frame, 4)

    def test_peach_bomber_jump_restarts_at_zero_but_parasol_advances_on_entry(self) -> None:
        stream = CounterStream()
        for startup in (354, 357):
            self.assertEqual(stream.step(9, startup, 1, air=startup == 357).action_frame, 1)
            for raw in (0, 1, 9, 10, 24):
                self.assertEqual(stream.step(9, 360, raw, air=True).action_frame, raw + 1)
        for motion in (361, 363, 369):
            self.assertEqual(stream.step(9, motion, 1, air=motion != 361).action_frame, 1)

    def test_pk_thunder_body_clock_survives_changes_of_surface(self) -> None:
        stream = CounterStream()
        for raw in (0, 1, 8, 9, 35, 36):
            for motion in (361, 365, 361):
                actor = stream.step(8, motion, raw, air=motion == 365)
                self.assertEqual(actor.action_frame, raw + 1)

    def test_fox_and_falco_launch_clocks_continue_off_the_ground(self) -> None:
        stream = CounterStream()
        for character, duration in ((melee.Character.FOX, 30), (melee.Character.FALCO, 22)):
            for ground_frames in (0, 6, duration):
                with self.subTest(character=character, ground_frames=ground_frames):
                    for raw in range(duration):
                        air = raw >= ground_frames
                        player = stream.step(character.value, 356 if air else 355, raw, air=air)
                        self.assertEqual(player.action_frame, raw + 1)

    def test_skull_bash_and_green_missile_keep_release_time_in_flight(self) -> None:
        stream = CounterStream()
        for fighter, releases, flight, last in (
            (12, (347, 352), 350, 39), (23, (347, 352), 350, 39), (17, (347, 348, 353, 354), 351, 43),
        ):
            for release in releases:
                with self.subTest(fighter=fighter, release=release):
                    for raw in range(last + 1):
                        action = release if raw < 4 else flight
                        player = stream.step(fighter, action, raw, air=raw >= 4 or release >= 352)
                        self.assertEqual(player.action_frame, raw + 1)

    def test_packaged_action_frame_origins_start_at_one(self) -> None:
        console = melee.Console(is_dolphin=False, path="test_artifacts/test_game_1.slp")
        data = melee.FrameData()
        for character, action, raw_start, raw_active, last_public in (
            (melee.Character.MARTH, 45, 0, 4, 9),
            (melee.Character.MARTH, 212, 0, 6, 8),
            (melee.Character.MARTH, 214, 0, 9, 11),
            (melee.Character.DK, 212, 0, 7, 9),
            (melee.Character.DK, 214, 0, 9, 11),
            (melee.Character.DK, 384, 0, 5, 18),
            (melee.Character.LUIGI, 264, 0, 45, 46),
            (melee.Character.FOX, 44, 1, 2, 3),
            (melee.Character.FOX, 45, 0, 2, 4),
            (melee.Character.FALCO, 45, 0, 2, 4),
            (melee.Character.CPTFALCON, 45, 0, 4, 7),
            (melee.Character.CPTFALCON, 46, 0, 5, 12),
            (melee.Character.MARTH, 358, 1, 6, 8),
            (melee.Character.MARTH, 363, 0, 14, 18),
            (melee.Character.PEACH, 45, 0, 2, 4),
            (melee.Character.PEACH, 212, 0, 6, 8),
            (melee.Character.PEACH, 214, 0, 6, 8),
            (melee.Character.ZELDA, 212, 0, 11, 13),
            (melee.Character.ZELDA, 214, 0, 11, 13),
            (melee.Character.MARIO, 46, 0, 4, 9),
            (melee.Character.NANA, 45, 0, 4, 7),
            (melee.Character.YOSHI, 212, 0, 17, 23),
            (melee.Character.YOSHI, 214, 0, 10, 16),
            (melee.Character.ROY, 349, 1, 6, 8),
            (melee.Character.ROY, 352, 0, 12, 17),
            (melee.Character.YOSHI, 65, 1, 3, 33),
        ):
            with self.subTest(character=character, action=action):
                state = melee.GameState()
                player = melee.PlayerState()
                player.character = character
                player.action = melee.Action(action)
                state.players[1] = player
                for raw, expected in ((raw_start, 1), (raw_active, 1 + raw_active - raw_start)):
                    player.action_frame = raw
                    console._Console__fixframeindexing(state)
                    self.assertEqual(player.action_frame, expected)
                self.assertEqual(data.first_hitbox_frame(character, player.action), player.action_frame)
                self.assertEqual(data.last_hitbox_frame(character, player.action), last_public)


class IceClimbersStateDerivationTests(unittest.TestCase):
    def pair(
        self,
        frame: int,
        distance: float,
        *,
        mode: NanaMode | None = None,
        nana_action: melee.Action = melee.Action.STANDING,
        nana_hitlag: int = 0,
        nana_defender_hitlag: bool = False,
        nana_hitstun: int = 0,
        nana_speed_x: float = 0.0,
    ) -> melee.GameState:
        return melee.GameState(
            frame=frame,
            players={
                1: melee.PlayerState(
                    character=melee.Character.POPO,
                    position=melee.Position(x=0.0, y=0.0),
                    on_ground=True,
                    nana_mode=mode,
                    nana=melee.PlayerState(
                        character=melee.Character.NANA,
                        position=melee.Position(x=distance, y=0.0),
                        action=nana_action,
                        on_ground=True,
                        hitlag_left=nana_hitlag,
                        is_defender_in_hitlag=nana_defender_hitlag,
                        hitstun_frames_left=nana_hitstun,
                        speed_ground_x_self=nana_speed_x,
                    ),
                )
            },
        )

    def test_constants_match_ntsc_102_engine_and_dat_values(self) -> None:
        self.assertEqual(NANA_FOLLOW_DISTANCE, 25.0)
        self.assertEqual(NANA_FOLLOW_MAX_RELATIVE_SPEED, 0.47)
        self.assertEqual(NANA_BELAY_RADIUS, 60.0)
        self.assertEqual(NANA_SQUALL_HAMMER_RADIUS, 20.0)

    def test_follower_entry_uses_strict_distance_and_relative_speed(self) -> None:
        entering_distance = NANA_FOLLOW_DISTANCE - 0.01
        previous = self.pair(
            9,
            entering_distance,
            mode=NanaMode.CPU_RETURNING,
        )
        entering = self.pair(10, entering_distance)
        derive_ice_climbers_state(entering, previous)
        self.assertIs(entering.players[1].nana_mode, NanaMode.FOLLOWER)

        previous = self.pair(9, NANA_FOLLOW_DISTANCE, mode=NanaMode.CPU_RETURNING)
        at_boundary = self.pair(10, NANA_FOLLOW_DISTANCE)
        derive_ice_climbers_state(at_boundary, previous)
        self.assertIs(at_boundary.players[1].nana_mode, NanaMode.CPU_RETURNING)

        previous = self.pair(
            9,
            entering_distance - NANA_FOLLOW_MAX_RELATIVE_SPEED - 0.01,
            mode=NanaMode.CPU_RETURNING,
        )
        too_fast = self.pair(10, entering_distance)
        derive_ice_climbers_state(too_fast, previous)
        self.assertIs(too_fast.players[1].nana_mode, NanaMode.CPU_RETURNING)

    def test_follower_entry_uses_position_delta_not_partial_speed_fields(self) -> None:
        distance = NANA_FOLLOW_DISTANCE - 0.01
        previous = self.pair(9, distance, mode=NanaMode.CPU_RETURNING)
        current = self.pair(10, distance, nana_speed_x=10.0)

        derive_ice_climbers_state(current, previous)

        self.assertIs(current.players[1].nana_mode, NanaMode.FOLLOWER)

    def test_follower_exit_preserves_engine_hysteresis_boundary(self) -> None:
        previous = self.pair(9, 24.0, mode=NanaMode.FOLLOWER)
        at_boundary = self.pair(10, NANA_FOLLOW_DISTANCE)
        derive_ice_climbers_state(at_boundary, previous)
        self.assertIs(at_boundary.players[1].nana_mode, NanaMode.FOLLOWER)

        outside = self.pair(10, NANA_FOLLOW_DISTANCE + 0.01)
        derive_ice_climbers_state(outside, previous)
        self.assertIs(outside.players[1].nana_mode, NanaMode.CPU_RETURNING)

        up_b = self.pair(10, 10.0, nana_action=melee.Action(361))
        derive_ice_climbers_state(up_b, previous)
        self.assertIs(up_b.players[1].nana_mode, NanaMode.CPU_RETURNING)

    def test_frame_gap_does_not_reuse_stale_follower_mode(self) -> None:
        previous = self.pair(9, 24.0, mode=NanaMode.FOLLOWER)
        after_gap = self.pair(11, NANA_FOLLOW_DISTANCE)
        derive_ice_climbers_state(after_gap, previous)
        self.assertIs(after_gap.players[1].nana_mode, NanaMode.CPU_RETURNING)

    def test_partner_eligibility_uses_strict_normal_scale_radii(self) -> None:
        previous = self.pair(9, 100.0, mode=NanaMode.CPU_RETURNING)
        within_squall = self.pair(10, math.sqrt(399.999))
        derive_ice_climbers_state(within_squall, previous)
        self.assertTrue(within_squall.players[1].nana_belay_eligible)
        self.assertTrue(within_squall.players[1].nana_squall_hammer_eligible)

        at_squall = self.pair(10, NANA_SQUALL_HAMMER_RADIUS)
        derive_ice_climbers_state(at_squall, previous)
        self.assertTrue(at_squall.players[1].nana_belay_eligible)
        self.assertFalse(at_squall.players[1].nana_squall_hammer_eligible)

        at_belay = self.pair(10, NANA_BELAY_RADIUS)
        derive_ice_climbers_state(at_belay, previous)
        self.assertFalse(at_belay.players[1].nana_belay_eligible)

    def test_belay_rejects_observable_nana_hitlag(self) -> None:
        previous = self.pair(9, 100.0, mode=NanaMode.CPU_RETURNING)
        for current in (
            self.pair(10, 10.0, nana_hitlag=1),
            self.pair(10, 10.0, nana_defender_hitlag=True),
        ):
            with self.subTest(nana=current.players[1].nana):
                derive_ice_climbers_state(current, previous)
                self.assertFalse(current.players[1].nana_belay_eligible)
                self.assertTrue(current.players[1].nana_squall_hammer_eligible)

    def test_partner_eligibility_does_not_invent_motion_state_gate(self) -> None:
        previous = self.pair(9, 100.0, mode=NanaMode.CPU_RETURNING)
        current = self.pair(10, 10.0, nana_action=melee.Action.NEUTRAL_ATTACK_1)

        derive_ice_climbers_state(current, previous)

        self.assertTrue(current.players[1].nana_belay_eligible)
        self.assertTrue(current.players[1].nana_squall_hammer_eligible)

    def test_console_advances_derivation_only_for_completed_game_frames(self) -> None:
        console = object.__new__(melee.Console)
        previous = self.pair(9, 24.0, mode=NanaMode.FOLLOWER)
        current = self.pair(10, NANA_FOLLOW_DISTANCE)
        console._prev_gamestate = previous
        console._events_this_frame = []

        console._Console__accept_completed_frame(current)

        self.assertIs(console._prev_gamestate, previous)
        self.assertIsNone(current.players[1].nana_mode)

        console._events_this_frame = [EventType.FRAME_BOOKEND]
        console._Console__accept_completed_frame(current)

        self.assertIs(console._prev_gamestate, current)
        self.assertIs(current.players[1].nana_mode, NanaMode.FOLLOWER)

        manual = self.pair(11, NANA_FOLLOW_DISTANCE)
        console._events_this_frame = []
        console._Console__accept_completed_frame(manual, manual_frame_ended=True)

        self.assertIs(console._prev_gamestate, manual)
        self.assertIs(manual.players[1].nana_mode, NanaMode.FOLLOWER)

    def test_incomplete_follower_frame_leaves_derivation_unavailable(self) -> None:
        gamestate = melee.GameState(
            frame=10,
            players={
                1: melee.PlayerState(
                    character=melee.Character.POPO,
                    nana=melee.PlayerState(),
                    nana_mode=NanaMode.FOLLOWER,
                    nana_belay_eligible=True,
                    nana_squall_hammer_eligible=True,
                )
            },
        )

        derive_ice_climbers_state(gamestate, melee.GameState(frame=9))

        self.assertIsNone(gamestate.players[1].nana_mode)
        self.assertIsNone(gamestate.players[1].nana_belay_eligible)
        self.assertIsNone(gamestate.players[1].nana_squall_hammer_eligible)

    def test_non_finite_geometry_leaves_derivation_unavailable(self) -> None:
        previous = self.pair(9, 24.0, mode=NanaMode.FOLLOWER)

        for distance in (math.nan, math.inf, -math.inf):
            with self.subTest(distance=distance):
                current = self.pair(10, distance)
                derive_ice_climbers_state(current, previous)

                self.assertIsNone(current.players[1].nana_mode)
                self.assertIsNone(current.players[1].nana_belay_eligible)
                self.assertIsNone(current.players[1].nana_squall_hammer_eligible)


class SLPFile(unittest.TestCase):
    """
    Test cases that can be run automatically in the Github cloud environment
    In particular, there are no live dolphin tests here.
    """

    def test_read_file(self):
        """
        Load and parse SLP file
        """
        console = melee.Console(
            is_dolphin=False,
            allow_old_version=False,
            path="test_artifacts/test_game_1.slp",
        )
        self.assertTrue(console.connect())
        framecount = 0
        while True:
            gamestate = console.step()
            framecount += 1
            if gamestate is None:
                self.assertEqual(framecount, 1039)
                break
            if gamestate.frame == -123:
                self.assertEqual(console.slp_version_tuple, (3, 6, 1))
                self.assertEqual(gamestate.players[1].character.value, 1)
                self.assertEqual(gamestate.players[2].character.value, 1)
            if 46 <= gamestate.frame <= 49:
                fox = gamestate.players[2]
                expected = ((236, 1), (43, 1), (43, 4), (43, 7))
                self.assertEqual((fox.action.value, fox.action_frame), expected[gamestate.frame - 46])
            if gamestate.frame == 297:
                self.assertEqual(gamestate.players[1].action.value, 0)
                self.assertEqual(gamestate.players[2].action.value, 27)
                self.assertEqual(int(gamestate.players[1].percent), 17)
                self.assertEqual(gamestate.players[2].percent, 0)
            if gamestate.frame == 666:
                victim, attacker = gamestate.players[1], gamestate.players[2]
                self.assertEqual(victim.last_hit_by_port, 2)
                self.assertIsNone(attacker.last_hit_by_port)
                self.assertTrue(victim.is_defender_in_hitlag)
                self.assertFalse(attacker.is_defender_in_hitlag)
                for player in (attacker, victim):
                    self.assertTrue(player.is_in_hitlag)
                    self.assertEqual(player.hitlag_left, 0)

    def test_aerial_landing_clocks_are_normalized_once_before_rate_skips(self):
        console = melee.Console(is_dolphin=False, path="test_artifacts/test_game_1.slp")
        for fighter in range(27):
            actions = (350, 71, 351, 352, 74) if fighter == 24 else range(70, 75)
            for action in actions:
                with self.subTest(fighter=fighter, action=action):
                    player = melee.PlayerState(character=melee.Character(fighter), action=melee.Action(action))
                    if fighter == 10:
                        player.nana = melee.PlayerState(character=melee.Character.NANA, action=player.action)
                    state = melee.GameState(players={1: player})
                    for raw in (0, 1, 1, 3):
                        player.action_frame = raw
                        if player.nana:
                            player.nana.action_frame = raw
                        console._Console__fixframeindexing(state)
                        self.assertEqual(player.action_frame, raw + 1)
                        if player.nana:
                            self.assertEqual(player.nana.action_frame, raw + 1)
        for fighter, action in ((24, 70), (24, 72), (24, 73), (9, 345), (0, 350), (0, 352)):
            self.assertNotIn(action, console.zero_indices[fighter])

    def test_replay_animation_origins_preserve_rate_freeze_wrap_and_fraction(self):
        console = melee.Console(is_dolphin=False, allow_old_version=True, path="test_artifacts/test_game_2.slp")
        self.assertTrue(console.connect())
        self.addCleanup(console.stop)
        entries = {
            (3, 35): 1, (3, 43): 5, (3, 71): 2, (3, 72): 1, (3, 74): 3,
            (3, 180): 4, (3, 181): 3, (3, 216): 2, (3, 224): 2,
            (3, 351): 1, (3, 356): 2, (3, 358): 2, (18, 72): 3, (18, 216): 2,
        }
        observed = dict.fromkeys(entries, 0)
        previous = {}
        witnesses = {
            # (game frame, port): (raw action ID, public animation frame)
            (19, 2): (43, 1), (20, 2): (43, 4), (21, 2): (43, 7),
            (1307, 2): (43, 1), (1308, 2): (43, 1), (1309, 2): (43, 2),
            (19, 3): (43, 1), (898, 3): (72, 1), (899, 3): (72, 3),
            (934, 2): (356, 1), (937, 2): (356, 1), (938, 2): (358, 1), (941, 2): (358, 1),
            (148, 2): (224, 1), (915, 3): (227, 2), (1119, 3): (227, 2),
            (140, 3): (212, 1), (146, 3): (212, 7), (147, 3): (213, 8), (148, 3): (216, 1),
            (2808, 3): (214, 1), (2817, 3): (214, 10), (2818, 3): (215, 11), (2819, 3): (216, 1),
            (1110, 2): (212, 1), (1117, 2): (212, 8), (1118, 2): (213, 9), (1119, 2): (216, 1),
            (904, 2): (214, 1), (913, 2): (214, 10), (914, 2): (215, 11), (915, 2): (216, 1),
            (1103, 2): (181, 1), (1104, 2): (181, 4),
            (1766, 2): (91, 1), (1784, 2): (91, 15), (1785, 2): (91, 0), (1786, 2): (91, 1),
            (2424, 3): (91, 1), (2443, 3): (91, 0),
            (149, 2): (241, 0), (149, 3): (221, 0), (150, 3): (221, 1),
            (2849, 2): (239, 0), (2849, 3): (219, 0), (2954, 2): (182, -2),
        }
        while (state := console.step()) is not None:
            for port, player in state.players.items():
                key = player.character.value, player.action.value
                if key in entries and previous.get(port) != key:
                    self.assertEqual(player.action_frame, 1, (key, state.frame))
                    observed[key] += 1
                previous[port] = key
                witness = witnesses.pop((state.frame, port), None)
                if witness is not None:
                    self.assertEqual((player.action.value, player.action_frame), witness, (state.frame, port))
        self.assertEqual(observed, entries)
        self.assertFalse(witnesses)

    def test_read_old_file(self):
        """
        Load and parse old SLP file
        """
        console = melee.Console(
            is_dolphin=False,
            allow_old_version=True,
            path="test_artifacts/test_game_2.slp",
        )
        self.assertTrue(console.connect())
        framecount = 0
        while True:
            gamestate = console.step()
            framecount += 1
            if gamestate is None:
                self.assertEqual(framecount, 3840)
                break
            if gamestate.frame == -123:
                self.assertEqual(console.slp_version_tuple, (2, 0, 1))
                self.assertEqual(gamestate.players[2].character.value, 3)
                self.assertEqual(gamestate.players[3].character.value, 18)
            if gamestate.frame == 301:
                self.assertEqual(gamestate.players[2].action.value, 88)
                self.assertEqual(gamestate.players[3].action.value, 56)
                self.assertEqual(int(gamestate.players[2].percent), 25)
                self.assertEqual(gamestate.players[3].percent, 0)

    def test_framedata(self):
        """
        Test that frame and stage data retreive correctly
        """
        framedata = melee.FrameData()
        self.assertTrue(framedata.is_attack(melee.Character.FALCO, melee.Action.DAIR))
        self.assertFalse(framedata.is_attack(melee.Character.FALCO, melee.Action.STANDING))
        self.assertTrue(
            framedata.is_bmove(
                melee.Character.FOX,
                melee.Action.LASER_GUN_PULL,
            )
        )
        self.assertFalse(
            framedata.is_bmove(
                melee.Character.FOX,
                melee.UnknownAnimation(0x777),
            )
        )

    def test_character_data_has_ntsc_102_normal_landing_lag(self) -> None:
        framedata = melee.FrameData()
        expected_exceptions = {
            melee.Character.PICHU: 2,
            melee.Character.DK: 5,
            melee.Character.GANONDORF: 5,
            melee.Character.BOWSER: 6,
        }

        self.assertEqual(len(framedata.characterdata), 27)
        for character, attributes in framedata.characterdata.items():
            with self.subTest(character=character):
                self.assertEqual(
                    attributes["NormalLandingLag"],
                    expected_exceptions.get(character, 4),
                )

    def test_special_slot_table_covers_framedata_roster(self) -> None:
        framedata = melee.FrameData()
        expected_slots = {
            "neutral-special",
            "side-special",
            "up-special",
            "down-special",
        }

        self.assertEqual(set(_SPECIAL_SLOT_ACTION_IDS), set(framedata.framedata))
        for character, slots in _SPECIAL_SLOT_ACTION_IDS.items():
            with self.subTest(character=character):
                self.assertEqual(set(slots), expected_slots)
                action_ids = [action_id for values in slots.values() for action_id in values]
                self.assertEqual(len(action_ids), len(set(action_ids)))

    def test_special_action_ids_have_character_prefixed_aliases(self) -> None:
        members = melee.Action.__members__

        for character, slots in _SPECIAL_SLOT_ACTION_IDS.items():
            prefix = f"{character.name}_"
            for action_ids in slots.values():
                for action_id in action_ids:
                    aliases = {
                        name: action
                        for name, action in members.items()
                        if name.startswith(prefix) and action.value == action_id
                    }
                    with self.subTest(character=character, action_id=action_id):
                        self.assertTrue(aliases)
                        self.assertTrue(all(action is melee.Action(action_id) for action in aliases.values()))

    def test_special_action_alias_catalog_matches_pinned_doldecomp_names(self) -> None:
        prefixes = tuple(f"{character.name}_" for character in _SPECIAL_SLOT_ACTION_IDS)
        aliases = sorted(
            (name, int(action.value)) for name, action in melee.Action.__members__.items() if name.startswith(prefixes)
        )
        payload = "\n".join(f"{name}={value}" for name, value in aliases).encode()

        # DESNOTE(jbarber, 2026-08-21): This digest pins every source-derived
        # name/value pair while keeping the already-large enum test concise.
        # See https://github.com/doldecomp/melee/tree/a983c0f9cd41d4a46001c493a1929891ac80f9ab/src/melee/ft/chara
        self.assertEqual(len(aliases), 937)
        self.assertEqual(
            hashlib.sha256(payload).hexdigest(),
            "b70c6916ec66809adfd7bd0b1c7203ccb7b8621a567279a4ed0ddcfe6e2fd269",
        )

    def test_special_action_alias_collisions_preserve_canonical_members(self) -> None:
        raw_341 = melee.Action(341)
        self.assertIs(raw_341, melee.Action.MEWTWO_SPECIAL_N_START)
        self.assertIs(raw_341, melee.Action.FOX_SPECIAL_N_START)
        self.assertEqual(raw_341.name, "LASER_GUN_PULL")

        raw_369 = melee.Action(369)
        self.assertIs(raw_369, melee.Action.DK_SPECIAL_N_START)
        self.assertIs(raw_369, melee.Action.MARTH_SPECIAL_LW)
        self.assertEqual(raw_369.name, "MARTH_COUNTER")

    def test_kong_karry_aliases_preserve_canonical_members(self) -> None:
        expected = {
            "KONG_KARRY_WAIT": 351,
            "KONG_KARRY_WALK_SLOW": 352,
            "KONG_KARRY_WALK_MIDDLE": 353,
            "KONG_KARRY_WALK_FAST": 354,
            "KONG_KARRY_TURN": 355,
            "KONG_KARRY_JUMP_SQUAT": 356,
            "KONG_KARRY_FALL": 357,
            "KONG_KARRY_JUMP": 358,
            "KONG_KARRY_LANDING": 359,
            "KONG_KARRY_WAIT_2": 360,
            "KONG_KARRY_GROUND_THROW_FORWARD": 361,
            "KONG_KARRY_GROUND_THROW_BACKWARD": 362,
            "KONG_KARRY_GROUND_THROW_UP": 363,
            "KONG_KARRY_GROUND_THROW_DOWN": 364,
            "KONG_KARRY_AIR_THROW_FORWARD": 365,
            "KONG_KARRY_AIR_THROW_BACKWARD": 366,
            "KONG_KARRY_AIR_THROW_UP": 367,
            "KONG_KARRY_AIR_THROW_DOWN": 368,
        }

        for name, action_id in expected.items():
            with self.subTest(name=name, action_id=action_id):
                canonical = melee.Action(action_id)
                self.assertIs(melee.Action.__members__[name], canonical)
                self.assertFalse(canonical.name.startswith("KONG_KARRY_"))

    def test_special_slot_resolution_filters_to_available_framedata(self) -> None:
        framedata = melee.FrameData()

        for character, slots in _SPECIAL_SLOT_ACTION_IDS.items():
            available_actions = framedata.framedata[character]
            for special, source_action_ids in slots.items():
                expected_action_ids: list[int] = []
                for action_id in source_action_ids:
                    action = melee.Action(action_id)
                    if action in available_actions:
                        expected_action_ids.append(action_id)

                if not expected_action_ids:
                    with (
                        self.subTest(character=character, special=special),
                        self.assertRaises(FramedataQueryError),
                    ):
                        get_framedata(int(character.value), special)
                    continue
                with self.subTest(character=character, special=special):
                    result = get_framedata(int(character.value), special)
                    self.assertEqual(
                        tuple(action.action_id for action in result.resolved_actions),
                        tuple(expected_action_ids),
                    )

    def test_special_slot_table_preserves_doldecomp_edge_cases(self) -> None:
        self.assertEqual(
            _SPECIAL_SLOT_ACTION_IDS[melee.Character.PEACH],
            {
                "neutral-special": tuple(range(365, 369)),
                "side-special": tuple(range(354, 361)),
                "up-special": tuple(range(361, 365)),
                "down-special": (352, 353),
            },
        )
        self.assertEqual(
            _SPECIAL_SLOT_ACTION_IDS[melee.Character.SAMUS]["down-special"],
            (355, 356),
        )
        self.assertIn(
            543,
            _SPECIAL_SLOT_ACTION_IDS[melee.Character.KIRBY]["neutral-special"],
        )
        self.assertIn(
            363,
            _SPECIAL_SLOT_ACTION_IDS[melee.Character.GANONDORF]["down-special"],
        )
        for clone, original in (
            (melee.Character.NANA, melee.Character.POPO),
            (melee.Character.DOC, melee.Character.MARIO),
            (melee.Character.FALCO, melee.Character.FOX),
            (melee.Character.PICHU, melee.Character.PIKACHU),
            (melee.Character.YLINK, melee.Character.LINK),
            (melee.Character.GANONDORF, melee.Character.CPTFALCON),
            (melee.Character.ROY, melee.Character.MARTH),
        ):
            with self.subTest(clone=clone, original=original):
                self.assertEqual(
                    _SPECIAL_SLOT_ACTION_IDS[clone],
                    _SPECIAL_SLOT_ACTION_IDS[original],
                )

    def test_action_enum_covers_all_kirby_copy_states(self) -> None:
        actions = tuple(melee.Action(action_id) for action_id in range(398, 544))

        self.assertEqual(actions[0], melee.Action.KIRBY_STONE_UNFORMING)
        self.assertEqual(actions[-1], melee.Action.KIRBY_GIGA_BOWSER_FIRE_BREATH_AIR_END)
        self.assertEqual(len({action.value for action in actions}), 146)
        with self.assertRaises(ValueError):
            melee.Action(544)


class MenuEventCostumeTests(unittest.TestCase):
    def test_nb1_payload_splits_debug_watches_and_per_port_charge(self) -> None:
        import struct

        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x70)
        payload[0x1:0x3] = (0x0202).to_bytes(2, byteorder="big")
        payload[0x54] = 6
        payload[0x55:0x58] = b"NB1"
        for index, value in enumerate((101, 102, 10, 6, 7, 4)):
            struct.pack_into(">I", payload, 0x58 + index * 4, value)
        gamestate = melee.GameState(
            players={
                1: melee.PlayerState(character=melee.Character.DK),
                2: melee.PlayerState(character=melee.Character.SHEIK),
                3: melee.PlayerState(character=melee.Character.SAMUS),
                4: melee.PlayerState(character=melee.Character.MEWTWO),
            }
        )

        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.custom["gecko_watch_values"], (101, 102))
        self.assertEqual(gamestate.custom["gecko_neutral_b_charges"], (10, 6, 7, 4))
        self.assertEqual(
            tuple(gamestate.players[port].neutral_b_charge for port in range(1, 5)),
            (10, 6, 7, 4),
        )

    def test_legacy_watch_payload_does_not_claim_charge_telemetry(self) -> None:
        import struct

        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x68)
        payload[0x1:0x3] = (0x0202).to_bytes(2, byteorder="big")
        payload[0x54] = 4
        for index, value in enumerate((10, 6, 7, 4)):
            struct.pack_into(">I", payload, 0x58 + index * 4, value)
        gamestate = melee.GameState(players={1: melee.PlayerState(character=melee.Character.DK)})

        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.custom["gecko_watch_values"], (10, 6, 7, 4))
        self.assertNotIn("gecko_neutral_b_charges", gamestate.custom)
        self.assertIsNone(gamestate.players[1].neutral_b_charge)

    def test_offline_css_reads_port_one_costume(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0002).to_bytes(2, byteorder="big")
        payload[0x3F] = 4

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.menu_state, melee.Menu.CHARACTER_SELECT)
        self.assertEqual(gamestate.menu_scene, 0x0002)
        self.assertEqual(gamestate.players[1].costume, 4)
        self.assertEqual(gamestate.players[2].costume, 0)

    def test_postgame_scene_maps_to_postgame_scores(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0402).to_bytes(2, byteorder="big")

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.menu_state, melee.Menu.POSTGAME_SCORES)
        self.assertEqual(gamestate.menu_scene, 0x0402)

    def test_online_css_ignores_extended_costume_payload(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0008).to_bytes(2, byteorder="big")
        payload[0x3F] = 3
        payload[0x49] = 9
        payload[0x4A] = 9
        payload[0x4B] = 9
        gamestate = melee.GameState(
            players={
                1: melee.PlayerState(costume=0),
                2: melee.PlayerState(costume=7),
                3: melee.PlayerState(costume=8),
                4: melee.PlayerState(costume=9),
            }
        )

        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.menu_state, melee.Menu.SLIPPI_ONLINE_CSS)
        self.assertEqual(gamestate.players[1].costume, 3)
        self.assertEqual(gamestate.players[2].costume, 0)
        self.assertEqual(gamestate.players[3].costume, 0)
        self.assertEqual(gamestate.players[4].costume, 0)

    def test_online_css_assigns_port_one_costume_only(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0008).to_bytes(2, byteorder="big")
        payload[0x3F] = 3
        gamestate = melee.GameState(
            players={
                1: melee.PlayerState(costume=0),
                2: melee.PlayerState(costume=7),
                3: melee.PlayerState(costume=8),
                4: melee.PlayerState(costume=9),
            }
        )

        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.menu_state, melee.Menu.SLIPPI_ONLINE_CSS)
        self.assertEqual(gamestate.players[1].costume, 3)
        self.assertEqual(gamestate.players[2].costume, 0)

    def test_extended_payload_reads_per_port_costumes(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0002).to_bytes(2, byteorder="big")
        payload[0x3F] = 1
        payload[0x49] = 2
        payload[0x4A] = 3
        payload[0x4B] = 4

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.players[1].costume, 1)
        self.assertEqual(gamestate.players[2].costume, 2)
        self.assertEqual(gamestate.players[3].costume, 3)
        self.assertEqual(gamestate.players[4].costume, 4)

    def test_offline_css_clears_cpu_slider_flag_for_human_ports(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0002).to_bytes(2, byteorder="big")
        payload[0x25] = 0  # port 1 human
        payload[0x45] = 1  # garbage slider-held byte

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.menu_state, melee.Menu.CHARACTER_SELECT)
        self.assertEqual(gamestate.players[1].is_holding_cpu_slider, False)

    def test_offline_css_clears_cpu_level_for_human_ports(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0002).to_bytes(2, byteorder="big")
        payload[0x25] = 0  # port 1 human
        payload[0x41] = 9

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.menu_state, melee.Menu.CHARACTER_SELECT)
        self.assertEqual(gamestate.players[1].cpu_level, 0)

    def test_offline_css_reads_cpu_level_for_cpu_ports(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0002).to_bytes(2, byteorder="big")
        payload[0x25] = 1  # port 1 CPU
        payload[0x41] = 9

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.players[1].cpu_level, 9)

    def test_offline_css_reads_cpu_slider_held(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0002).to_bytes(2, byteorder="big")
        payload[0x25] = 1  # port 1 CPU
        payload[0x45] = 1

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertTrue(gamestate.players[1].is_holding_cpu_slider)

    def test_offline_sss_reads_stage_cursors(self) -> None:
        import struct

        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0102).to_bytes(2, byteorder="big")
        struct.pack_into(">f", payload, 0x31, 1.5)
        struct.pack_into(">f", payload, 0x35, 2.5)

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.menu_state, melee.Menu.STAGE_SELECT)
        self.assertAlmostEqual(float(gamestate.players[1].cursor.x), 1.5)
        self.assertAlmostEqual(float(gamestate.players[1].cursor.y), 2.5)

    def test_online_sss_does_not_apply_stage_cursors(self) -> None:
        import struct

        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x50)
        payload[0x1:0x3] = (0x0108).to_bytes(2, byteorder="big")

        struct.pack_into(">f", payload, 0x31, 9.0)
        struct.pack_into(">f", payload, 0x35, 8.0)

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertEqual(gamestate.menu_state, melee.Menu.STAGE_SELECT)
        self.assertAlmostEqual(float(gamestate.players[1].cursor.x), 0.0)
        self.assertAlmostEqual(float(gamestate.players[1].cursor.y), 0.0)

    def test_match_pause_payload_parsed(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x60)
        payload[0x1:0x3] = (0x0202).to_bytes(2, byteorder="big")
        payload[0x4C] = 1  # pause slot port index 1 -> port 2
        payload[0x4D] = 0xFF  # pauser -1 as s8
        payload[0x4E] = 10
        payload[0x4F] = 3
        payload[0x50] = 1
        payload[0x51] = 0
        payload[0x52] = 0

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertFalse(gamestate.match_pause.is_paused)
        self.assertIsNone(gamestate.match_pause.pause_port)
        self.assertEqual(gamestate.match_pause.raw_pause_slot, 1)
        self.assertEqual(gamestate.match_pause.pauser_port_index, -1)
        self.assertEqual(gamestate.match_pause.pause_timer_frames, 10)
        self.assertEqual(gamestate.match_pause.pause_cooldown_frames, 3)
        self.assertTrue(gamestate.match_pause.hud_enabled)
        self.assertFalse(gamestate.match_pause.match_over)
        self.assertFalse(gamestate.match_pause.match_end_pending)

    def test_match_pause_unpaused_cooldown(self) -> None:
        console = melee.Console(is_dolphin=False, allow_old_version=True)
        payload = bytearray(0x60)
        payload[0x1:0x3] = (0x0202).to_bytes(2, byteorder="big")
        payload[0x4C] = 0
        payload[0x4F] = 6
        payload[0x50] = 1

        gamestate = melee.GameState()
        console._Console__handle_slippstream_menu_event(bytes(payload), gamestate)

        self.assertFalse(gamestate.match_pause.is_paused)
        self.assertIsNone(gamestate.match_pause.pause_port)
        self.assertEqual(gamestate.match_pause.pause_cooldown_frames, 6)


class AngularStickTests(unittest.TestCase):
    def test_every_reference_axis_and_required_angle(self) -> None:
        high = (1.0 + math.sqrt(0.5)) / 2.0
        low = (1.0 - math.sqrt(0.5)) / 2.0
        expected_by_direction = {
            0.0: (1.0, 0.5),
            45.0: (high, high),
            90.0: (0.5, 1.0),
            135.0: (low, high),
            180.0: (0.0, 0.5),
            225.0: (low, low),
            270.0: (0.5, 0.0),
            315.0: (high, low),
        }

        for axis in StickReferenceAxis:
            for angle in (0.0, 45.0, -45.0, 90.0, -90.0, 180.0, -180.0):
                with self.subTest(axis=axis, angle=angle):
                    direction = (axis.value + angle) % 360.0
                    actual = stick_coordinates(axis, angle)
                    expected = expected_by_direction[direction]
                    self.assertAlmostEqual(actual[0], expected[0])
                    self.assertAlmostEqual(actual[1], expected[1])

    def test_periodicity_bounds_and_unit_magnitude(self) -> None:
        angles = [float(angle) for angle in range(-1440, 1441, 7)]
        angles.extend((sys.float_info.max, -sys.float_info.max))

        for axis in StickReferenceAxis:
            for angle in angles:
                with self.subTest(axis=axis, angle=angle):
                    actual = stick_coordinates(axis, angle)
                    equivalent = stick_coordinates(axis, angle % 360.0)
                    self.assertAlmostEqual(actual[0], equivalent[0])
                    self.assertAlmostEqual(actual[1], equivalent[1])
                    self.assertTrue(all(math.isfinite(value) for value in actual))
                    self.assertTrue(all(0.0 <= value <= 1.0 for value in actual))
                    magnitude = math.hypot(
                        2.0 * actual[0] - 1.0,
                        2.0 * actual[1] - 1.0,
                    )
                    self.assertAlmostEqual(magnitude, 1.0)

    def test_zero_and_scaled_cardinals(self) -> None:
        cardinals = {
            StickReferenceAxis.UP: (0.5, 1.0),
            StickReferenceAxis.RIGHT: (1.0, 0.5),
            StickReferenceAxis.DOWN: (0.5, 0.0),
            StickReferenceAxis.LEFT: (0.0, 0.5),
        }
        for axis, full_tilt in cardinals.items():
            with self.subTest(axis=axis, magnitude=0.0):
                self.assertEqual(
                    stick_coordinates(axis, 0.0, magnitude=0.0),
                    (0.5, 0.5),
                )
            with self.subTest(axis=axis, magnitude=0.25):
                expected = tuple(0.5 + 0.25 * (value - 0.5) for value in full_tilt)
                self.assertEqual(
                    stick_coordinates(axis, 0.0, magnitude=0.25),
                    expected,
                )

    def test_representative_angles_and_magnitudes(self) -> None:
        cases = (
            (StickReferenceAxis.UP, 30.0, 0.5, (0.375, 0.5 + math.sqrt(3) / 8)),
            (
                StickReferenceAxis.RIGHT,
                -60.0,
                0.75,
                (0.6875, 0.5 - 0.75 * math.sqrt(3) / 4),
            ),
            (
                StickReferenceAxis.DOWN,
                225.0,
                0.4,
                (0.5 - math.sqrt(2) / 10, 0.5 + math.sqrt(2) / 10),
            ),
        )
        for axis, angle, magnitude, expected in cases:
            with self.subTest(axis=axis, angle=angle, magnitude=magnitude):
                actual = stick_coordinates(axis, angle, magnitude=magnitude)
                self.assertAlmostEqual(actual[0], expected[0])
                self.assertAlmostEqual(actual[1], expected[1])

    def test_notable_centered_components_map_to_public_coordinates(self) -> None:
        cases = (
            ((0.8, 0.6), (0.9, 0.8)),
            ((0.6, 0.8), (0.8, 0.9)),
        )
        for (centered_x, centered_y), expected in cases:
            angle = -math.degrees(math.atan2(centered_x, centered_y))
            with self.subTest(centered=(centered_x, centered_y)):
                actual = stick_coordinates(StickReferenceAxis.UP, angle)
                self.assertAlmostEqual(actual[0], expected[0])
                self.assertAlmostEqual(actual[1], expected[1])

    def test_real_controller_corrects_processed_coordinates_exactly_once(self) -> None:
        class InMemoryConsole:
            is_dolphin = True
            logger = None

            def __init__(self) -> None:
                self.controllers = []

            def get_dolphin_pipes_path(self, port):
                return f"unused-{port}"

            def setup_dolphin_controller(self, port, controller_type):
                pass

        request = stick_coordinates(
            StickReferenceAxis.UP,
            -math.degrees(math.atan2(0.8, 0.6)),
        )
        expected = tuple(fix_analog_stick(value) for value in request)
        double_corrected = tuple(fix_analog_stick(value) for value in expected)
        writes: list[str] = []
        controller = melee.Controller(InMemoryConsole(), 1)
        controller.pipe = object()
        controller._write = writes.append

        controller.tilt_analog(melee.Button.BUTTON_MAIN, *request)
        controller.pipe = None

        self.assertAlmostEqual(request[0], 0.9)
        self.assertAlmostEqual(request[1], 0.8)
        self.assertEqual(controller.current.main_stick, expected)
        self.assertNotEqual(controller.current.main_stick, request)
        self.assertNotEqual(controller.current.main_stick, double_corrected)
        self.assertEqual(
            writes,
            [f"SET MAIN {expected[0]} {expected[1]}\n"],
        )

    def test_requested_magnitude_is_preserved_for_all_scales(self) -> None:
        for magnitude in (0.0, 0.1, 0.25, 0.5, 0.8, 1.0):
            for axis in StickReferenceAxis:
                for angle in range(-720, 721, 11):
                    with self.subTest(axis=axis, angle=angle, magnitude=magnitude):
                        x, y = stick_coordinates(axis, angle, magnitude=magnitude)
                        self.assertAlmostEqual(
                            math.hypot(2 * x - 1, 2 * y - 1),
                            magnitude,
                        )

    def test_scaled_requests_remain_periodic(self) -> None:
        for magnitude in (0.0, 0.25, 0.5, 1.0):
            for axis in StickReferenceAxis:
                for angle in (-721.25, -45.0, 0.0, 33.3, 1080.5):
                    expected = stick_coordinates(axis, angle, magnitude=magnitude)
                    for turns in (-5, -1, 1, 5):
                        with self.subTest(
                            axis=axis,
                            angle=angle,
                            magnitude=magnitude,
                            turns=turns,
                        ):
                            actual = stick_coordinates(
                                axis,
                                angle + 360 * turns,
                                magnitude=magnitude,
                            )
                            self.assertAlmostEqual(actual[0], expected[0])
                            self.assertAlmostEqual(actual[1], expected[1])

    def test_invalid_magnitudes_are_rejected(self) -> None:
        for magnitude in (math.nan, math.inf, -math.inf, -0.0001, 1.0001):
            with self.subTest(magnitude=magnitude), self.assertRaisesRegex(ValueError, "magnitude must"):
                stick_coordinates(
                    StickReferenceAxis.UP,
                    0.0,
                    magnitude=magnitude,
                )

    def test_non_finite_angles_are_rejected(self) -> None:
        for angle in (math.nan, math.inf, -math.inf):
            with self.subTest(angle=angle), self.assertRaisesRegex(ValueError, "must be finite"):
                stick_coordinates(StickReferenceAxis.UP, angle)

    def test_stick_helpers_select_stick_without_resetting_other_inputs(self) -> None:
        class RecordingController:
            def __init__(self) -> None:
                self.tilts = []
                self.buttons = []
                self.release_count = 0
                self.flush_count = 0

            def tilt_analog(self, button, x, y) -> None:
                self.tilts.append((button, x, y))

            def release_all(self) -> None:
                self.release_count += 1

            def press_button(self, button) -> None:
                self.buttons.append(button)

            def flush(self) -> None:
                self.flush_count += 1

        controller = RecordingController()
        controls = SimpleControls(
            melee.GameState(),
            1,
            controller,
            frame_data=melee.FrameData(),
        )

        controls.tilt_stick(StickReferenceAxis.UP, 90.0, magnitude=0.5)
        controls.tilt_stick(
            StickReferenceAxis.LEFT,
            -90.0,
            stick=melee.Button.BUTTON_C,
        )
        controls.tilt_analog(melee.Button.BUTTON_MAIN, 0.2, 0.8)

        self.assertEqual(
            controller.tilts,
            [
                (melee.Button.BUTTON_MAIN, 0.25, 0.5),
                (melee.Button.BUTTON_C, 0.5, 1.0),
                (melee.Button.BUTTON_MAIN, 0.2, 0.8),
            ],
        )
        self.assertEqual(controller.release_count, 0)
        self.assertEqual(controller.flush_count, 0)

        with self.assertRaisesRegex(ValueError, "Invalid button type"):
            controls.tilt_stick(
                StickReferenceAxis.UP,
                0.0,
                stick=melee.Button.BUTTON_A,
            )
        self.assertEqual(len(controller.tilts), 3)

        for stick, x, y in (
            (melee.Button.BUTTON_A, 0.5, 0.5),
            (melee.Button.BUTTON_MAIN, -0.01, 0.5),
            (melee.Button.BUTTON_MAIN, 1.01, 0.5),
            (melee.Button.BUTTON_MAIN, math.nan, 0.5),
            (melee.Button.BUTTON_MAIN, 0.5, math.inf),
        ):
            with (
                self.subTest(stick=stick, x=x, y=y),
                self.assertRaisesRegex(
                    ValueError,
                    "Invalid button type|stick coordinates must be finite",
                ),
            ):
                controls.tilt_analog(stick, x, y)
        self.assertEqual(len(controller.tilts), 3)

        controls.press_button(melee.Button.BUTTON_A)
        controls.release_all()
        self.assertEqual(controller.buttons, [melee.Button.BUTTON_A])
        self.assertEqual(controller.release_count, 1)

        with self.assertRaisesRegex(ValueError, "Invalid button type"):
            controls.press_button(melee.Button.BUTTON_MAIN)


class RecordingSimpleController:
    def __init__(self, *, analog_input_correction_enabled: bool = True) -> None:
        self.port = 1
        self.analog_input_correction_enabled = analog_input_correction_enabled
        self.current = melee.ControllerState()
        self.prev = melee.ControllerState()
        self.main_stick = (0.5, 0.5)
        self.c_stick = (0.5, 0.5)
        self.buttons = set()
        self.shoulders = {
            melee.Button.BUTTON_L: 0.0,
            melee.Button.BUTTON_R: 0.0,
        }

    def release_all(self) -> None:
        self.current = melee.ControllerState()
        self.main_stick = (0.5, 0.5)
        self.c_stick = (0.5, 0.5)
        self.buttons.clear()
        self.shoulders[melee.Button.BUTTON_L] = 0.0
        self.shoulders[melee.Button.BUTTON_R] = 0.0

    def tilt_analog(self, button, x, y) -> None:
        current_x = fix_analog_stick(x) if self.analog_input_correction_enabled else x
        current_y = fix_analog_stick(y) if self.analog_input_correction_enabled else y
        if button is melee.Button.BUTTON_MAIN:
            self.current.main_stick = (current_x, current_y)
            self.main_stick = (x, y)
        elif button is melee.Button.BUTTON_C:
            self.current.c_stick = (current_x, current_y)
            self.c_stick = (x, y)

    def press_button(self, button) -> None:
        self.current.button[button] = True
        self.buttons.add(button)

    def release_button(self, button) -> None:
        self.current.button[button] = False
        self.buttons.discard(button)

    def press_shoulder(self, button, amount) -> None:
        if button is melee.Button.BUTTON_L:
            self.current.l_shoulder = amount
        elif button is melee.Button.BUTTON_R:
            self.current.r_shoulder = amount
        self.shoulders[button] = amount


class PacketRecordingSimpleController(RecordingSimpleController):
    def __init__(self) -> None:
        super().__init__()
        self.pending_operations = []
        self.packets = []

    def release_all(self) -> None:
        super().release_all()
        self.pending_operations.append(("release_all",))

    def tilt_analog(self, button, x, y) -> None:
        super().tilt_analog(button, x, y)
        self.pending_operations.append(("tilt_analog", button, x, y))

    def press_button(self, button) -> None:
        super().press_button(button)
        self.pending_operations.append(("press_button", button))

    def release_button(self, button) -> None:
        super().release_button(button)
        self.pending_operations.append(("release_button", button))

    def flush(self) -> None:
        self.prev = copy.deepcopy(self.current)
        self.packets.append(
            (
                frozenset(self.buttons),
                tuple(self.pending_operations),
            )
        )
        self.pending_operations.clear()


class RecordingMenuController(RecordingSimpleController):
    def __init__(self) -> None:
        super().__init__()
        self.port = 1
        self.prev = melee.ControllerState()

    def release_button(self, button) -> None:
        self.buttons.discard(button)


class ControllerPacketIntentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.frame_data = melee.FrameData()

    def intent(
        self,
        player,
        previous: ControllerPacket,
        current: ControllerPacket,
    ) -> ActionFrameData | None:
        state = CharacterState(
            melee.GameState(players={1: player}),
            1,
            frame_data=self.frame_data,
        )
        return calculate_packet_intent(state, previous, current, self.frame_data)

    def test_controller_flush_preserves_deep_previous_snapshot(self) -> None:
        class Pipe:
            def flush(self) -> None:
                pass

        controller = object.__new__(melee.Controller)
        controller.pipe = Pipe()
        controller.current = melee.ControllerState()
        controller.current.button[melee.Button.BUTTON_A] = True
        controller.current.processed_button[melee.Button.BUTTON_B] = True
        controller._write = lambda command: None

        controller.flush()
        controller.current.button[melee.Button.BUTTON_A] = False
        controller.current.processed_button[melee.Button.BUTTON_B] = False

        self.assertTrue(controller.prev.button[melee.Button.BUTTON_A])
        self.assertTrue(controller.prev.processed_button[melee.Button.BUTTON_B])
        self.assertIsNot(controller.prev.button, controller.current.button)
        self.assertIsNot(controller.prev.processed_button, controller.current.processed_button)
        controller.pipe = None

    def test_command_packet_conversion_matches_dolphin_quantization(self) -> None:
        desired_values = (0.0, 0.5, 0.625, 0.83125, 0.9, 1.0)
        for desired in desired_values:
            with self.subTest(desired=desired):
                state = melee.ControllerState(main_stick=(fix_analog_stick(desired), fix_analog_stick(desired)))
                packet = ControllerPacket.from_command_state(state)
                self.assertAlmostEqual(packet.main_stick[0], desired)
                self.assertAlmostEqual(packet.main_stick[1], desired)

        uncorrected = ControllerPacket.from_command_state(
            melee.ControllerState(main_stick=(0.8, 0.2), c_stick=(1.0, 0.0))
        )
        self.assertAlmostEqual(uncorrected.main_stick[0], 0.975)
        self.assertAlmostEqual(uncorrected.main_stick[1], 0.01875)
        self.assertEqual(uncorrected.c_stick, (1.0, 0.0))

        processed = melee.ControllerState(main_stick=(0.8, 0.2), c_stick=(1.0, 0.0))
        self.assertEqual(ControllerPacket.from_processed_state(processed).main_stick, (0.8, 0.2))
        self.assertEqual(ControllerPacket.from_processed_state(processed).c_stick, (1.0, 0.0))

        for corrected, expected in ((True, 0.8), (False, 0.975)):
            with self.subTest(corrected=corrected):
                controller = RecordingSimpleController(analog_input_correction_enabled=corrected)
                controller.tilt_analog(melee.Button.BUTTON_MAIN, 0.8, 0.5)
                packet = ControllerPacket.from_command_state(
                    controller.current, analog_input_correction_enabled=corrected
                )
                self.assertAlmostEqual(packet.main_stick[0], expected)

                controller.tilt_analog(melee.Button.BUTTON_MAIN, 0.5, 0.5)
                controller.press_shoulder(melee.Button.BUTTON_L, 0.3)
                packet = ControllerPacket.from_command_state(
                    controller.current, analog_input_correction_enabled=corrected
                )
                self.assertAlmostEqual(packet.l_shoulder, 0.3 if corrected else 76 / 140)
                player = melee.PlayerState(
                    character=melee.Character.FOX,
                    action=melee.Action.STANDING,
                    on_ground=True,
                )
                result = self.intent(player, ControllerPacket(), packet)
                if corrected:
                    self.assertIsNone(result)
                else:
                    self.assertIs(result.action, melee.Action.SHIELD_START)

    def test_fresh_held_release_and_repress_buttons(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        neutral = ControllerPacket()
        pressed = ControllerPacket(buttons=frozenset({melee.Button.BUTTON_A}))

        self.assertIsInstance(self.intent(player, neutral, pressed), AttackFrameData)
        self.assertIsNone(self.intent(player, pressed, pressed))
        self.assertIsInstance(self.intent(player, neutral, pressed), AttackFrameData)
        self.assertIsNone(self.intent(player, pressed, neutral))

    def test_cargo_jump_packet_does_not_predict_common_knee_bend(self) -> None:
        for raw_action in range(351, 356):
            for button in (melee.Button.BUTTON_X, melee.Button.BUTTON_Y):
                for hitstun in (0, 1, 10):
                    with self.subTest(action=raw_action, button=button, hitstun=hitstun):
                        player = melee.PlayerState(
                            character=melee.Character.DK,
                            action=melee.Action(raw_action),
                            on_ground=True,
                            hitstun_frames_left=hitstun,
                        )
                        packet = ControllerPacket(buttons=frozenset({button}))
                        self.assertIsNone(self.intent(player, ControllerPacket(), packet))
                        self.assertIsNone(self.intent(player, packet, packet))

    def test_common_ground_jump_packet_still_predicts_knee_bend(self) -> None:
        for character in (melee.Character.DK, melee.Character.FOX):
            for button in (melee.Button.BUTTON_X, melee.Button.BUTTON_Y):
                with self.subTest(character=character, button=button):
                    player = melee.PlayerState(
                        character=character,
                        action=melee.Action.STANDING,
                        on_ground=True,
                    )
                    packet = ControllerPacket(buttons=frozenset({button}))
                    self.assertIs(self.intent(player, ControllerPacket(), packet).action, melee.Action.KNEE_BEND)
                    self.assertIsNone(self.intent(player, packet, packet))

    def test_cargo_jump_packet_preserves_state_and_hitlag_exclusions(self) -> None:
        packet = ControllerPacket(buttons=frozenset({melee.Button.BUTTON_Y}))
        for character, grounded, hitlag, actions in (
            (melee.Character.DK, True, 0, range(356, 361)),
            (melee.Character.DK, False, 0, range(351, 356)),
            (melee.Character.DK, True, 2, range(351, 356)),
            (melee.Character.FOX, True, 0, range(351, 356)),
        ):
            for raw_action in actions:
                with self.subTest(character=character, grounded=grounded, hitlag=hitlag, action=raw_action):
                    player = melee.PlayerState(
                        character=character,
                        action=melee.Action(raw_action),
                        on_ground=grounded,
                        hitlag_left=hitlag,
                    )
                    self.assertIsNone(self.intent(player, ControllerPacket(), packet))

    def test_diagonal_inputs_do_not_fall_back_to_neutral_attacks(self) -> None:
        for grounded in (True, False):
            player = melee.PlayerState(
                character=melee.Character.NANA,
                action=melee.Action.STANDING if grounded else melee.Action.FALLING,
                on_ground=grounded,
            )
            for button in (melee.Button.BUTTON_A, melee.Button.BUTTON_B):
                for x, y in ((0.9, 0.9), (0.1, 0.9), (0.1, 0.1), (0.9, 0.1), (0.9, 0.86)):
                    for stick in ("main_stick", "c_stick"):
                        with self.subTest(grounded=grounded, button=button, x=x, y=y, stick=stick):
                            packet = ControllerPacket(buttons=frozenset({button}), **{stick: (x, y)})
                            self.assertIsNone(self.intent(player, ControllerPacket(), packet))
                # A diagonal within the neutral region is still neutral.
                packet = ControllerPacket(buttons=frozenset({button}), main_stick=(0.55, 0.55))
                self.assertIsInstance(self.intent(player, ControllerPacket(), packet), AttackFrameData)

    def test_processed_packet_uses_fighter_buttons_not_physical_pad(self) -> None:
        state = melee.ControllerState()
        state.button[melee.Button.BUTTON_B] = True
        state.processed_button[melee.Button.BUTTON_A] = True
        self.assertEqual(
            ControllerPacket.from_processed_state(state).buttons,
            frozenset({melee.Button.BUTTON_A}),
        )

    def test_stick_threshold_crossings_and_ambiguous_held_smash(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        neutral = ControllerPacket()
        tilt = ControllerPacket(main_stick=(0.375, 0.5))
        smash = ControllerPacket(
            buttons=frozenset({melee.Button.BUTTON_A}),
            main_stick=(0.9, 0.5),
        )
        held_smash = ControllerPacket(main_stick=(0.9, 0.5))
        c_smash = ControllerPacket(c_stick=(1.0, 0.5))

        self.assertIs(self.intent(player, neutral, tilt).action, melee.Action.TURNING)
        self.assertIsNone(self.intent(player, tilt, tilt))
        self.assertIs(self.intent(player, neutral, smash).action, melee.Action.FSMASH_MID)
        self.assertIsNone(self.intent(player, held_smash, smash))
        self.assertIs(self.intent(player, neutral, c_smash).action, melee.Action.FSMASH_MID)
        self.assertIsNone(self.intent(player, c_smash, c_smash))

    def test_state_specific_simultaneous_input_priority(self) -> None:
        air = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.FALLING,
            on_ground=False,
        )
        b_and_z = ControllerPacket(buttons=frozenset({melee.Button.BUTTON_B, melee.Button.BUTTON_Z}))
        z_only = ControllerPacket(buttons=frozenset({melee.Button.BUTTON_Z}))
        self.assertIs(self.intent(air, ControllerPacket(), b_and_z).action, melee.Action.NEUTRAL_B_ATTACKING)
        self.assertIs(self.intent(air, ControllerPacket(), z_only).action, melee.Action.NAIR)

        shielding = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.SHIELD,
            on_ground=True,
        )
        previous_shield = ControllerPacket(buttons=frozenset({melee.Button.BUTTON_L}))
        spot_dodge = ControllerPacket(
            buttons=frozenset({melee.Button.BUTTON_L}),
            main_stick=(0.5, 0.0),
        )
        self.assertIs(self.intent(shielding, previous_shield, spot_dodge).action, melee.Action.SPOTDODGE)

    def test_air_dodge_requires_digital_shoulder_not_analog_or_z(self) -> None:
        for character in (melee.Character.NANA, melee.Character.LINK):
            player = melee.PlayerState(character=character, action=melee.Action.FALLING, on_ground=False)
            for button in (melee.Button.BUTTON_L, melee.Button.BUTTON_R):
                packet = ControllerPacket(buttons=frozenset({button}))
                self.assertIs(self.intent(player, ControllerPacket(), packet).action, melee.Action.AIRDODGE)
                self.assertIsNone(self.intent(player, packet, packet))
            for packet in (ControllerPacket(l_shoulder=0.5), ControllerPacket(r_shoulder=0.5)):
                self.assertIsNone(self.intent(player, ControllerPacket(), packet))

    def test_airborne_z_selects_aerial_or_tether_with_processed_a_expansion(self) -> None:
        for character, stick, expected in (
            (melee.Character.NANA, (0.5, 0.5), melee.Action.NAIR),
            (melee.Character.NANA, (0.5, 0.7), melee.Action.UAIR),
            (melee.Character.LINK, (0.5, 0.5), melee.Action.GRAB),
        ):
            player = melee.PlayerState(character=character, action=melee.Action.FALLING, on_ground=False)
            for buttons in (
                frozenset({melee.Button.BUTTON_Z}),
                frozenset({melee.Button.BUTTON_Z, melee.Button.BUTTON_A}),
            ):
                packet = ControllerPacket(buttons=buttons, main_stick=stick)
                self.assertIs(self.intent(player, ControllerPacket(), packet).action, expected)

    def test_airborne_z_respects_fresh_c_stick_aerial_selection(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.NANA,
            action=melee.Action.FALLING,
            on_ground=False,
            facing=True,
        )
        for stick, expected in (
            ((0.5, 1.0), melee.Action.UAIR),
            ((0.5, 0.0), melee.Action.DAIR),
            ((1.0, 0.5), melee.Action.FAIR),
            ((0.0, 0.5), melee.Action.BAIR),
        ):
            for buttons in (
                frozenset({melee.Button.BUTTON_Z}),
                frozenset({melee.Button.BUTTON_Z, melee.Button.BUTTON_A}),
            ):
                with self.subTest(stick=stick, buttons=buttons):
                    packet = ControllerPacket(buttons=buttons, c_stick=stick)
                    self.assertIs(self.intent(player, ControllerPacket(), packet).action, expected)
                    # Holding C-stick across the Z edge does not select a new C-stick aerial.
                    held = ControllerPacket(c_stick=stick)
                    self.assertIs(self.intent(player, held, packet).action, melee.Action.NAIR)

    def test_analog_shoulder_requires_crossing_melees_deadzone(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        neutral = ControllerPacket()
        below = ControllerPacket(l_shoulder=42 / 140)
        above = ControllerPacket(l_shoulder=43 / 140)
        self.assertIsNone(self.intent(player, neutral, below))
        self.assertIs(self.intent(player, below, above).action, melee.Action.SHIELD_START)
        self.assertIsNone(self.intent(player, above, above))


class MenuHelperCharacterSelectTests(unittest.TestCase):
    def choose_at(
        self,
        character,
        cursor_x,
        *,
        reported_character=melee.Character.UNKNOWN_CHARACTER,
    ):
        controller = RecordingMenuController()
        player = melee.PlayerState(
            character=reported_character,
            cursor=melee.Cursor(x=cursor_x, y=4.5),
        )
        gamestate = melee.GameState(
            menu_state=melee.Menu.CHARACTER_SELECT,
            players={1: player},
        )

        melee.MenuHelper().choose_character(character, gamestate, controller)

        return controller

    def test_edge_character_outer_fringe_moves_inward(self) -> None:
        for character, cursor_x, expected_stick in (
            (melee.Character.PICHU, -23.0, (1, 0.5)),
            (melee.Character.ROY, 21.0, (0, 0.5)),
        ):
            with self.subTest(character=character):
                controller = self.choose_at(character, cursor_x)

                self.assertEqual(controller.main_stick, expected_stick)
                self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)

    def test_edge_character_inner_bound_selects_character(self) -> None:
        for character, cursor_x in (
            (melee.Character.PICHU, -22.7),
            (melee.Character.ROY, 20.7),
        ):
            with self.subTest(character=character):
                controller = self.choose_at(
                    character,
                    cursor_x,
                    reported_character=character,
                )

                self.assertEqual(controller.main_stick, (0.5, 0.5))
                self.assertIn(melee.Button.BUTTON_A, controller.buttons)

    def test_in_bounds_character_mismatch_moves_toward_center(self) -> None:
        for character, cursor_x, expected_stick in (
            (melee.Character.PICHU, -22.7, (1, 0.5)),
            (melee.Character.ROY, 20.7, (0, 0.5)),
        ):
            with self.subTest(character=character):
                controller = self.choose_at(character, cursor_x)

                self.assertEqual(controller.main_stick, expected_stick)
                self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)

    def test_centered_character_mismatch_waits_without_selecting(self) -> None:
        controller = self.choose_at(melee.Character.PICHU, -22.0)

        self.assertEqual(controller.main_stick, (0.5, 0.5))
        self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)

    def test_edge_character_bounds_do_not_affect_random_slot(self) -> None:
        for character in (melee.Character.PICHU, melee.Character.ROY):
            with self.subTest(character=character):
                controller = RecordingMenuController()
                player = melee.PlayerState(
                    character=melee.Character.UNKNOWN_CHARACTER,
                    cursor=melee.Cursor(x=-30.0, y=4.5),
                )
                gamestate = melee.GameState(
                    menu_state=melee.Menu.CHARACTER_SELECT,
                    players={1: player},
                )

                melee.MenuHelper().choose_character(
                    character,
                    gamestate,
                    controller,
                    swag=True,
                )

                self.assertEqual(controller.main_stick, (0.5, 0.5))
                self.assertIn(melee.Button.BUTTON_A, controller.buttons)


class SimpleControlsInputTests(unittest.TestCase):
    def test_documentation_does_not_teach_the_legacy_hold_loop(self) -> None:
        module = inspect.getmodule(SimpleControls)
        self.assertIsNotNone(module)
        doc = inspect.getdoc(module)
        self.assertIn("Hold-based attack workflow is deprecated", doc)
        self.assertIn("InputMontage", doc)
        self.assertIn("remains available for existing bots", doc)
        for old in ("Typical loop", "self._attack_hold", "isinstance(result, Hold)"):
            self.assertNotIn(old, doc)
        self.assertIn("Deprecated for new bot workflows", inspect.getdoc(Hold))

    def setUp(self) -> None:
        self.frame_data = melee.FrameData()

    def controls(self, player, controller=None, *, frame=0):
        if controller is None:
            controller = RecordingSimpleController()
        game_state = melee.GameState(frame=frame, players={1: player})
        return SimpleControls(
            game_state,
            1,
            controller,
            frame_data=self.frame_data,
        ), controller

    def test_character_state_axes_follow_facing(self) -> None:
        for facing, forward, backward in (
            (True, StickReferenceAxis.RIGHT, StickReferenceAxis.LEFT),
            (False, StickReferenceAxis.LEFT, StickReferenceAxis.RIGHT),
        ):
            with self.subTest(facing=facing):
                player = melee.PlayerState(facing=facing)
                character_state = CharacterState(
                    melee.GameState(players={1: player}),
                    1,
                    frame_data=self.frame_data,
                )

                self.assertIs(character_state.forward_axis(), forward)
                self.assertIs(character_state.backward_axis(), backward)

    def test_character_state_get_nana_wraps_follower_state(self) -> None:
        nana = melee.PlayerState(
            character=melee.Character.NANA,
            action=melee.Action.DAMAGE_HIGH_1,
            position=melee.Position(x=-12.0, y=8.0),
            speed_air_x_self=-1.5,
            hitstun_frames_left=8,
        )
        popo = melee.PlayerState(
            character=melee.Character.POPO,
            action=melee.Action.STANDING,
            position=melee.Position(x=10.0, y=0.0),
            nana=nana,
        )
        game_state = melee.GameState(players={1: popo})
        popo_state = CharacterState(game_state, 1, frame_data=self.frame_data)

        nana_state = popo_state.get_nana()

        self.assertIsNotNone(nana_state)
        self.assertIs(nana_state.game_state, game_state)
        self.assertEqual(nana_state.port, 1)
        self.assertIs(nana_state.frame_data, self.frame_data)
        self.assertIs(nana_state.player(), nana)
        self.assertEqual(nana_state.position_x, -12.0)
        self.assertEqual(nana_state.position_y, 8.0)
        self.assertEqual(nana_state.speed_air_x_self, -1.5)
        self.assertIs(nana_state.get_state(), CharacterStatus.Hitstun)
        self.assertIsNone(nana_state.get_nana())

    def test_character_state_get_nana_returns_none_without_follower_state(self) -> None:
        for game_state in (
            melee.GameState(),
            melee.GameState(players={1: melee.PlayerState(character=melee.Character.FOX)}),
            melee.GameState(players={1: melee.PlayerState(character=melee.Character.POPO)}),
        ):
            with self.subTest(game_state=game_state):
                character_state = CharacterState(
                    game_state,
                    1,
                    frame_data=self.frame_data,
                )
                self.assertIsNone(character_state.get_nana())

    def test_character_state_exposes_inferred_nana_partner_state(self) -> None:
        nana = melee.PlayerState(character=melee.Character.NANA)
        popo = melee.PlayerState(
            character=melee.Character.POPO,
            nana=nana,
            nana_mode=NanaMode.FOLLOWER,
            nana_belay_eligible=True,
            nana_squall_hammer_eligible=False,
        )
        state = CharacterState(
            melee.GameState(players={1: popo}),
            1,
            frame_data=self.frame_data,
        )

        self.assertIs(state.get_nana_mode(), NanaMode.FOLLOWER)
        self.assertTrue(state.can_partner_belay())
        self.assertFalse(state.can_partner_squall_hammer())

        popo.nana_mode = NanaMode.CPU_RETURNING
        popo.nana_belay_eligible = False
        popo.nana_squall_hammer_eligible = True
        self.assertIs(state.get_nana_mode(), NanaMode.CPU_RETURNING)
        self.assertFalse(state.can_partner_belay())
        self.assertTrue(state.can_partner_squall_hammer())

    def test_character_state_nana_telemetry_absence_contract(self) -> None:
        nana = melee.PlayerState(character=melee.Character.NANA)
        legacy = CharacterState(
            melee.GameState(players={1: melee.PlayerState(character=melee.Character.POPO, nana=nana)}),
            1,
            frame_data=self.frame_data,
        )
        self.assertIsNone(legacy.get_nana_mode())
        self.assertIsNone(legacy.can_partner_belay())
        self.assertIsNone(legacy.can_partner_squall_hammer())

        for player in (
            melee.PlayerState(character=melee.Character.POPO),
            melee.PlayerState(character=melee.Character.FOX, nana=nana),
        ):
            with self.subTest(character=player.character):
                state = CharacterState(
                    melee.GameState(players={1: player}),
                    1,
                    frame_data=self.frame_data,
                )
                self.assertIsNone(state.get_nana_mode())
                self.assertFalse(state.can_partner_belay())
                self.assertFalse(state.can_partner_squall_hammer())

        nana_state = legacy.get_nana()
        self.assertIsNotNone(nana_state)
        self.assertIsNone(nana_state.get_nana_mode())
        self.assertFalse(nana_state.can_partner_belay())
        self.assertFalse(nana_state.can_partner_squall_hammer())

    def test_ice_climbers_controls_send_ungated_input_and_report_nana_result(self) -> None:
        controller = PacketRecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)

        def state(frame, nana_action):
            received = melee.ControllerState()
            received.processed_button[melee.Button.BUTTON_A] = frame == 7
            return melee.GameState(
                frame=frame,
                players={
                    1: melee.PlayerState(
                        character=melee.Character.POPO,
                        action=melee.Action.DAMAGE_HIGH_1,
                        hitstun_frames_left=8,
                        nana=melee.PlayerState(
                            character=melee.Character.NANA,
                            action=nana_action,
                            on_ground=True,
                            controller_state=received,
                        ),
                    )
                },
            )

        controls.update(state(0, melee.Action.STANDING), 0)
        result = controls.attack(AttackType.JAB)
        controller.flush()

        self.assertIsNone(result)
        self.assertIn(melee.Button.BUTTON_A, controller.buttons)
        self.assertEqual(controls.nana_action_queue.pending(0), ())

        for frame in range(1, 7):
            controls.update(state(frame, melee.Action.STANDING), frame)
            self.assertEqual(controls.nana_action_queue.drain(frame), ())

        controls.update(state(7, melee.Action.NEUTRAL_ATTACK_1), 7)
        completed = controls.nana_action_queue.drain(7)

        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0].action.input_frame, 1)
        self.assertEqual(completed[0].action.execution_frame, 7)
        self.assertIs(completed[0].status, NanaActionStatus.EXECUTED)
        self.assertIsInstance(completed[0].output, AttackFrameData)
        self.assertIs(completed[0].output.character, melee.Character.NANA)

    def test_simple_controls_raw_inputs_do_not_infer_pending_packet(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, controller = self.controls(player)

        side_input = controls.tilt_stick(StickReferenceAxis.LEFT, 0.0)
        side_special = controls.press_button(melee.Button.BUTTON_B)

        self.assertIsNone(side_input)
        self.assertIsNone(side_special)
        self.assertIn(melee.Button.BUTTON_B, controller.buttons)

        controller.release_all()
        jab = controls.press_button(melee.Button.BUTTON_A)
        self.assertIsNone(jab)

    def test_simple_controls_corrected_raw_inputs_return_none(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, _ = self.controls(player)

        self.assertIsNone(controls.tilt_analog(melee.Button.BUTTON_MAIN, 0.6, 0.5))
        jab = controls.press_button(melee.Button.BUTTON_A)

        self.assertIsNone(jab)

    def test_simple_controls_raw_tilt_and_attack_button_return_none(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, _ = self.controls(player)

        controls.tilt_analog(melee.Button.BUTTON_MAIN, 0.8, 0.5)
        tilt = controls.press_button(melee.Button.BUTTON_A)

        self.assertIsNone(tilt)

    def test_simple_controls_contextual_stick_maneuvers_return_none(self) -> None:
        cases = (
            (
                melee.PlayerState(
                    character=melee.Character.FOX,
                    action=melee.Action.SHIELD,
                    on_ground=True,
                ),
                StickReferenceAxis.LEFT,
                melee.Action.ROLL_BACKWARD,
                ActionFrameData,
            ),
            (
                melee.PlayerState(
                    character=melee.Character.FOX,
                    action=melee.Action.GRAB_WAIT,
                    on_ground=True,
                ),
                StickReferenceAxis.UP,
                melee.Action.THROW_UP,
                AttackFrameData,
            ),
            (
                melee.PlayerState(
                    character=melee.Character.FOX,
                    action=melee.Action.EDGE_HANGING,
                    on_ground=False,
                    position=melee.Position(x=-20.0, y=0.0),
                ),
                StickReferenceAxis.RIGHT,
                melee.Action.EDGE_GETUP_QUICK,
                ActionFrameData,
            ),
        )

        for player, direction, _expected_action, _expected_type in cases:
            with self.subTest(action=player.action):
                controls, _ = self.controls(player)
                result = controls.tilt_stick(direction, 0.0)
                self.assertIsNone(result)

    def test_ice_climbers_controls_taunt_reports_input_application(self) -> None:
        controller = RecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)

        actionable = melee.GameState(
            frame=0,
            players={
                1: melee.PlayerState(
                    character=melee.Character.POPO,
                    action=melee.Action.STANDING,
                    on_ground=True,
                    nana=melee.PlayerState(character=melee.Character.NANA),
                )
            },
        )
        controls.update(actionable, 0)
        taunt = controls.taunt()
        self.assertIs(taunt, True)

        blocked = copy.deepcopy(actionable)
        blocked.frame = 1
        blocked.players[1].action = melee.Action.DAMAGE_HIGH_1
        blocked.players[1].hitstun_frames_left = 8
        controls.update(blocked, 1)
        self.assertIs(controls.taunt(), True)
        self.assertIn(melee.Button.BUTTON_D_UP, controller.buttons)

    def test_ice_climbers_controls_preserve_defense_ledge_and_turn_returns(self) -> None:
        cases = (
            (
                "shield",
                (0.5,),
                melee.PlayerState(action=melee.Action.STANDING, on_ground=True),
                melee.Action.SHIELD_START,
            ),
            (
                "dodge",
                (StickReferenceAxis.LEFT,),
                melee.PlayerState(action=melee.Action.STANDING, on_ground=True),
                melee.Action.ROLL_BACKWARD,
            ),
            (
                "air_dodge",
                (StickReferenceAxis.UP,),
                melee.PlayerState(action=melee.Action.FALLING, on_ground=False),
                melee.Action.AIRDODGE,
            ),
            (
                "ledge_recovery",
                (LedgeRecoveryOption.NEUTRAL_GETUP,),
                melee.PlayerState(
                    action=melee.Action.EDGE_HANGING,
                    on_ground=False,
                    position=melee.Position(x=-20.0, y=0.0),
                ),
                melee.Action.EDGE_GETUP_QUICK,
            ),
            (
                "tilt_turn",
                (),
                melee.PlayerState(action=melee.Action.STANDING, on_ground=True),
                melee.Action.TURNING,
            ),
            (
                "smash_turn",
                (),
                melee.PlayerState(action=melee.Action.RUNNING, on_ground=True),
                melee.Action.TURNING_RUN,
            ),
        )

        for method_name, arguments, player, _expected_action in cases:
            with self.subTest(method=method_name):
                player.character = melee.Character.POPO
                player.nana = melee.PlayerState(character=melee.Character.NANA)
                controller = RecordingSimpleController()
                controls = IceClimbersControls(controller, frame_data=self.frame_data)
                controls.update(melee.GameState(frame=0, players={1: player}), 0)

                result = getattr(controls, method_name)(*arguments)

                if method_name in {"tilt_turn", "smash_turn"}:
                    self.assertIsNone(result)
                else:
                    self.assertIs(result, True)

        controller = RecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)
        controls.update(
            melee.GameState(
                frame=0,
                players={
                    1: melee.PlayerState(
                        character=melee.Character.POPO,
                        action=melee.Action.DASHING,
                        on_ground=True,
                        nana=melee.PlayerState(character=melee.Character.NANA),
                    )
                },
            ),
            0,
        )
        self.assertIsNone(controls.smash_turn())

    def test_ice_climbers_controls_report_platform_drop(self) -> None:
        segment = melee.StageSegment(
            line_id=1,
            start=melee.StagePoint(-3.0, 6.0),
            end=melee.StagePoint(3.0, 6.0),
            kind=melee.StageSurfaceKind.SEMISOLID,
        )
        geometry = melee.StageGeometry(
            stage=melee.Stage.BATTLEFIELD,
            requested_at_frame=0,
            segments=(segment,),
            surfaces=(
                melee.StageSurface(
                    kind=melee.StageSurfaceKind.SEMISOLID,
                    segments=(segment,),
                ),
            ),
        )
        controller = RecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)
        controls.update(
            melee.GameState(
                frame=0,
                players={
                    1: melee.PlayerState(
                        character=melee.Character.POPO,
                        action=melee.Action.STANDING,
                        on_ground=True,
                        position=melee.Position(x=0.0, y=6.0),
                        nana=melee.PlayerState(character=melee.Character.NANA),
                    )
                },
                stage_geometry=geometry,
            ),
            0,
        )

        result = controls.platform_drop()

        self.assertIs(result, True)

    def test_ice_climbers_controls_do_not_expose_hold_ownership(self) -> None:
        self.assertFalse(issubclass(IceClimbersControls, SimpleControls))
        self.assertNotIn("hold", inspect.signature(IceClimbersControls.attack).parameters)
        self.assertFalse(hasattr(IceClimbersControls, "check_hold"))
        self.assertFalse(hasattr(IceClimbersControls, "release"))

    def test_immediate_controls_never_call_packet_predictor(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.POPO,
            action=melee.Action.STANDING,
            on_ground=True,
            nana=melee.PlayerState(character=melee.Character.NANA),
        )
        simple, controller = self.controls(player)
        ice = IceClimbersControls(controller, frame_data=self.frame_data)
        ice.update(melee.GameState(frame=0, players={1: player}), 0)
        with patch(
            "melee.bot.simple_controls.calculate_packet_intent",
            side_effect=AssertionError("immediate controls must not infer packets"),
        ):
            for controls in (simple, ice):
                with self.subTest(controls=type(controls).__name__):
                    self.assertIsNone(controls.press_button(melee.Button.BUTTON_B))
                    self.assertIsNone(controls.tilt_analog(melee.Button.BUTTON_MAIN, 1.0, 0.5))
                    self.assertIsNone(controls.tilt_stick(StickReferenceAxis.UP, 0.0))
                    self.assertIsNone(controls.tilt_turn())
                    self.assertIsNone(controls.smash_turn())
                    for name in (
                        "down_left", "down_right", "up_left", "up_right",
                        "left_up", "left_down", "right_up", "right_down",
                    ):
                        self.assertIsNone(getattr(controls, name)(30.0))
                    self.assertIs(controls.shield(0.5), True)
                    self.assertIs(controls.dodge(StickReferenceAxis.DOWN), True)
                    self.assertIs(controls.taunt(), True)
                    self.assertIsNone(controls.release_all())
                    self.assertIsNotNone(controls.attack(AttackType.JAB))

    def test_popo_ungated_helpers_keep_booleans_when_blocked(self) -> None:
        controller = RecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)
        controls.update(
            melee.GameState(frame=0, players={1: melee.PlayerState(
                character=melee.Character.POPO,
                action=melee.Action.DAMAGE_HIGH_1,
                hitstun_frames_left=8,
                on_ground=True,
            )}),
            0,
        )
        self.assertIs(controls.shield(0.5), True)
        self.assertIs(controls.platform_drop(), True)
        self.assertIs(controls.dodge(StickReferenceAxis.DOWN), True)
        self.assertIs(controls.air_dodge(StickReferenceAxis.UP), True)
        self.assertIs(controls.ledge_recovery(LedgeRecoveryOption.NEUTRAL_GETUP), True)
        self.assertIs(controls.taunt(), True)
        self.assertIsNone(controls.attack(AttackType.JAB))
        self.assertIn(melee.Button.BUTTON_A, controller.buttons)

    def test_ice_climbers_controls_coalesce_same_frame_helpers_into_final_packet(self) -> None:
        controller = PacketRecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)
        game_state = melee.GameState(
            frame=0,
            players={
                1: melee.PlayerState(
                    character=melee.Character.POPO,
                    action=melee.Action.STANDING,
                    on_ground=True,
                    nana=melee.PlayerState(
                        character=melee.Character.NANA,
                        action=melee.Action.STANDING,
                        on_ground=True,
                    ),
                )
            },
        )
        controls.update(game_state, 0)

        controls.press_button(melee.Button.BUTTON_A)
        controls.release_all()
        controls.tilt_stick(StickReferenceAxis.RIGHT, 0.0)
        controls.press_button(melee.Button.BUTTON_B)
        controller.flush()
        game_state.frame = 1
        controls.update(game_state, 1)

        pending = controls.nana_action_queue.pending(1)
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0].id, 1)
        self.assertEqual(pending[0].input_frame, 1)
        self.assertNotIn(melee.Button.BUTTON_A, pending[0].current_packet.buttons)
        self.assertIn(melee.Button.BUTTON_B, pending[0].current_packet.buttons)
        self.assertGreater(pending[0].current_packet.main_stick[0], 0.5)

    def test_ice_climbers_controls_discard_intermediate_same_frame_input(self) -> None:
        controller = PacketRecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)
        game_state = melee.GameState(
            frame=0,
            players={
                1: melee.PlayerState(
                    character=melee.Character.POPO,
                    action=melee.Action.STANDING,
                    on_ground=True,
                    nana=melee.PlayerState(character=melee.Character.NANA),
                )
            },
        )
        controls.update(game_state, 0)
        controls.press_button(melee.Button.BUTTON_A)
        controls.release_all()
        controller.flush()
        game_state.frame = 1
        controls.update(game_state, 1)
        controls.update(game_state, 1)

        pending = controls.nana_action_queue.pending(1)
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0].current_packet, ControllerPacket())

    def test_nana_queue_captures_direct_writes_and_packets_are_immutable(self) -> None:
        controller = PacketRecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)
        game_state = melee.GameState(
            frame=0,
            players={
                1: melee.PlayerState(
                    character=melee.Character.POPO,
                    action=melee.Action.STANDING,
                    on_ground=True,
                    nana=melee.PlayerState(character=melee.Character.NANA),
                )
            },
        )
        controls.update(game_state, 0)
        controller.tilt_analog(melee.Button.BUTTON_MAIN, 0.5, 1.0)
        controller.press_button(melee.Button.BUTTON_B)
        controller.flush()
        game_state.frame = 1
        controls.update(game_state, 1)

        action = controls.nana_action_queue.pending(1)[0]
        self.assertIn(melee.Button.BUTTON_B, action.current_packet.buttons)
        self.assertEqual(action.current_packet.main_stick, (0.5, 1.0))
        with self.assertRaises(AttributeError):
            action.current_packet.buttons.add(melee.Button.BUTTON_A)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            action.current_packet = ControllerPacket()

    def test_nana_queue_first_update_is_baseline_and_packet_executes_six_frames_later(self) -> None:
        controller = PacketRecordingSimpleController()
        controller.press_button(melee.Button.BUTTON_A)
        controller.flush()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)

        def state(frame, action=melee.Action.STANDING):
            return melee.GameState(
                frame=frame,
                players={
                    1: melee.PlayerState(
                        character=melee.Character.POPO,
                        action=melee.Action.STANDING,
                        on_ground=True,
                        nana=melee.PlayerState(
                            character=melee.Character.NANA,
                            action=action,
                            on_ground=True,
                        ),
                    )
                },
            )

        controls.update(state(0), 0)
        self.assertEqual(controls.nana_action_queue.pending(0), ())
        controller.release_all()
        controller.flush()
        controls.update(state(1), 1)
        action = controls.nana_action_queue.pending(1)[0]
        self.assertEqual(action.execution_frame - action.input_frame, NANA_INPUT_DELAY_FRAMES)
        for frame in range(2, 7):
            controls.update(state(frame), frame)
            self.assertEqual(controls.nana_action_queue.drain(frame), ())
        controls.update(state(7), 7)
        result = controls.nana_action_queue.drain(7)[0]
        self.assertIs(result.status, NanaActionStatus.EXECUTED)
        self.assertIsNone(result.output)

    def test_nana_evaluation_uses_execution_pre_state_without_controller_writes(self) -> None:
        controller = PacketRecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)

        def state(frame, action=melee.Action.STANDING, *, nana=True):
            received = melee.ControllerState()
            received.processed_button[melee.Button.BUTTON_A] = frame == 7
            follower = (
                melee.PlayerState(
                    character=melee.Character.NANA,
                    action=action,
                    on_ground=True,
                    controller_state=received,
                )
                if nana
                else None
            )
            return melee.GameState(
                frame=frame,
                players={
                    1: melee.PlayerState(
                        character=melee.Character.POPO,
                        action=melee.Action.STANDING,
                        on_ground=True,
                        nana=follower,
                    )
                },
            )

        controls.update(state(0), 0)
        controls.press_button(melee.Button.BUTTON_A)
        controller.flush()
        controls.update(state(1), 1)
        writes_before = tuple(controller.pending_operations)
        for frame in range(2, 7):
            controls.update(state(frame), frame)
        controls.update(state(7, melee.Action.NEUTRAL_ATTACK_1), 7)

        result = controls.nana_action_queue.drain(7)[0]
        self.assertEqual(tuple(controller.pending_operations), writes_before)
        self.assertIsInstance(result.output, AttackFrameData)
        self.assertIs(result.output.action, melee.Action.NEUTRAL_ATTACK_1)

    def test_nana_delayed_airborne_z_and_shoulder_inputs(self) -> None:
        for case in ("z", "z_cstick", "analog", "digital"):
            with self.subTest(case=case):
                controller = PacketRecordingSimpleController()
                controls = IceClimbersControls(controller, frame_data=self.frame_data)

                def state(frame, case=case):
                    received = melee.ControllerState()
                    action = melee.Action.FALLING
                    if frame == 7:
                        if case in {"z", "z_cstick"}:
                            received.processed_button[melee.Button.BUTTON_Z] = True
                            received.processed_button[melee.Button.BUTTON_A] = True
                            received.l_shoulder = 0.35
                            action = melee.Action.NAIR
                            if case == "z_cstick":
                                received.c_stick = (0.5, 1.0)
                                action = melee.Action.UAIR
                        elif case == "analog":
                            received.l_shoulder = 0.5
                        else:
                            received.processed_button[melee.Button.BUTTON_L] = True
                            received.l_shoulder = 1.0
                            action = melee.Action.AIRDODGE
                    return melee.GameState(frame=frame, players={1: melee.PlayerState(
                        character=melee.Character.POPO,
                        nana=melee.PlayerState(
                            character=melee.Character.NANA,
                            action=action,
                            on_ground=False,
                            controller_state=received,
                        ),
                    )})

                controls.update(state(0), 0)
                if case in {"z", "z_cstick"}:
                    controls.press_button(melee.Button.BUTTON_Z)
                    if case == "z_cstick":
                        controls.tilt_analog(melee.Button.BUTTON_C, 0.5, 1.0)
                elif case == "analog":
                    controls.shield(0.5)
                else:
                    controls.press_button(melee.Button.BUTTON_L)
                controller.flush()
                writes = tuple(controller.pending_operations)
                for frame in range(1, 8):
                    controls.update(state(frame), frame)
                result = controls.nana_action_queue.drain(7)[0]
                self.assertIs(result.status, NanaActionStatus.EXECUTED)
                self.assertEqual(tuple(controller.pending_operations), writes)
                if case in {"z", "z_cstick"}:
                    self.assertIsInstance(result.output, AttackFrameData)
                    expected = melee.Action.UAIR if case == "z_cstick" else melee.Action.NAIR
                    self.assertIs(result.output.action, expected)
                elif case == "analog":
                    self.assertIsNone(result.output)
                else:
                    self.assertIsInstance(result.output, ActionFrameData)
                    self.assertIs(result.output.action, melee.Action.AIRDODGE)

    def test_nana_confirmation_requires_received_packet_and_fresh_edge(self) -> None:
        for case in ("matching", "neutral", "physical_only", "held", "different_attack", "cpu_transition"):
            with self.subTest(case=case):
                controller = PacketRecordingSimpleController()
                controls = IceClimbersControls(controller, frame_data=self.frame_data)

                def state(frame, case=case):
                    received = melee.ControllerState()
                    received.processed_button[melee.Button.BUTTON_A] = (
                        (case == "matching" and frame == 7)
                        or (case == "held" and frame >= 6)
                        or (case == "different_attack" and frame == 7)
                    )
                    if case == "physical_only" and frame == 7:
                        received.button[melee.Button.BUTTON_A] = True
                    if case == "different_attack" and frame == 7:
                        received.main_stick = (0.5, 0.7)
                    return melee.GameState(frame=frame, players={1: melee.PlayerState(
                        character=melee.Character.POPO,
                        nana_mode=(
                            NanaMode.CPU_RETURNING
                            if case == "cpu_transition" and frame >= 6
                            else NanaMode.FOLLOWER
                        ),
                        nana=melee.PlayerState(
                            character=melee.Character.NANA,
                            action=melee.Action.NEUTRAL_ATTACK_1 if frame == 7 else melee.Action.STANDING,
                            on_ground=True,
                            controller_state=received,
                        ),
                    )})

                controls.update(state(0), 0)
                controller.press_button(melee.Button.BUTTON_A)
                controller.flush()
                writes = tuple(controller.pending_operations)
                for frame in range(1, 8):
                    controls.update(state(frame), frame)
                result = controls.nana_action_queue.drain(7)[0]
                self.assertIs(result.status, NanaActionStatus.EXECUTED)
                self.assertEqual(tuple(controller.pending_operations), writes)
                if case == "matching":
                    self.assertIsInstance(result.output, AttackFrameData)
                    self.assertIs(result.output.action, melee.Action.NEUTRAL_ATTACK_1)
                else:
                    self.assertIsNone(result.output)

    def test_nana_queue_reports_absent_execution_and_resets_future_packets(self) -> None:
        controller = PacketRecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)

        def state(frame, *, nana=True):
            return melee.GameState(
                frame=frame,
                players={
                    1: melee.PlayerState(
                        character=melee.Character.POPO,
                        nana=melee.PlayerState(character=melee.Character.NANA) if nana else None,
                    )
                },
            )

        controls.update(state(0), 0)
        controls.press_button(melee.Button.BUTTON_A)
        controller.flush()
        for frame in range(1, 7):
            controls.update(state(frame), frame)
        controls.update(state(7, nana=False), 7)

        results = controls.nana_action_queue.drain(7)
        self.assertIs(results[0].status, NanaActionStatus.NANA_ABSENT)
        self.assertTrue(all(result.status is NanaActionStatus.RESET for result in results[1:]))

    def test_ice_climbers_controls_repeated_jab_requests_preserve_button_edges(self) -> None:
        controller = PacketRecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)

        for frame in range(3):
            game_state = melee.GameState(
                frame=frame,
                players={
                    1: melee.PlayerState(
                        character=melee.Character.POPO,
                        action=melee.Action.STANDING,
                        on_ground=True,
                        nana=melee.PlayerState(character=melee.Character.NANA),
                    )
                },
            )
            controls.update(game_state, frame)
            result = controls.attack(AttackType.JAB)
            self.assertIsInstance(result, AttackFrameData)
            controller.flush()

        self.assertEqual(
            [melee.Button.BUTTON_A in buttons for buttons, _ in controller.packets],
            [True, False, True],
        )

    def test_nana_action_queue_reports_absence_gaps_and_rollback(self) -> None:
        controller = PacketRecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)

        def state(frame):
            return melee.GameState(
                frame=frame,
                players={
                    1: melee.PlayerState(
                        character=melee.Character.POPO,
                        nana=melee.PlayerState(
                            character=melee.Character.NANA,
                            action=melee.Action.STANDING,
                            on_ground=True,
                        ),
                    )
                },
            )

        controls.update(state(0), 0)
        controls.attack(AttackType.JAB)
        controller.flush()
        controls.update(state(1), 1)
        controls.update(state(8), 8)
        completed = controls.nana_action_queue.drain(8)
        self.assertEqual([result.status for result in completed], [NanaActionStatus.FRAME_SKIPPED])

        controller.release_all()
        controller.flush()
        controls.update(state(9), 9)
        controls.update(state(10), 10)
        controls.update(state(9), 9)
        reset = controls.nana_action_queue.drain(9)
        self.assertTrue(reset)
        self.assertTrue(all(result.status is NanaActionStatus.RESET for result in reset))

    def test_ice_climbers_controls_require_current_frame_binding(self) -> None:
        controller = RecordingSimpleController()
        controls = IceClimbersControls(controller, frame_data=self.frame_data)
        game_state = melee.GameState(
            frame=4,
            players={
                1: melee.PlayerState(
                    character=melee.Character.POPO,
                    nana=melee.PlayerState(character=melee.Character.NANA),
                )
            },
        )

        with self.assertRaisesRegex(RuntimeError, "update"):
            controls.release_all()
        with self.assertRaisesRegex(ValueError, "match game_state.frame"):
            controls.update(game_state, 3)
        controls.update(game_state, 4)
        with self.assertRaisesRegex(ValueError, "advanced"):
            controls.nana_action_queue.pending(3)

    def test_axis_types_restrict_facing_and_dodge_apis(self) -> None:
        self.assertEqual(
            set(get_args(HorizontalStickReferenceAxis)),
            {StickReferenceAxis.LEFT, StickReferenceAxis.RIGHT},
        )
        self.assertEqual(
            set(get_args(GroundDodgeStickReferenceAxis)),
            {
                StickReferenceAxis.LEFT,
                StickReferenceAxis.RIGHT,
                StickReferenceAxis.DOWN,
            },
        )
        self.assertEqual(
            get_type_hints(CharacterState.forward_axis)["return"],
            HorizontalStickReferenceAxis,
        )
        self.assertEqual(
            get_type_hints(CharacterState.backward_axis)["return"],
            HorizontalStickReferenceAxis,
        )
        self.assertEqual(
            get_type_hints(SimpleControls.dodge)["direction"],
            GroundDodgeStickReferenceAxis,
        )

    def test_character_state_axes_use_default_facing_when_port_is_absent(self) -> None:
        character_state = CharacterState(melee.GameState(), 1, frame_data=self.frame_data)

        self.assertIs(character_state.forward_axis(), StickReferenceAxis.RIGHT)
        self.assertIs(character_state.backward_axis(), StickReferenceAxis.LEFT)

    def test_ledge_recovery_holds_toward_stage_for_replay_facing_values(self) -> None:
        for x, facing, expected_x in (
            (-68.4, np.bool_(True), 1.0),
            (68.4, np.bool_(False), 0.0),
        ):
            for option in (
                LedgeRecoveryOption.DODGE_GETUP,
                LedgeRecoveryOption.ATTACK_GETUP,
                LedgeRecoveryOption.JUMP_RECOVERY,
            ):
                with self.subTest(x=x, option=option):
                    player = melee.PlayerState(
                        action=melee.Action.EDGE_HANGING,
                        facing=facing,
                        position=melee.Position(x=np.float32(x)),
                    )
                    controls, controller = self.controls(player)

                    self.assertTrue(controls.ledge_recovery(option))
                    self.assertEqual(controller.main_stick[0], expected_x)

    def test_turn_helpers_request_weak_and_full_backward_inputs(self) -> None:
        for facing, tilt_coordinates, smash_coordinates in (
            (True, (0.25, 0.5), (0.0, 0.5)),
            (False, (0.75, 0.5), (1.0, 0.5)),
        ):
            with self.subTest(facing=facing):
                player = melee.PlayerState(facing=facing)
                controls, controller = self.controls(player)
                controller.buttons.add(melee.Button.BUTTON_A)
                controller.c_stick = (0.0, 1.0)

                controls.tilt_turn()

                self.assertEqual(controller.main_stick, tilt_coordinates)
                self.assertEqual(controller.c_stick, (0.0, 1.0))
                self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})

                controls.smash_turn()

                self.assertEqual(controller.main_stick, smash_coordinates)
                self.assertEqual(controller.c_stick, (0.0, 1.0))
                self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})

    def test_shield_clamps_positive_strength_to_first_usable_trigger_step(self) -> None:
        for strength, expected in (
            (0.0001, MIN_SHIELD),
            (0.3, MIN_SHIELD),
            (0.5, 0.5),
            (1.0, 1.0),
        ):
            with self.subTest(strength=strength):
                player = melee.PlayerState(action=melee.Action.STANDING, on_ground=True)
                controls, controller = self.controls(player)
                controller.main_stick = (0.25, 0.75)
                controller.c_stick = (0.75, 0.25)
                controller.buttons.update(
                    {
                        melee.Button.BUTTON_A,
                        melee.Button.BUTTON_L,
                        melee.Button.BUTTON_R,
                    }
                )
                controller.shoulders[melee.Button.BUTTON_R] = 0.9

                self.assertTrue(controls.shield(strength))
                self.assertEqual(controller.main_stick, (0.25, 0.75))
                self.assertEqual(controller.c_stick, (0.75, 0.25))
                expected_buttons = {melee.Button.BUTTON_A}
                if strength == 1.0:
                    expected_buttons.add(melee.Button.BUTTON_L)
                self.assertEqual(controller.buttons, expected_buttons)
                self.assertEqual(controller.shoulders[melee.Button.BUTTON_L], expected)
                self.assertEqual(controller.shoulders[melee.Button.BUTTON_R], 0.0)

    def test_min_shield_is_exported_from_bot_api(self) -> None:
        self.assertEqual(MIN_SHIELD, 43.0 / 140.0)

    def test_shield_pretransforms_strength_when_analog_correction_is_disabled(self) -> None:
        for strength in (0.0001, 0.5, 1.0):
            with self.subTest(strength=strength):
                player = melee.PlayerState(action=melee.Action.STANDING, on_ground=True)
                controller = RecordingSimpleController(analog_input_correction_enabled=False)
                controls, _ = self.controls(player, controller)

                self.assertTrue(controls.shield(strength))
                self.assertAlmostEqual(
                    controller.shoulders[melee.Button.BUTTON_L],
                    melee.fix_analog_trigger(max(strength, MIN_SHIELD)),
                )

    def test_shield_zero_releases_in_any_character_state(self) -> None:
        player = melee.PlayerState(action=melee.Action.FALLING, on_ground=False)
        controls, controller = self.controls(player)
        controller.main_stick = (0.25, 0.75)
        controller.buttons.update(
            {
                melee.Button.BUTTON_A,
                melee.Button.BUTTON_L,
                melee.Button.BUTTON_R,
            }
        )
        controller.shoulders[melee.Button.BUTTON_L] = 0.5
        controller.shoulders[melee.Button.BUTTON_R] = 0.75

        self.assertTrue(controls.shield(0.0))
        self.assertEqual(controller.main_stick, (0.25, 0.75))
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})
        self.assertEqual(
            controller.shoulders,
            {
                melee.Button.BUTTON_L: 0.0,
                melee.Button.BUTTON_R: 0.0,
            },
        )

    def test_shield_can_adjust_strength_while_already_shielding(self) -> None:
        player = melee.PlayerState(action=melee.Action.SHIELD_STUN, on_ground=True)
        controls, controller = self.controls(player)

        self.assertTrue(controls.shield(0.6))
        self.assertEqual(controller.shoulders[melee.Button.BUTTON_L], 0.6)

    def test_shield_rejects_ineligible_state_without_changing_inputs(self) -> None:
        player = melee.PlayerState(action=melee.Action.FALLING, on_ground=False)
        controls, controller = self.controls(player)
        controller.main_stick = (0.25, 0.75)
        controller.buttons.add(melee.Button.BUTTON_A)
        controller.shoulders[melee.Button.BUTTON_R] = 0.75

        self.assertFalse(controls.shield(0.5))
        self.assertEqual(controller.main_stick, (0.25, 0.75))
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})
        self.assertEqual(controller.shoulders[melee.Button.BUTTON_R], 0.75)

    def test_shield_rejects_invalid_strength_without_changing_inputs(self) -> None:
        player = melee.PlayerState(action=melee.Action.STANDING, on_ground=True)
        controls, controller = self.controls(player)
        controller.buttons.add(melee.Button.BUTTON_A)
        controller.shoulders[melee.Button.BUTTON_R] = 0.75

        for strength in (math.nan, math.inf, -math.inf, -0.0001, 1.0001):
            with (
                self.subTest(strength=strength),
                self.assertRaisesRegex(ValueError, "strength must be finite"),
            ):
                controls.shield(strength)
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})
        self.assertEqual(controller.shoulders[melee.Button.BUTTON_R], 0.75)

    def test_dodge_applies_roll_and_spot_dodge_inputs(self) -> None:
        for direction, dodge_button, expected_stick in (
            (StickReferenceAxis.LEFT, melee.Button.BUTTON_L, (0.0, 0.5)),
            (StickReferenceAxis.RIGHT, melee.Button.BUTTON_R, (1.0, 0.5)),
            (StickReferenceAxis.DOWN, melee.Button.BUTTON_L, (0.5, 0.0)),
        ):
            with self.subTest(direction=direction, dodge_button=dodge_button):
                player = melee.PlayerState(action=melee.Action.STANDING, on_ground=True)
                controls, controller = self.controls(player)
                controller.c_stick = (1.0, 1.0)
                controller.buttons.add(melee.Button.BUTTON_A)
                controller.shoulders[melee.Button.BUTTON_L] = 0.75
                controller.shoulders[melee.Button.BUTTON_R] = 0.25

                self.assertTrue(controls.dodge(direction, dodge_button=dodge_button))
                self.assertEqual(controller.main_stick, expected_stick)
                self.assertEqual(controller.c_stick, (0.5, 0.5))
                self.assertEqual(controller.buttons, {dodge_button})
                self.assertEqual(
                    controller.shoulders,
                    {
                        melee.Button.BUTTON_L: 0.0,
                        melee.Button.BUTTON_R: 0.0,
                    },
                )

    def test_dodge_rejects_invalid_direction_and_button(self) -> None:
        player = melee.PlayerState(action=melee.Action.STANDING, on_ground=True)
        controls, controller = self.controls(player)
        controller.main_stick = (0.25, 0.75)
        controller.c_stick = (0.75, 0.25)
        controller.buttons.add(melee.Button.BUTTON_A)
        controller.shoulders[melee.Button.BUTTON_R] = 0.25

        for direction in (StickReferenceAxis.UP,):
            with self.subTest(direction=direction), self.assertRaisesRegex(ValueError, "LEFT.*DOWN"):
                controls.dodge(direction)
        with self.assertRaisesRegex(ValueError, "BUTTON_L or Button.BUTTON_R"):
            controls.dodge(StickReferenceAxis.LEFT, dodge_button=melee.Button.BUTTON_A)
        self.assertEqual(controller.main_stick, (0.25, 0.75))
        self.assertEqual(controller.c_stick, (0.75, 0.25))
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})
        self.assertEqual(controller.shoulders[melee.Button.BUTTON_R], 0.25)

    def test_dodge_preserves_pending_inputs_when_state_is_ineligible(self) -> None:
        player = melee.PlayerState(action=melee.Action.WALK_SLOW, on_ground=True)
        controls, controller = self.controls(player)
        controller.main_stick = (0.25, 0.75)
        controller.c_stick = (0.75, 0.25)
        controller.buttons.add(melee.Button.BUTTON_A)
        controller.shoulders[melee.Button.BUTTON_L] = 0.75

        self.assertFalse(controls.dodge(StickReferenceAxis.LEFT))
        self.assertEqual(controller.main_stick, (0.25, 0.75))
        self.assertEqual(controller.c_stick, (0.75, 0.25))
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})
        self.assertEqual(controller.shoulders[melee.Button.BUTTON_L], 0.75)

    def test_dodge_rejects_directions_the_current_iasa_cannot_select(self) -> None:
        for action, facing, direction, expected in (
            (melee.Action.DASHING, True, StickReferenceAxis.RIGHT, True),
            (melee.Action.DASHING, True, StickReferenceAxis.LEFT, False),
            (melee.Action.DASHING, True, StickReferenceAxis.DOWN, False),
            (melee.Action.DASHING, False, StickReferenceAxis.LEFT, True),
            (melee.Action.DASHING, False, StickReferenceAxis.RIGHT, False),
            (melee.Action.SHIELD_RELEASE, True, StickReferenceAxis.DOWN, True),
            (melee.Action.SHIELD_RELEASE, True, StickReferenceAxis.LEFT, False),
            (melee.Action.SHIELD_RELEASE, True, StickReferenceAxis.RIGHT, False),
        ):
            with self.subTest(
                action=action,
                facing=facing,
                direction=direction,
            ):
                player = melee.PlayerState(
                    action=action,
                    on_ground=True,
                    facing=facing,
                )
                controls, controller = self.controls(player)
                controller.main_stick = (0.25, 0.75)
                controller.buttons.add(melee.Button.BUTTON_A)

                self.assertEqual(controls.dodge(direction), expected)
                if not expected:
                    self.assertEqual(controller.main_stick, (0.25, 0.75))
                    self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})

    def test_yoshi_guard_off_allows_only_spot_dodge(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.YOSHI,
            action=melee.Action(343),
            on_ground=True,
        )
        for direction, expected in (
            (StickReferenceAxis.LEFT, False),
            (StickReferenceAxis.RIGHT, False),
            (StickReferenceAxis.DOWN, True),
        ):
            with self.subTest(direction=direction):
                controls, controller = self.controls(player)
                controller.main_stick = (0.25, 0.75)
                controller.buttons.add(melee.Button.BUTTON_A)

                self.assertEqual(controls.dodge(direction), expected)
                if expected:
                    self.assertEqual(controller.main_stick, (0.5, 0.0))
                    self.assertEqual(controller.buttons, {melee.Button.BUTTON_L})
                else:
                    self.assertEqual(controller.main_stick, (0.25, 0.75))
                    self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})

    def test_air_dodge_applies_arbitrary_stick_direction(self) -> None:
        player = melee.PlayerState(action=melee.Action.FALLING, on_ground=False)
        controls, controller = self.controls(player)
        controller.c_stick = (1.0, 1.0)
        controller.buttons.add(melee.Button.BUTTON_A)
        controller.shoulders[melee.Button.BUTTON_L] = 0.75
        controller.shoulders[melee.Button.BUTTON_R] = 0.25
        expected = stick_coordinates(
            StickReferenceAxis.DOWN,
            -45.0,
            magnitude=0.8,
        )

        self.assertTrue(
            controls.air_dodge(
                StickReferenceAxis.DOWN,
                -45.0,
                magnitude=0.8,
                dodge_button=melee.Button.BUTTON_R,
            )
        )
        self.assertAlmostEqual(controller.main_stick[0], expected[0])
        self.assertAlmostEqual(controller.main_stick[1], expected[1])
        self.assertEqual(controller.c_stick, (0.5, 0.5))
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_R})
        self.assertEqual(
            controller.shoulders,
            {
                melee.Button.BUTTON_L: 0.0,
                melee.Button.BUTTON_R: 0.0,
            },
        )

    def test_air_dodge_preserves_pending_inputs_when_state_is_ineligible(self) -> None:
        player = melee.PlayerState(action=melee.Action.TUMBLING, on_ground=False)
        controls, controller = self.controls(player)
        controller.main_stick = (0.25, 0.75)
        controller.c_stick = (0.75, 0.25)
        controller.buttons.add(melee.Button.BUTTON_A)
        controller.shoulders[melee.Button.BUTTON_R] = 0.25

        self.assertFalse(controls.air_dodge(StickReferenceAxis.UP))
        self.assertEqual(controller.main_stick, (0.25, 0.75))
        self.assertEqual(controller.c_stick, (0.75, 0.25))
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})
        self.assertEqual(controller.shoulders[melee.Button.BUTTON_R], 0.25)

    def test_air_dodge_validates_stick_and_button_inputs(self) -> None:
        player = melee.PlayerState(action=melee.Action.FALLING, on_ground=False)
        controls, controller = self.controls(player)
        controller.main_stick = (0.25, 0.75)
        controller.c_stick = (0.75, 0.25)
        controller.buttons.add(melee.Button.BUTTON_A)
        controller.shoulders[melee.Button.BUTTON_L] = 0.75

        with self.assertRaisesRegex(ValueError, "angle_degrees must be finite"):
            controls.air_dodge(StickReferenceAxis.UP, math.nan)
        with self.assertRaisesRegex(ValueError, "magnitude must be between"):
            controls.air_dodge(StickReferenceAxis.UP, magnitude=1.01)
        with self.assertRaisesRegex(ValueError, "BUTTON_L or Button.BUTTON_R"):
            controls.air_dodge(
                StickReferenceAxis.UP,
                dodge_button=melee.Button.BUTTON_Z,
            )
        self.assertEqual(controller.main_stick, (0.25, 0.75))
        self.assertEqual(controller.c_stick, (0.75, 0.25))
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})
        self.assertEqual(controller.shoulders[melee.Button.BUTTON_L], 0.75)

    def test_directional_stick_helpers_rotate_toward_named_axis(self) -> None:
        cases = (
            ("down_left", StickReferenceAxis.DOWN, -1.0),
            ("down_right", StickReferenceAxis.DOWN, 1.0),
            ("up_left", StickReferenceAxis.UP, 1.0),
            ("up_right", StickReferenceAxis.UP, -1.0),
            ("left_up", StickReferenceAxis.LEFT, -1.0),
            ("left_down", StickReferenceAxis.LEFT, 1.0),
            ("right_up", StickReferenceAxis.RIGHT, 1.0),
            ("right_down", StickReferenceAxis.RIGHT, -1.0),
        )
        player = melee.PlayerState()
        for method_name, reference_axis, sign in cases:
            for angle_degrees in (0.0, 15.0, 90.0):
                for magnitude in (0.0, 0.4, 1.0):
                    for stick in (melee.Button.BUTTON_MAIN, melee.Button.BUTTON_C):
                        with self.subTest(
                            method=method_name,
                            angle=angle_degrees,
                            magnitude=magnitude,
                            stick=stick,
                        ):
                            controls, controller = self.controls(player)
                            method = getattr(controls, method_name)

                            method(angle_degrees, magnitude=magnitude, stick=stick)

                            expected = stick_coordinates(
                                reference_axis,
                                sign * angle_degrees,
                                magnitude=magnitude,
                            )
                            actual = controller.main_stick if stick is melee.Button.BUTTON_MAIN else controller.c_stick
                            other = controller.c_stick if stick is melee.Button.BUTTON_MAIN else controller.main_stick
                            self.assertEqual(actual, expected)
                            self.assertEqual(other, (0.5, 0.5))

    def test_directional_stick_helpers_reject_angles_outside_quadrant(self) -> None:
        player = melee.PlayerState()
        controls, controller = self.controls(player)
        method_names = (
            "down_left",
            "down_right",
            "up_left",
            "up_right",
            "left_up",
            "left_down",
            "right_up",
            "right_down",
        )

        for method_name in method_names:
            method = getattr(controls, method_name)
            for angle_degrees in (math.nan, math.inf, -math.inf, -0.0001, 90.0001):
                with (
                    self.subTest(method=method_name, angle=angle_degrees),
                    self.assertRaisesRegex(ValueError, "between 0 and 90"),
                ):
                    method(angle_degrees)
            for magnitude in (math.nan, math.inf, -math.inf, -0.0001, 1.0001):
                with (
                    self.subTest(method=method_name, magnitude=magnitude),
                    self.assertRaisesRegex(ValueError, "magnitude must"),
                ):
                    method(15.0, magnitude=magnitude)

        with self.assertRaisesRegex(ValueError, "Invalid button type"):
            controls.down_right(15.0, stick=melee.Button.BUTTON_A)

        self.assertEqual(controller.main_stick, (0.5, 0.5))
        self.assertEqual(controller.c_stick, (0.5, 0.5))

    def test_absolute_ground_attacks_ignore_facing(self) -> None:
        cases = (
            (AttackType.LTILT, 0.325, melee.Button.BUTTON_A, False),
            (AttackType.RTILT, 0.675, melee.Button.BUTTON_A, False),
            (AttackType.LSMASH, 0.0, melee.Button.BUTTON_A, True),
            (AttackType.RSMASH, 1.0, melee.Button.BUTTON_A, True),
            (AttackType.LSPECIAL, 0.0, melee.Button.BUTTON_B, False),
            (AttackType.RSPECIAL, 1.0, melee.Button.BUTTON_B, False),
        )
        for facing in (False, True):
            for attack_type, stick_x, button, charging in cases:
                with self.subTest(facing=facing, attack_type=attack_type):
                    player = melee.PlayerState(
                        character=melee.Character.MARTH,
                        action=melee.Action.STANDING,
                        on_ground=True,
                        facing=facing,
                    )
                    controls, controller = self.controls(player)
                    result = controls.attack(attack_type)
                    self.assertIsInstance(result, Hold)
                    self.assertEqual(controller.main_stick, (stick_x, 0.5))
                    self.assertEqual(controller.buttons, {button})
                    self.assertEqual(result.charging, charging)

    def test_ground_tilts_stay_below_smash_deflection(self) -> None:
        cases = (
            (True, AttackType.FTILT, AttackType.FSMASH, (0.675, 0.5), (1.0, 0.5)),
            (False, AttackType.FTILT, AttackType.FSMASH, (0.325, 0.5), (0.0, 0.5)),
            (True, AttackType.LTILT, AttackType.LSMASH, (0.325, 0.5), (0.0, 0.5)),
            (True, AttackType.RTILT, AttackType.RSMASH, (0.675, 0.5), (1.0, 0.5)),
            (True, AttackType.UTILT, AttackType.USMASH, (0.5, 0.675), (0.5, 1.0)),
            (True, AttackType.DTILT, AttackType.DSMASH, (0.5, 0.325), (0.5, 0.0)),
        )
        for facing, tilt, smash, tilt_stick, smash_stick in cases:
            with self.subTest(facing=facing, tilt=tilt, smash=smash):
                player = melee.PlayerState(
                    character=melee.Character.MARTH,
                    action=melee.Action.STANDING,
                    on_ground=True,
                    facing=facing,
                )
                tilt_controls, tilt_controller = self.controls(player)
                smash_controls, smash_controller = self.controls(player)

                self.assertIsInstance(tilt_controls.attack(tilt), Hold)
                self.assertIsInstance(smash_controls.attack(smash), Hold)
                self.assertEqual(tilt_controller.main_stick, tilt_stick)
                self.assertEqual(smash_controller.main_stick, smash_stick)

    def test_jab_retry_commits_press_release_press_packets(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controller = PacketRecordingSimpleController()
        controls, _ = self.controls(player, controller)
        hold = controls.attack(AttackType.JAB)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)
        controller.flush()

        retry_controls, _ = self.controls(player, controller, frame=1)
        self.assertIs(retry_controls.attack(AttackType.JAB, hold=hold), hold)
        self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)
        self.assertNotIn(
            ("press_button", melee.Button.BUTTON_A),
            controller.pending_operations,
        )
        controller.flush()

        second_retry_controls, _ = self.controls(player, controller, frame=2)
        self.assertIs(second_retry_controls.attack(AttackType.JAB, hold=hold), hold)
        controller.flush()

        self.assertEqual(
            [melee.Button.BUTTON_A in buttons for buttons, _ in controller.packets],
            [True, False, True],
        )

    def test_jab_start_neutralizes_pending_or_held_a_before_pressing(self) -> None:
        for initial_a_state in ("pending", "held", "observed"):
            with self.subTest(initial_a_state=initial_a_state):
                player = melee.PlayerState(
                    character=melee.Character.FOX,
                    action=melee.Action.STANDING,
                    on_ground=True,
                )
                controller = PacketRecordingSimpleController()
                if initial_a_state in {"pending", "held"}:
                    controller.press_button(melee.Button.BUTTON_A)
                if initial_a_state == "held":
                    controller.flush()
                elif initial_a_state == "pending":
                    controller.pending_operations.clear()
                else:
                    player.controller_state.button[melee.Button.BUTTON_A] = True

                controls, _ = self.controls(player, controller)
                hold = controls.attack(AttackType.JAB)
                self.assertIsInstance(hold, Hold)
                assert isinstance(hold, Hold)
                self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)
                self.assertNotIn(
                    ("press_button", melee.Button.BUTTON_A),
                    controller.pending_operations,
                )
                controller.flush()

                retry_controls, _ = self.controls(player, controller, frame=1)
                self.assertIs(retry_controls.attack(AttackType.JAB, hold=hold), hold)
                controller.flush()
                if initial_a_state == "observed":
                    self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)
                    player.controller_state.button[melee.Button.BUTTON_A] = False
                    retry_controls, _ = self.controls(player, controller, frame=2)
                    self.assertIs(retry_controls.attack(AttackType.JAB, hold=hold), hold)
                    controller.flush()
                self.assertEqual(
                    [melee.Button.BUTTON_A in buttons for buttons, _ in controller.packets[-2:]],
                    [False, True],
                )

    def test_observed_jab_finishes_with_a_released(self) -> None:
        standing = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controller = PacketRecordingSimpleController()
        controls, _ = self.controls(standing, controller)
        hold = controls.attack(AttackType.JAB)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)
        controller.flush()

        jabbing = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.NEUTRAL_ATTACK_1,
            on_ground=True,
        )
        active_controls, _ = self.controls(jabbing, controller, frame=1)
        self.assertIsInstance(
            active_controls.attack(AttackType.JAB, hold=hold),
            AttackFrameData,
        )
        self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)
        controller.flush()
        self.assertEqual(
            [melee.Button.BUTTON_A in buttons for buttons, _ in controller.packets],
            [True, False],
        )

    def test_jab_same_frame_retry_does_not_release_and_repress(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controller = PacketRecordingSimpleController()
        controls, _ = self.controls(player, controller, frame=7)
        hold = controls.attack(AttackType.JAB)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)
        initial_operations = tuple(controller.pending_operations)

        self.assertIs(controls.attack(AttackType.JAB, hold=hold), hold)

        self.assertEqual(tuple(controller.pending_operations), initial_operations)
        self.assertEqual(
            controller.pending_operations.count(("press_button", melee.Button.BUTTON_A)),
            1,
        )

    def test_jab_timeout_and_interruption_release_pending_a(self) -> None:
        standing = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        interrupted = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.DAMAGE_HIGH_1,
            on_ground=True,
            hitstun_frames_left=5,
        )
        for terminal_player, frame in ((standing, 12), (interrupted, 1)):
            with self.subTest(frame=frame, action=terminal_player.action):
                controller = PacketRecordingSimpleController()
                controls, _ = self.controls(standing, controller)
                hold = controls.attack(AttackType.JAB)
                self.assertIsInstance(hold, Hold)
                assert isinstance(hold, Hold)
                controller.flush()

                terminal_controls, _ = self.controls(terminal_player, controller, frame=frame)
                self.assertIsNone(terminal_controls.attack(AttackType.JAB, hold=hold))
                self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)
                controller.flush()
                self.assertEqual(
                    [melee.Button.BUTTON_A in buttons for buttons, _ in controller.packets],
                    [True, False],
                )

    def test_jab_private_edge_state_preserves_hold_equality_and_hash(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controller = PacketRecordingSimpleController()
        controls, _ = self.controls(player, controller)
        hold = controls.attack(AttackType.JAB)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)
        equivalent = dataclasses.replace(hold)
        original_hash = hash(hold)
        controller.flush()

        retry_controls, _ = self.controls(player, controller, frame=1)
        self.assertIs(retry_controls.attack(AttackType.JAB, hold=hold), hold)

        self.assertNotIn("_jab_a_pending", inspect.signature(Hold).parameters)
        self.assertNotIn("_jab_last_input_frame", inspect.signature(Hold).parameters)
        self.assertEqual(hold, equivalent)
        self.assertEqual(hash(hold), original_hash)
        self.assertEqual(hash(hold), hash(equivalent))

    def test_non_jab_commit_retry_remains_continuously_held(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
            facing=True,
        )
        controller = PacketRecordingSimpleController()
        controls, _ = self.controls(player, controller)
        hold = controls.attack(AttackType.FTILT)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)
        controller.flush()

        retry_controls, _ = self.controls(player, controller, frame=1)
        self.assertIs(retry_controls.attack(AttackType.FTILT, hold=hold), hold)
        controller.flush()

        self.assertEqual(
            [melee.Button.BUTTON_A in buttons for buttons, _ in controller.packets],
            [True, True],
        )

    def test_ground_tilts_have_quantization_margin_from_each_smash_threshold(
        self,
    ) -> None:
        cases = (
            (True, AttackType.FTILT, 0, 0.25, 0.8),
            (False, AttackType.FTILT, 0, -0.8, -0.25),
            (True, AttackType.LTILT, 0, -0.8, -0.25),
            (True, AttackType.RTILT, 0, 0.25, 0.8),
            (True, AttackType.UTILT, 1, 0.25, 0.6625),
            (True, AttackType.DTILT, 1, -0.6625, -0.25),
        )

        def observed_melee_axis(request: float, *, corrected: bool) -> float:
            pipe_axis = fix_analog_stick(request) if corrected else request
            raw_axis = math.floor((pipe_axis - 0.5) * 254)
            return raw_axis / 80

        for facing, attack_type, axis, lower, upper in cases:
            for corrected in (False, True):
                with self.subTest(
                    facing=facing,
                    attack_type=attack_type,
                    corrected=corrected,
                ):
                    player = melee.PlayerState(
                        character=melee.Character.MARTH,
                        action=melee.Action.STANDING,
                        on_ground=True,
                        facing=facing,
                    )
                    controls, controller = self.controls(player)
                    self.assertIsInstance(controls.attack(attack_type), Hold)

                    observed = observed_melee_axis(
                        controller.main_stick[axis],
                        corrected=corrected,
                    )
                    self.assertGreater(observed, lower)
                    self.assertLess(observed, upper)

    def test_release_returns_expected_metadata_before_move_is_observed(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.STANDING,
            on_ground=True,
            facing=True,
        )
        controls, controller = self.controls(player, frame=10)
        hold = controls.attack(AttackType.FSMASH)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)

        hold_hash = hash(hold)
        result = controls.release(hold)

        self.assertIsInstance(result, AttackFrameData)
        self.assertEqual(result.action, melee.Action.FSMASH_MID)
        self.assertEqual(controller.main_stick, (0.5, 0.5))
        self.assertEqual(controller.buttons, set())
        self.assertTrue(hold.released)
        self.assertEqual(hold.release_frame, 10)
        self.assertEqual(hash(hold), hold_hash)
        self.assertFalse(controls.check_hold(hold))
        self.assertIsNone(controls.release(hold))

    def test_rejected_release_does_not_mutate_hold(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, _ = self.controls(player, frame=10)
        hold = controls.attack(AttackType.FTILT)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)

        self.assertIsNone(controls.release(hold))
        self.assertFalse(hold.released)
        self.assertIsNone(hold.release_frame)

    def test_release_rejects_hold_from_another_port_or_character(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, _ = self.controls(player, frame=10)
        hold = controls.attack(AttackType.FSMASH)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)

        for port, character in (
            (2, melee.Character.MARTH),
            (1, melee.Character.FOX),
        ):
            with self.subTest(port=port, character=character):
                other_player = melee.PlayerState(
                    character=character,
                    action=melee.Action.STANDING,
                    on_ground=True,
                )
                other_controls = SimpleControls(
                    melee.GameState(frame=11, players={port: other_player}),
                    port,
                    RecordingSimpleController(),
                    frame_data=self.frame_data,
                )
                self.assertIsNone(other_controls.release(hold))
                self.assertFalse(hold.released)
                self.assertIsNone(hold.release_frame)

    def test_mewtwo_shadow_ball_hold_continues_through_start_and_loop(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.MEWTWO,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, _ = self.controls(player)
        hold = controls.attack(AttackType.NEUTRAL_B)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)

        for frame, action_id in enumerate((341, 342), start=1):
            with self.subTest(action_id=action_id):
                charge_player = melee.PlayerState(
                    character=melee.Character.MEWTWO,
                    action=melee.Action(action_id),
                    on_ground=True,
                )
                charge_controls, _ = self.controls(charge_player, frame=frame)
                self.assertIs(
                    charge_controls.attack(AttackType.NEUTRAL_B, hold=hold),
                    hold,
                )

    def test_smash_hold_counts_only_observed_engine_charge_ticks(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.NESS,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, _ = self.controls(player)
        hold = controls.attack(AttackType.USMASH)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)

        for frame in range(1, 21):
            startup = melee.PlayerState(
                character=melee.Character.NESS,
                action=melee.Action(342),
                action_frame=frame,
                on_ground=True,
            )
            startup_controls, _ = self.controls(startup, frame=frame)
            self.assertIs(
                startup_controls.attack(AttackType.USMASH, hold=hold),
                hold,
            )

        for charge_frame in range(1, 60):
            charging = melee.PlayerState(
                character=melee.Character.NESS,
                action=melee.Action(343),
                action_frame=charge_frame,
                on_ground=True,
            )
            charge_controls, _ = self.controls(charging, frame=20 + charge_frame)
            self.assertIs(
                charge_controls.attack(AttackType.USMASH, hold=hold),
                hold,
            )

        self.assertEqual(hold._smash_charge_frames, 58)
        self.assertGreater(20 + charge_frame, hold.max_hold_frames)

        final_charge = melee.PlayerState(
            character=melee.Character.NESS,
            action=melee.Action(343),
            action_frame=60,
            on_ground=True,
        )
        final_controls, _ = self.controls(final_charge, frame=80)
        self.assertIs(
            final_controls.attack(AttackType.USMASH, hold=hold),
            hold,
        )

        full_charge = melee.PlayerState(
            character=melee.Character.NESS,
            action=melee.Action(343),
            action_frame=61,
            on_ground=True,
        )
        full_controls, _ = self.controls(full_charge, frame=81)
        self.assertIsInstance(
            full_controls.attack(AttackType.USMASH, hold=hold),
            AttackFrameData,
        )
        self.assertEqual(hold._smash_charge_frames, hold.max_hold_frames)

    def test_smash_hold_observation_is_idempotent_within_one_game_frame(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, _ = self.controls(player)
        hold = controls.attack(AttackType.USMASH)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)

        first_charge = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.UPSMASH,
            action_frame=7,
            on_ground=True,
        )
        first_controls, _ = self.controls(first_charge, frame=10)
        self.assertTrue(first_controls.check_hold(hold))
        self.assertTrue(first_controls.check_hold(hold))
        self.assertEqual(hold._smash_charge_frames, 0)

        next_controls, _ = self.controls(first_charge, frame=11)
        self.assertTrue(next_controls.check_hold(hold))
        self.assertTrue(next_controls.check_hold(hold))
        self.assertEqual(hold._smash_charge_frames, 1)

        released = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.UPSMASH,
            action_frame=8,
            on_ground=True,
        )
        released_controls, _ = self.controls(released, frame=12)
        self.assertIsInstance(
            released_controls.attack(AttackType.USMASH, hold=hold),
            AttackFrameData,
        )

    def test_smash_hold_times_out_when_the_smash_never_starts(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, _ = self.controls(player)
        hold = controls.attack(AttackType.USMASH)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)

        for frame in range(1, 31):
            waiting_controls, _ = self.controls(player, frame=frame)
            self.assertIs(
                waiting_controls.attack(AttackType.USMASH, hold=hold),
                hold,
            )

        timed_out_controls, _ = self.controls(player, frame=31)
        self.assertIsNone(timed_out_controls.attack(AttackType.USMASH, hold=hold))

    def test_ground_charge_hold_stops_when_ground_is_lost(self) -> None:
        grounded = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        controls, _ = self.controls(grounded)
        hold = controls.attack(AttackType.USMASH)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)

        falling = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.FALLING,
            on_ground=False,
        )
        falling_controls, _ = self.controls(falling, frame=1)
        self.assertFalse(falling_controls.check_hold(hold))
        self.assertIsNone(falling_controls.attack(AttackType.USMASH, hold=hold))

    def test_grab_and_z_air_holds_complete_in_active_states(self) -> None:
        cases = (
            (melee.Character.FOX, AttackType.GRAB, melee.Action.STANDING, melee.Action.GRAB),
            (melee.Character.FOX, AttackType.GRAB, melee.Action.STANDING, melee.Action.GRAB_PULLING),
            (melee.Character.SAMUS, AttackType.Z_AIR, melee.Action.FALLING, melee.Action(357)),
            (melee.Character.SAMUS, AttackType.Z_AIR, melee.Action.FALLING, melee.Action(358)),
            (melee.Character.LINK, AttackType.Z_AIR, melee.Action.FALLING, melee.Action(360)),
            (melee.Character.YLINK, AttackType.Z_AIR, melee.Action.FALLING, melee.Action(361)),
        )
        for character, attack_type, start_action, active_action in cases:
            with self.subTest(character=character, attack_type=attack_type, active_action=active_action):
                start = melee.PlayerState(
                    character=character,
                    action=start_action,
                    on_ground=attack_type is AttackType.GRAB,
                )
                controls, _ = self.controls(start)
                hold = controls.attack(attack_type)
                self.assertIsInstance(hold, Hold)
                assert isinstance(hold, Hold)

                active = melee.PlayerState(
                    character=character,
                    action=active_action,
                    on_ground=attack_type is AttackType.GRAB,
                )
                active_controls, _ = self.controls(active, frame=1)
                self.assertTrue(active_controls.check_hold(hold))
                result = active_controls.attack(attack_type, hold=hold)
                self.assertIsInstance(result, AttackFrameData)
                assert isinstance(result, AttackFrameData)
                self.assertIs(result.action, active_action)
                self.assertIs(
                    active_controls.character_state.get_state(),
                    CharacterStatus.Attacking if attack_type is AttackType.Z_AIR else CharacterStatus.GrabbingEnemy,
                )

        ground_grab = melee.PlayerState(
            character=melee.Character.SAMUS,
            action=melee.Action.GRAB,
            on_ground=True,
        )
        ground_controls, _ = self.controls(ground_grab)
        self.assertIsNone(ground_controls._current_attack_action(ground_grab, AttackType.Z_AIR))

    def test_aerials_start_only_in_actionable_air(self) -> None:
        cases = (
            (melee.Action.STANDING, True, False),
            (melee.Action.CROUCHING, True, False),
            (melee.Action.KNEE_BEND, True, False),
            (melee.Action.JUMPING_FORWARD, False, True),
            (melee.Action.FALLING, False, True),
        )
        for action, on_ground, expected in cases:
            with self.subTest(action=action, on_ground=on_ground):
                player = melee.PlayerState(
                    character=melee.Character.MARTH,
                    action=action,
                    on_ground=on_ground,
                )
                controls, _ = self.controls(player)

                self.assertEqual(
                    controls.character_state.can_attack(AttackType.NAIR),
                    expected,
                )
                self.assertEqual(
                    isinstance(controls.attack(AttackType.NAIR), Hold),
                    expected,
                )

    def test_knee_bend_allows_only_jump_cancel_attacks(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.KNEE_BEND,
            on_ground=True,
        )
        controls, _ = self.controls(player)
        allowed = {AttackType.UP_B, AttackType.USMASH, AttackType.GRAB}

        for attack_type in AttackType:
            with self.subTest(attack_type=attack_type):
                expected = attack_type in allowed
                self.assertEqual(
                    controls.character_state.can_attack(attack_type),
                    expected,
                )
                self.assertEqual(
                    can_attack(player, self.frame_data, attack_type),
                    expected,
                )
                self.assertEqual(controls.attack(attack_type) is not None, expected)

    def test_specific_can_attack_handles_dash_throw_and_tether_states(self) -> None:
        cases = (
            (
                melee.PlayerState(action=melee.Action.DASHING, on_ground=True),
                AttackType.DASH_ATTACK,
                True,
            ),
            (
                melee.PlayerState(action=melee.Action.RUNNING, on_ground=True),
                AttackType.DASH_ATTACK,
                True,
            ),
            (
                melee.PlayerState(action=melee.Action.GRAB_WAIT, on_ground=True),
                AttackType.BTHROW,
                True,
            ),
            (
                melee.PlayerState(action=melee.Action.GRAB, on_ground=True),
                AttackType.BTHROW,
                False,
            ),
            (
                melee.PlayerState(action=melee.Action.GRAB_PUMMEL, on_ground=True),
                AttackType.BTHROW,
                False,
            ),
            (
                melee.PlayerState(
                    character=melee.Character.SAMUS,
                    action=melee.Action.FALLING,
                    on_ground=False,
                ),
                AttackType.Z_AIR,
                True,
            ),
            (
                melee.PlayerState(
                    character=melee.Character.MARTH,
                    action=melee.Action.FALLING,
                    on_ground=False,
                ),
                AttackType.Z_AIR,
                False,
            ),
        )
        for player, attack_type, expected in cases:
            with self.subTest(action=player.action, attack_type=attack_type):
                controls, _ = self.controls(player)
                self.assertEqual(
                    controls.character_state.can_attack(attack_type),
                    expected,
                )

    def test_dk_cargo_actions_are_character_aware(self) -> None:
        for action_id in range(351, 361):
            with self.subTest(character=melee.Character.DK, action_id=action_id):
                player = melee.PlayerState(
                    character=melee.Character.DK,
                    action=melee.Action(action_id),
                )
                controls, _ = self.controls(player)
                self.assertIs(
                    controls.character_state.get_state(),
                    CharacterStatus.CarryingEnemy,
                )
                self.assertTrue(controls.character_state.is_carrying_enemy())
                self.assertTrue(controls.character_state.is_grabbing())

        for action_id in range(361, 369):
            with self.subTest(character=melee.Character.DK, action_id=action_id):
                player = melee.PlayerState(
                    character=melee.Character.DK,
                    action=melee.Action(action_id),
                )
                controls, _ = self.controls(player)
                self.assertIs(
                    controls.character_state.get_state(),
                    CharacterStatus.GrabbingEnemy,
                )
                self.assertFalse(controls.character_state.is_carrying_enemy())
                self.assertTrue(controls.character_state.is_grabbing())

        for action_id in range(351, 369):
            with self.subTest(character=melee.Character.FOX, action_id=action_id):
                player = melee.PlayerState(
                    character=melee.Character.FOX,
                    action=melee.Action(action_id),
                )
                controls, _ = self.controls(player)
                self.assertNotIn(
                    controls.character_state.get_state(),
                    {CharacterStatus.CarryingEnemy, CharacterStatus.GrabbingEnemy},
                )
                self.assertFalse(controls.character_state.is_carrying_enemy())
                self.assertFalse(controls.character_state.is_grabbing())

    def test_grab_jump_remains_a_compatible_cargo_state(self) -> None:
        for character in (melee.Character.DK, melee.Character.FOX):
            with self.subTest(character=character):
                player = melee.PlayerState(
                    character=character,
                    action=melee.Action.GRAB_JUMP,
                )
                controls, _ = self.controls(player)
                self.assertIs(
                    controls.character_state.get_state(),
                    CharacterStatus.CarryingEnemy,
                )
                self.assertTrue(controls.character_state.is_carrying_enemy())
                self.assertTrue(controls.character_state.is_grabbing())

    def test_dk_cargo_throw_eligibility_excludes_recovery_states(self) -> None:
        for action_id in range(351, 361):
            player = melee.PlayerState(
                character=melee.Character.DK,
                action=melee.Action(action_id),
            )
            controls, _ = self.controls(player)
            for attack_type in (
                AttackType.FTHROW,
                AttackType.BTHROW,
                AttackType.UTHROW,
                AttackType.DTHROW,
            ):
                with self.subTest(action_id=action_id, attack_type=attack_type):
                    self.assertEqual(
                        controls.character_state.can_attack(attack_type),
                        action_id <= 358,
                    )

        for character in (melee.Character.FOX, melee.Character.MARTH):
            for action_id in range(351, 359):
                player = melee.PlayerState(
                    character=character,
                    action=melee.Action(action_id),
                )
                controls, _ = self.controls(player)
                with self.subTest(character=character, action_id=action_id):
                    self.assertFalse(controls.character_state.can_attack(AttackType.FTHROW))

    def test_dk_cargo_releases_use_fresh_a_edge_and_direction(self) -> None:
        self.assertNotIn("_cargo_release", inspect.signature(Hold).parameters)
        self.assertNotIn("_cargo_last_input_frame", inspect.signature(Hold).parameters)
        cases = (
            (AttackType.FTHROW, True, (1.0, 0.5)),
            (AttackType.FTHROW, False, (0.0, 0.5)),
            (AttackType.BTHROW, True, (0.0, 0.5)),
            (AttackType.BTHROW, False, (1.0, 0.5)),
            (AttackType.UTHROW, True, (0.5, 1.0)),
            (AttackType.DTHROW, True, (0.5, 0.0)),
        )
        for attack_type, facing, expected_stick in cases:
            with self.subTest(attack_type=attack_type, facing=facing):
                player = melee.PlayerState(
                    character=melee.Character.DK,
                    action=melee.Action.KONG_KARRY_WAIT,
                    facing=facing,
                )
                controller = RecordingSimpleController()
                controller.press_button(melee.Button.BUTTON_A)
                controls, _ = self.controls(player, controller)

                hold = controls.attack(attack_type)
                self.assertIsInstance(hold, Hold)
                assert isinstance(hold, Hold)
                self.assertEqual(controller.main_stick, (0.5, 0.5))
                self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)

                self.assertIs(controls.attack(attack_type, hold=hold), hold)
                self.assertEqual(controller.main_stick, (0.5, 0.5))
                self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)

                next_controls, _ = self.controls(player, controller, frame=1)
                self.assertIs(next_controls.attack(attack_type, hold=hold), hold)
                self.assertEqual(controller.main_stick, expected_stick)
                self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})

    def test_dk_cargo_release_uses_last_airborne_frame_when_a_is_released(self) -> None:
        for action in (
            melee.Action.KONG_KARRY_FALL,
            melee.Action.KONG_KARRY_JUMP,
        ):
            with self.subTest(action=action):
                player = melee.PlayerState(
                    character=melee.Character.DK,
                    action=action,
                    on_ground=False,
                )
                controller = RecordingSimpleController()
                controls, _ = self.controls(player, controller)

                hold = controls.attack(AttackType.DTHROW)
                self.assertIsInstance(hold, Hold)
                assert isinstance(hold, Hold)
                self.assertEqual(controller.main_stick, (0.5, 0.0))
                self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})

                self.assertIs(controls.attack(AttackType.DTHROW, hold=hold), hold)
                self.assertEqual(controller.main_stick, (0.5, 0.0))
                self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})

    def test_dk_cargo_release_recomputes_direction_after_turn(self) -> None:
        controller = RecordingSimpleController()
        controller.press_button(melee.Button.BUTTON_A)
        turning_right = melee.PlayerState(
            character=melee.Character.DK,
            action=melee.Action.KONG_KARRY_TURN,
            facing=True,
            on_ground=True,
        )
        controls, _ = self.controls(turning_right, controller)
        hold = controls.attack(AttackType.FTHROW)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)

        turning_left = melee.PlayerState(
            character=melee.Character.DK,
            action=melee.Action.KONG_KARRY_TURN,
            facing=False,
            on_ground=True,
        )
        next_controls, _ = self.controls(turning_left, controller, frame=1)

        self.assertIs(next_controls.attack(AttackType.FTHROW, hold=hold), hold)
        self.assertEqual(controller.main_stick, (0.0, 0.5))
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})

    def test_dk_cargo_throw_recognition_covers_ground_and_air(self) -> None:
        actions = {
            AttackType.FTHROW: (361, 365),
            AttackType.BTHROW: (362, 366),
            AttackType.UTHROW: (363, 367),
            AttackType.DTHROW: (364, 368),
        }
        for attack_type, action_ids in actions.items():
            for action_id in action_ids:
                with self.subTest(attack_type=attack_type, action_id=action_id):
                    action = melee.Action(action_id)
                    cargo = melee.PlayerState(
                        character=melee.Character.DK,
                        action=melee.Action.KONG_KARRY_WAIT,
                    )
                    start_controls, controller = self.controls(cargo)
                    hold = start_controls.attack(attack_type)
                    self.assertIsInstance(hold, Hold)
                    assert isinstance(hold, Hold)
                    input_controls, _ = self.controls(cargo, controller, frame=1)
                    self.assertIs(input_controls.attack(attack_type, hold=hold), hold)

                    throwing = melee.PlayerState(
                        character=melee.Character.DK,
                        action=action,
                        on_ground=action_id <= 364,
                    )
                    active_controls, _ = self.controls(throwing, controller, frame=2)
                    result = active_controls.attack(attack_type, hold=hold)
                    self.assertIsInstance(result, AttackFrameData)
                    assert isinstance(result, AttackFrameData)
                    self.assertIs(result.action, action)
                    for other_type in actions.keys() - {attack_type}:
                        self.assertIsNone(
                            active_controls._current_attack_action(
                                throwing,
                                other_type,
                            )
                        )

    def test_normal_throws_and_dk_cargo_entry_remain_stick_only(self) -> None:
        normal_throws = {
            AttackType.FTHROW: (melee.Action.THROW_FORWARD, (1.0, 0.5)),
            AttackType.BTHROW: (melee.Action.THROW_BACK, (0.0, 0.5)),
            AttackType.UTHROW: (melee.Action.THROW_UP, (0.5, 1.0)),
            AttackType.DTHROW: (melee.Action.THROW_DOWN, (0.5, 0.0)),
        }
        for attack_type, (action, expected_stick) in normal_throws.items():
            with self.subTest(attack_type=attack_type):
                grabbed = melee.PlayerState(
                    character=melee.Character.FOX,
                    action=melee.Action.GRAB_WAIT,
                    on_ground=True,
                    facing=True,
                )
                controls, controller = self.controls(grabbed)
                hold = controls.attack(attack_type)
                self.assertIsInstance(hold, Hold)
                assert isinstance(hold, Hold)
                self.assertEqual(controller.main_stick, expected_stick)
                self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)

                throwing = melee.PlayerState(
                    character=melee.Character.FOX,
                    action=action,
                    on_ground=True,
                    facing=True,
                )
                active_controls, _ = self.controls(throwing, controller, frame=1)
                result = active_controls.attack(attack_type, hold=hold)
                self.assertIsInstance(result, AttackFrameData)
                assert isinstance(result, AttackFrameData)
                self.assertIs(result.action, action)

        grabbed = melee.PlayerState(
            character=melee.Character.DK,
            action=melee.Action.GRAB_WAIT,
            on_ground=True,
            facing=True,
        )
        controls, controller = self.controls(grabbed)
        hold = controls.attack(AttackType.FTHROW)
        self.assertIsInstance(hold, Hold)
        assert isinstance(hold, Hold)
        self.assertEqual(controller.main_stick, (1.0, 0.5))
        self.assertNotIn(melee.Button.BUTTON_A, controller.buttons)

        cargo = melee.PlayerState(
            character=melee.Character.DK,
            action=melee.Action.KONG_KARRY_WAIT,
            on_ground=True,
            facing=True,
        )
        cargo_controls, _ = self.controls(cargo, controller, frame=1)
        self.assertIsNone(cargo_controls.attack(AttackType.FTHROW, hold=hold))

    def test_can_shield_requires_grounded_actionable_state(self) -> None:
        cases = (
            (melee.Action.STANDING, True, True),
            (melee.Action.WALK_MIDDLE, True, True),
            (melee.Action.TURNING, True, True),
            (melee.Action.DASHING, True, True),
            (melee.Action.RUNNING, True, True),
            (melee.Action.CROUCHING, True, True),
            (melee.Action.TURNING_RUN, True, False),
            (melee.Action.RUN_BRAKE, True, False),
            (melee.Action.LANDING, True, False),
            (melee.Action.LANDING_SPECIAL, True, False),
            (melee.Action.FALLING, False, False),
            (melee.Action.KNEE_BEND, True, False),
            (melee.Action.NEUTRAL_ATTACK_1, True, False),
        )
        for action, on_ground, expected in cases:
            with self.subTest(action=action):
                player = melee.PlayerState(
                    character=melee.Character.MARTH,
                    action=action,
                    on_ground=on_ground,
                )
                controls, _ = self.controls(player)
                self.assertEqual(controls.character_state.can_shield(), expected)

    def test_common_actions_use_capability_specific_iasa_rules(self) -> None:
        cases = (
            (melee.Action.TURNING_RUN, AttackType.JAB, False),
            (melee.Action.TURNING_RUN, AttackType.NEUTRAL_B, False),
            (melee.Action.RUN_BRAKE, AttackType.JAB, False),
            (melee.Action.RUN_BRAKE, AttackType.DOWN_B, False),
            (melee.Action.LANDING, AttackType.JAB, False),
            (melee.Action.NAIR_LANDING, AttackType.NAIR, False),
            (melee.Action.KNEE_BEND, AttackType.JAB, False),
            (melee.Action.TURNING, AttackType.JAB, True),
            (melee.Action.TURNING, AttackType.NEUTRAL_B, False),
            (melee.Action.TURNING, AttackType.SIDE_B, True),
            (melee.Action.DASHING, AttackType.JAB, False),
            (melee.Action.DASHING, AttackType.FSMASH, True),
            (melee.Action.DASHING, AttackType.NEUTRAL_B, False),
            (melee.Action.DASHING, AttackType.SIDE_B, True),
            (melee.Action.RUNNING, AttackType.JAB, False),
            (melee.Action.RUNNING, AttackType.DASH_ATTACK, True),
            (melee.Action.RUNNING, AttackType.NEUTRAL_B, True),
            (melee.Action.CROUCH_END, AttackType.JAB, True),
            (melee.Action.CROUCH_END, AttackType.NEUTRAL_B, False),
            (melee.Action.CROUCH_END, AttackType.UP_B, True),
            (melee.Action.CROUCHING, AttackType.NEUTRAL_B, False),
            (melee.Action.CROUCHING, AttackType.SIDE_B, False),
            (melee.Action.CROUCHING, AttackType.UP_B, True),
            (melee.Action.CROUCHING, AttackType.DOWN_B, True),
            (melee.Action.CROUCHING, AttackType.GRAB, False),
            (melee.Action.EDGE_TEETERING, AttackType.JAB, True),
            (melee.Action.EDGE_TEETERING, AttackType.NEUTRAL_B, True),
        )
        for action, attack_type, expected in cases:
            with self.subTest(action=action, attack_type=attack_type):
                player = melee.PlayerState(action=action, on_ground=True)
                self.assertEqual(
                    can_attack(player, self.frame_data, attack_type),
                    expected,
                )

    def test_non_attack_capabilities_use_their_own_action_sets(self) -> None:
        cases = (
            (melee.Action.TURNING_RUN, True, False, False, False),
            (melee.Action.RUN_BRAKE, True, False, False, False),
            (melee.Action.KNEE_BEND, False, True, False, False),
            (melee.Action.LANDING, False, False, False, False),
            (melee.Action.NAIR_LANDING, False, False, False, False),
            (melee.Action.CROUCH_END, True, False, True, True),
            (melee.Action.EDGE_TEETERING, True, True, True, True),
        )
        for action, jump, grab, shield, taunt in cases:
            with self.subTest(action=action):
                player = melee.PlayerState(action=action, on_ground=True)
                controls, _ = self.controls(player)
                self.assertEqual(controls.character_state.can_jump(), jump)
                self.assertEqual(
                    controls.character_state.can_attack(AttackType.GRAB),
                    grab,
                )
                self.assertEqual(controls.character_state.can_shield(), shield)
                self.assertEqual(controls.character_state.can_taunt(), taunt)

    def test_full_crouch_attack_matrix_matches_squat_wait_iasa(self) -> None:
        player = melee.PlayerState(action=melee.Action.CROUCHING, on_ground=True)
        allowed = {
            AttackType.JAB,
            AttackType.FTILT,
            AttackType.LTILT,
            AttackType.RTILT,
            AttackType.UTILT,
            AttackType.DTILT,
            AttackType.FSMASH,
            AttackType.LSMASH,
            AttackType.RSMASH,
            AttackType.USMASH,
            AttackType.DSMASH,
            AttackType.UP_B,
            AttackType.DOWN_B,
        }

        for attack_type in AttackType:
            with self.subTest(attack_type=attack_type):
                self.assertEqual(
                    can_attack(player, self.frame_data, attack_type),
                    attack_type in allowed,
                )

    def test_platform_drop_and_helpless_fall_capabilities(self) -> None:
        platform_drop = melee.PlayerState(
            character=melee.Character.SAMUS,
            action=melee.Action.PLATFORM_DROP,
            on_ground=False,
            jumps_left=1,
        )
        self.assertTrue(can_attack(platform_drop, self.frame_data, AttackType.NAIR))
        self.assertTrue(can_attack(platform_drop, self.frame_data, AttackType.DOWN_B))
        self.assertTrue(can_attack(platform_drop, self.frame_data, AttackType.Z_AIR))
        self.assertTrue(can_jump(platform_drop, self.frame_data))
        self.assertTrue(can_airdodge(platform_drop, self.frame_data))

        for action in (
            melee.Action.DEAD_FALL,
            melee.Action.SPECIAL_FALL_FORWARD,
            melee.Action.SPECIAL_FALL_BACK,
        ):
            with self.subTest(action=action):
                helpless = melee.PlayerState(
                    action=action,
                    on_ground=False,
                    jumps_left=1,
                )
                self.assertTrue(can_jump(helpless, self.frame_data))
                self.assertFalse(can_attack(helpless, self.frame_data, AttackType.NAIR))
                self.assertFalse(can_airdodge(helpless, self.frame_data))

    def test_character_specific_special_availability(self) -> None:
        airborne_dk = melee.PlayerState(
            character=melee.Character.DK,
            action=melee.Action.FALLING,
            on_ground=False,
        )
        self.assertFalse(can_attack(airborne_dk, self.frame_data, AttackType.DOWN_B))

        for attack_type in (
            AttackType.SIDE_B,
            AttackType.LSPECIAL,
            AttackType.RSPECIAL,
            AttackType.UP_B,
        ):
            with self.subTest(attack_type=attack_type):
                nana = melee.PlayerState(
                    character=melee.Character.NANA,
                    action=melee.Action.STANDING,
                    on_ground=True,
                )
                self.assertFalse(can_attack(nana, self.frame_data, attack_type))

    def test_peach_float_allows_aerial_attacks_and_specials(self) -> None:
        peach = melee.PlayerState(
            character=melee.Character.PEACH,
            action=melee.Action(341),
            on_ground=False,
        )
        for attack_type in (
            AttackType.NAIR,
            AttackType.FAIR,
            AttackType.BAIR,
            AttackType.UAIR,
            AttackType.DAIR,
            AttackType.NEUTRAL_B,
            AttackType.SIDE_B,
            AttackType.UP_B,
            AttackType.DOWN_B,
        ):
            with self.subTest(attack_type=attack_type):
                self.assertTrue(can_attack(peach, self.frame_data, attack_type))

        marth = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action(341),
            on_ground=False,
        )
        self.assertFalse(can_attack(marth, self.frame_data, AttackType.FAIR))

    def test_jigglypuff_aerial_jump_states_are_actionable(self) -> None:
        for action_id in range(341, 346):
            with self.subTest(action_id=action_id):
                player = melee.PlayerState(
                    character=melee.Character.JIGGLYPUFF,
                    action=melee.Action(action_id),
                    on_ground=False,
                    jumps_left=1,
                )
                controls, _ = self.controls(player)
                self.assertIs(controls.character_state.get_state(), CharacterStatus.InAir)
                self.assertTrue(controls.character_state.can_attack(AttackType.NAIR))
                self.assertTrue(controls.character_state.can_attack(AttackType.UP_B))
                self.assertTrue(controls.character_state.can_airdodge())
                self.assertTrue(controls.character_state.can_jump())

                player.jumps_left = 0
                self.assertFalse(controls.character_state.can_jump())

        fox = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action(342),
            on_ground=False,
        )
        fox_controls, _ = self.controls(fox)
        self.assertFalse(fox_controls.character_state.can_airdodge())

    def test_tumbling_allows_aerial_offense_but_not_airdodge(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.TUMBLING,
            on_ground=False,
            hitstun_frames_left=0,
            jumps_left=1,
        )
        controls, _ = self.controls(player)

        self.assertIs(controls.character_state.get_state(), CharacterStatus.Tumbling)
        self.assertFalse(controls.character_state.in_hitstun())
        self.assertTrue(controls.character_state.can_attack())
        self.assertTrue(controls.character_state.can_attack(AttackType.NAIR))
        self.assertTrue(controls.character_state.can_attack(AttackType.DOWN_B))
        self.assertTrue(controls.character_state.can_jump())
        self.assertFalse(controls.character_state.can_airdodge())
        self.assertFalse(controls.character_state.can_attack(AttackType.GRAB))

        samus = melee.PlayerState(
            character=melee.Character.SAMUS,
            action=melee.Action.TUMBLING,
            on_ground=False,
            hitstun_frames_left=0,
        )
        samus_controls, _ = self.controls(samus)
        self.assertTrue(samus_controls.character_state.can_attack(AttackType.Z_AIR))

        for stale_frames in (1, 2, 30):
            with self.subTest(stale_frames=stale_frames):
                player.hitstun_frames_left = stale_frames
                self.assertIs(controls.character_state.get_state(), CharacterStatus.Tumbling)
                self.assertFalse(controls.character_state.in_hitstun())
                self.assertTrue(controls.character_state.can_attack(AttackType.NAIR))
                self.assertTrue(controls.character_state.can_attack(AttackType.UP_B))
                self.assertTrue(controls.character_state.can_jump())
                self.assertFalse(controls.character_state.can_airdodge())
                self.assertFalse(controls.character_state.can_attack(AttackType.GRAB))

        player.hitlag_left = 1
        self.assertIs(controls.character_state.get_state(), CharacterStatus.HitLag)
        self.assertTrue(controls.character_state.in_hitstun())
        self.assertFalse(controls.character_state.can_attack(AttackType.NAIR))
        self.assertFalse(controls.character_state.can_jump())
        player.hitlag_left = 0
        player.action = melee.Action.DAMAGE_FLY_HIGH
        player.hitstun_frames_left = 2
        self.assertIs(controls.character_state.get_state(), CharacterStatus.Hitstun)

    def test_can_dodge_matches_direct_ground_escape_paths(self) -> None:
        cases = (
            (melee.Character.MARTH, melee.Action.STANDING, True, 0, True),
            (melee.Character.MARTH, melee.Action.DASHING, True, 0, True),
            (melee.Character.MARTH, melee.Action.SHIELD_START, True, 0, True),
            (melee.Character.MARTH, melee.Action.SHIELD, True, 0, True),
            (melee.Character.MARTH, melee.Action.SHIELD_RELEASE, True, 0, True),
            (melee.Character.MARTH, melee.Action.SHIELD_REFLECT, True, 0, True),
            (melee.Character.MARTH, melee.Action.SHIELD_STUN, True, 0, False),
            (melee.Character.MARTH, melee.Action.WALK_SLOW, True, 0, False),
            (melee.Character.MARTH, melee.Action.KNEE_BEND, True, 0, False),
            (melee.Character.MARTH, melee.Action.STANDING, False, 0, False),
            (melee.Character.MARTH, melee.Action.STANDING, True, 2, False),
            (melee.Character.YOSHI, melee.Action(341), True, 0, True),
            (melee.Character.YOSHI, melee.Action(342), True, 0, True),
            (melee.Character.YOSHI, melee.Action(343), True, 0, True),
            (melee.Character.YOSHI, melee.Action(344), True, 0, False),
            (melee.Character.YOSHI, melee.Action(345), True, 0, True),
        )
        for character, action, on_ground, hitlag_left, expected in cases:
            with self.subTest(character=character, action=action):
                player = melee.PlayerState(
                    character=character,
                    action=action,
                    on_ground=on_ground,
                    hitlag_left=hitlag_left,
                )
                controls, _ = self.controls(player)
                self.assertEqual(controls.character_state.can_dodge(), expected)
                self.assertEqual(can_dodge(player, self.frame_data), expected)

        absent = CharacterState(melee.GameState(), 1, frame_data=self.frame_data)
        self.assertFalse(absent.can_dodge())

    def test_can_airdodge_accepts_only_normal_jump_and_fall(self) -> None:
        for action in (
            melee.Action.JUMPING_FORWARD,
            melee.Action.JUMPING_BACKWARD,
            melee.Action.JUMPING_ARIAL_FORWARD,
            melee.Action.JUMPING_ARIAL_BACKWARD,
            melee.Action.FALLING,
            melee.Action.FALLING_FORWARD,
            melee.Action.FALLING_BACKWARD,
            melee.Action.FALLING_AERIAL,
            melee.Action.FALLING_AERIAL_FORWARD,
            melee.Action.FALLING_AERIAL_BACKWARD,
            melee.Action.PLATFORM_DROP,
        ):
            with self.subTest(action=action):
                player = melee.PlayerState(action=action, on_ground=False)
                controls, _ = self.controls(player)
                self.assertTrue(controls.character_state.can_airdodge())
                self.assertTrue(can_airdodge(player, self.frame_data))

        for action in (
            melee.Action.KNEE_BEND,
            melee.Action.DEAD_FALL,
            melee.Action.SPECIAL_FALL_FORWARD,
            melee.Action.SPECIAL_FALL_BACK,
            melee.Action.TUMBLING,
            melee.Action.AIRDODGE,
            melee.Action.NAIR,
            melee.Action.UP_B_AIR,
        ):
            with self.subTest(action=action):
                player = melee.PlayerState(action=action, on_ground=False)
                controls, _ = self.controls(player)
                self.assertFalse(controls.character_state.can_airdodge())
                self.assertFalse(can_airdodge(player, self.frame_data))

        hitlag = melee.PlayerState(
            action=melee.Action.FALLING,
            on_ground=False,
            hitlag_left=2,
        )
        self.assertFalse(can_airdodge(hitlag, self.frame_data))
        absent = CharacterState(melee.GameState(), 1, frame_data=self.frame_data)
        self.assertFalse(absent.can_airdodge())

    def test_down_wait_timer_is_not_hitstun_or_permission_to_attack(self) -> None:
        for action in (melee.Action.LYING_GROUND_UP, melee.Action.LYING_GROUND_DOWN):
            for timer in (220, 22, 2, 1, 0):
                with self.subTest(action=action, timer=timer):
                    player = melee.PlayerState(action=action, on_ground=True, hitstun_frames_left=timer)
                    controls, _ = self.controls(player)
                    state = controls.character_state
                    self.assertIs(state.get_state(), CharacterStatus.Downed)
                    self.assertFalse(state.in_hitstun())
                    self.assertFalse(state.can_attack(AttackType.JAB))
                    self.assertFalse(state.can_attack(AttackType.GRAB))
                    self.assertEqual(player.hitstun_frames_left, timer)
                    player.hitlag_left = 1
                    self.assertIs(state.get_state(), CharacterStatus.HitLag)
                    self.assertTrue(state.in_hitstun())

        for action in (melee.Action.LYING_GROUND_UP_HIT, melee.Action.DAMAGE_GROUND, melee.Action.DAMAGE_FLY_TOP):
            with self.subTest(action=action):
                controls, _ = self.controls(melee.PlayerState(action=action, hitstun_frames_left=22))
                self.assertIs(controls.character_state.get_state(), CharacterStatus.Hitstun)
                self.assertTrue(controls.character_state.in_hitstun())

    def test_airdodge_classifies_as_dodging_with_stale_hitstun(self) -> None:
        for hitstun_frames_left in (0, 5):
            with self.subTest(hitstun_frames_left=hitstun_frames_left):
                player = melee.PlayerState(
                    action=melee.Action.AIRDODGE,
                    on_ground=False,
                    hitstun_frames_left=hitstun_frames_left,
                )
                controls, _ = self.controls(player)

                self.assertIs(
                    controls.character_state.get_state(),
                    CharacterStatus.Dodging,
                )
                self.assertTrue(controls.character_state.is_dodging())

    def test_legacy_attack_queries_are_deprecated_and_delegate(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.FALLING,
            on_ground=False,
        )
        controls, _ = self.controls(player)

        method_overloads = get_overloads(CharacterState.can_attack)
        function_overloads = get_overloads(can_attack)
        self.assertEqual(
            method_overloads[0].__deprecated__,
            "Pass the intended AttackType to can_attack().",
        )
        self.assertEqual(
            function_overloads[0].__deprecated__,
            "Pass the intended AttackType to can_attack().",
        )
        self.assertTrue(controls.character_state.can_attack())
        self.assertTrue(can_attack(player, self.frame_data))
        with self.assertWarnsRegex(DeprecationWarning, "aerial"):
            self.assertTrue(controls.character_state.can_air_attack())
        with self.assertWarnsRegex(DeprecationWarning, "aerial"):
            self.assertTrue(can_air_attack(player, self.frame_data))

        grounded = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        grounded_controls, _ = self.controls(grounded)
        with self.assertWarnsRegex(DeprecationWarning, "GRAB"):
            self.assertTrue(grounded_controls.character_state.can_grab())
        with self.assertWarnsRegex(DeprecationWarning, "GRAB"):
            self.assertTrue(can_grab(grounded, self.frame_data))

    def test_unknown_animation_is_hashable_and_safe_to_classify(self) -> None:
        first = melee.UnknownAnimation(0x777)
        second = melee.UnknownAnimation(0x777)
        self.assertEqual(hash(first), hash(second))
        self.assertIn(second, {first})

        player = melee.PlayerState(action=first, on_ground=True)
        controls, _ = self.controls(player)
        controls.character_state.get_state()
        controls.character_state.can_attack()

    def test_special_actions_are_recognized_by_character_move_slot(self) -> None:
        attack_types = {
            "neutral-special": AttackType.NEUTRAL_B,
            "side-special": AttackType.SIDE_B,
            "up-special": AttackType.UP_B,
            "down-special": AttackType.DOWN_B,
        }

        for character, slots in _SPECIAL_SLOT_ACTION_IDS.items():
            for expected_slot, action_ids in slots.items():
                for action_id in action_ids:
                    player = melee.PlayerState(
                        character=character,
                        action=melee.Action(action_id),
                    )
                    controls, _ = self.controls(player)
                    for requested_slot, attack_type in attack_types.items():
                        with self.subTest(
                            character=character,
                            action_id=action_id,
                            requested_slot=requested_slot,
                        ):
                            action = controls._current_attack_action(player, attack_type)
                            self.assertEqual(action is not None, requested_slot == expected_slot)

    def test_special_actions_classify_as_combat_states(self) -> None:
        for character, slots in _SPECIAL_SLOT_ACTION_IDS.items():
            for action_ids in slots.values():
                for action_id in action_ids:
                    with self.subTest(character=character, action_id=action_id):
                        player = melee.PlayerState(
                            character=character,
                            action=melee.Action(action_id),
                            on_ground=True,
                        )
                        controls, _ = self.controls(player)

                        self.assertIn(
                            controls.character_state.get_state(),
                            {CharacterStatus.Attacking, CharacterStatus.Dodging},
                        )

    def test_character_owned_normals_are_recognized_and_classified(self) -> None:
        cases = (
            (melee.Character.NESS, AttackType.FSMASH, 341),
            (melee.Character.NESS, AttackType.USMASH, 342),
            (melee.Character.NESS, AttackType.USMASH, 343),
            (melee.Character.NESS, AttackType.USMASH, 344),
            (melee.Character.NESS, AttackType.DSMASH, 345),
            (melee.Character.NESS, AttackType.DSMASH, 346),
            (melee.Character.NESS, AttackType.DSMASH, 347),
            (melee.Character.PEACH, AttackType.FSMASH, 349),
            (melee.Character.PEACH, AttackType.FSMASH, 350),
            (melee.Character.PEACH, AttackType.FSMASH, 351),
            (melee.Character.PEACH, AttackType.NAIR, 344),
            (melee.Character.PEACH, AttackType.FAIR, 345),
            (melee.Character.PEACH, AttackType.BAIR, 346),
            (melee.Character.PEACH, AttackType.UAIR, 347),
            (melee.Character.PEACH, AttackType.DAIR, 348),
            (melee.Character.GAMEANDWATCH, AttackType.JAB, 341),
            (melee.Character.GAMEANDWATCH, AttackType.JAB, 344),
            (melee.Character.GAMEANDWATCH, AttackType.DTILT, 345),
            (melee.Character.GAMEANDWATCH, AttackType.FSMASH, 346),
            (melee.Character.GAMEANDWATCH, AttackType.NAIR, 347),
            (melee.Character.GAMEANDWATCH, AttackType.BAIR, 348),
            (melee.Character.GAMEANDWATCH, AttackType.UAIR, 349),
            (melee.Character.GAMEANDWATCH, AttackType.NAIR, 350),
            (melee.Character.GAMEANDWATCH, AttackType.BAIR, 351),
            (melee.Character.GAMEANDWATCH, AttackType.UAIR, 352),
            (melee.Character.LINK, AttackType.FSMASH, 341),
            (melee.Character.YLINK, AttackType.FSMASH, 341),
        )
        for character, attack_type, action_id in cases:
            with self.subTest(character=character, attack_type=attack_type, action_id=action_id):
                action = melee.Action(action_id)
                player = melee.PlayerState(character=character, action=action)
                controls, _ = self.controls(player)

                self.assertIs(controls._current_attack_action(player, attack_type), action)
                self.assertIs(controls.character_state.get_state(), CharacterStatus.Attacking)

        fox = melee.PlayerState(character=melee.Character.FOX, action=melee.Action(341))
        fox_controls, _ = self.controls(fox)
        self.assertIsNone(fox_controls._current_attack_action(fox, AttackType.FSMASH))

        for action_id in (341, 342, 343):
            peach = melee.PlayerState(
                character=melee.Character.PEACH,
                action=melee.Action(action_id),
                on_ground=False,
            )
            peach_controls, _ = self.controls(peach)
            self.assertIs(peach_controls.character_state.get_state(), CharacterStatus.InAir)

    def test_character_owned_taunts_are_classified(self) -> None:
        cases = (
            (melee.Character.DOC, 341),
            (melee.Character.DOC, 342),
            (melee.Character.YLINK, 342),
            (melee.Character.YLINK, 343),
            (melee.Character.FOX, 370),
            (melee.Character.FOX, 375),
            (melee.Character.FALCO, 370),
            (melee.Character.FALCO, 375),
        )
        for character, action_id in cases:
            with self.subTest(character=character, action_id=action_id):
                player = melee.PlayerState(
                    character=character,
                    action=melee.Action(action_id),
                    on_ground=True,
                    hitstun_frames_left=1,
                )
                controls, controller = self.controls(player)
                controller.buttons.add(melee.Button.BUTTON_A)
                self.assertIs(controls.character_state.get_state(), CharacterStatus.Taunting)
                self.assertTrue(controls.character_state.is_taunting())
                self.assertTrue(controls.taunt())
                self.assertEqual(controller.buttons, set())

        link = melee.PlayerState(
            character=melee.Character.LINK,
            action=melee.Action(342),
            on_ground=True,
        )
        link_controls, _ = self.controls(link)
        self.assertFalse(link_controls.character_state.is_taunting())

    def test_deprecated_absolute_special_aliases_remain_compatible(self) -> None:
        self.assertIs(AttackType.LEFT_B, AttackType.LSPECIAL)
        self.assertIs(AttackType.RIGHT_B, AttackType.RSPECIAL)

    def test_directional_aerials_use_only_c_stick_and_remain_facing_relative(
        self,
    ) -> None:
        for facing in (False, True):
            toward = 1.0 if facing else 0.0
            away = 0.0 if facing else 1.0
            for attack_type, stick_x in (
                (AttackType.FAIR, toward),
                (AttackType.BAIR, away),
            ):
                with self.subTest(facing=facing, attack_type=attack_type):
                    player = melee.PlayerState(
                        character=melee.Character.MARTH,
                        action=melee.Action.FALLING,
                        on_ground=False,
                        facing=facing,
                    )
                    controls, controller = self.controls(player)
                    result = controls.attack(attack_type)
                    self.assertIsInstance(result, Hold)
                    self.assertEqual(controller.main_stick, (stick_x, 0.5))
                    self.assertEqual(controller.c_stick, (stick_x, 0.5))
                    self.assertEqual(controller.buttons, set())

    def test_nair_uses_a_with_neutral_sticks(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.FALLING,
            on_ground=False,
            facing=True,
        )
        controls, controller = self.controls(player)

        result = controls.attack(AttackType.NAIR)

        self.assertIsInstance(result, Hold)
        self.assertEqual(controller.main_stick, (0.5, 0.5))
        self.assertEqual(controller.c_stick, (0.5, 0.5))
        self.assertEqual(controller.buttons, {melee.Button.BUTTON_A})

    def test_can_jump_during_actionable_shield_phases_except_yoshi(self) -> None:
        shield_actions = (
            melee.Action.SHIELD,
            melee.Action.SHIELD_START,
            melee.Action.SHIELD_REFLECT,
            melee.Action.SHIELD_STUN,
            melee.Action.SHIELD_RELEASE,
        )
        for action in shield_actions:
            for character in (melee.Character.MARTH, melee.Character.YOSHI):
                with self.subTest(action=action, character=character):
                    expected = character is not melee.Character.YOSHI and action is not melee.Action.SHIELD_STUN
                    player = melee.PlayerState(
                        character=character,
                        action=action,
                        on_ground=True,
                    )
                    controls, _ = self.controls(player)
                    self.assertEqual(can_jump(player, self.frame_data), expected)
                    self.assertEqual(controls.character_state.can_jump(), expected)

        hitlag = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.SHIELD,
            on_ground=True,
            hitlag_left=1,
        )
        self.assertFalse(can_jump(hitlag, self.frame_data))

        airborne = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.SHIELD,
            on_ground=False,
        )
        self.assertFalse(can_jump(airborne, self.frame_data))

    def test_yoshi_guard_states_are_shielding_and_only_powershield_can_jump(self) -> None:
        for action_id in range(341, 346):
            with self.subTest(action_id=action_id):
                player = melee.PlayerState(
                    character=melee.Character.YOSHI,
                    action=melee.Action(action_id),
                    on_ground=True,
                )
                controls, _ = self.controls(player)

                self.assertIs(
                    controls.character_state.get_state(),
                    CharacterStatus.Shielding,
                )
                self.assertTrue(controls.character_state.is_shielding())
                self.assertEqual(
                    controls.character_state.can_jump(),
                    action_id == 345,
                )

    def test_grab_during_common_shield_phases(self) -> None:
        for action, expected in (
            (melee.Action.SHIELD_START, True),
            (melee.Action.SHIELD, True),
            (melee.Action.SHIELD_REFLECT, True),
            (melee.Action.SHIELD_RELEASE, True),
            (melee.Action.SHIELD_STUN, False),
        ):
            with self.subTest(action=action):
                player = melee.PlayerState(action=action, on_ground=True)
                self.assertEqual(
                    can_attack(player, self.frame_data, AttackType.GRAB),
                    expected,
                )

    def test_yoshi_guard_grab_excludes_guard_off(self) -> None:
        for action_id, expected in (
            (341, True),
            (342, True),
            (343, False),
            (344, False),
            (345, True),
        ):
            with self.subTest(action_id=action_id):
                player = melee.PlayerState(
                    character=melee.Character.YOSHI,
                    action=melee.Action(action_id),
                    on_ground=True,
                )
                self.assertEqual(
                    can_attack(player, self.frame_data, AttackType.GRAB),
                    expected,
                )

    def test_can_jump_requires_actionable_state_and_remaining_air_jump(self) -> None:
        standing = melee.PlayerState(
            character=melee.Character.YOSHI,
            action=melee.Action.STANDING,
            on_ground=True,
        )
        falling = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.FALLING,
            on_ground=False,
            jumps_left=1,
        )
        no_jumps = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.FALLING,
            on_ground=False,
            jumps_left=0,
        )
        hitstun = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.DAMAGE_FLY_HIGH,
            on_ground=False,
            hitstun_frames_left=10,
            jumps_left=1,
        )
        self.assertTrue(can_jump(standing, self.frame_data))
        self.assertTrue(can_jump(falling, self.frame_data))
        self.assertFalse(can_jump(no_jumps, self.frame_data))
        self.assertFalse(can_jump(hitstun, self.frame_data))

    def test_can_jump_from_grounded_dk_cargo_wait_walk_and_turn(self) -> None:
        for raw_action in range(351, 361):
            with self.subTest(raw_action=raw_action):
                player = melee.PlayerState(
                    character=melee.Character.DK,
                    action=melee.Action(raw_action),
                    on_ground=True,
                )
                controls, _ = self.controls(player)
                expected = raw_action <= 355
                self.assertEqual(can_jump(player, self.frame_data), expected)
                self.assertEqual(controls.character_state.can_jump(), expected)

    def test_cargo_jump_rejects_airborne_other_characters_and_hitlag(self) -> None:
        for raw_action in range(351, 356):
            for character, on_ground, hitlag in (
                (melee.Character.DK, False, 0),
                (melee.Character.MARTH, True, 0),
                (melee.Character.DK, True, 1),
            ):
                with self.subTest(raw_action=raw_action, character=character,
                                  on_ground=on_ground, hitlag=hitlag):
                    player = melee.PlayerState(
                        character=character, action=melee.Action(raw_action),
                        on_ground=on_ground, hitlag_left=hitlag,
                    )
                    controls, _ = self.controls(player)
                    self.assertFalse(can_jump(player, self.frame_data))
                    self.assertFalse(controls.character_state.can_jump())

    def test_cargo_jump_keeps_existing_stale_hitstun_filter(self) -> None:
        for raw_action in range(351, 356):
            player = melee.PlayerState(
                character=melee.Character.DK, action=melee.Action(raw_action),
                on_ground=True, hitstun_frames_left=10,
            )
            controls, _ = self.controls(player)
            with self.subTest(raw_action=raw_action):
                self.assertTrue(can_jump(player, self.frame_data))
                self.assertTrue(controls.character_state.can_jump())

    def test_cargo_jump_preserves_real_hitstun_gate(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.DK, action=melee.Action.DAMAGE_FLY_HIGH,
            on_ground=True, hitstun_frames_left=10,
        )
        controls, _ = self.controls(player)
        self.assertFalse(can_jump(player, self.frame_data))
        self.assertFalse(controls.character_state.can_jump())

    def test_peach_double_jump_estimate_uses_elapsed_time_not_the_public_key(self) -> None:
        stream = CounterStream()
        for raw in (0, 1, 30, 59):
            with self.subTest(raw=raw):
                player = stream.step(9, 27, raw, air=True)
                self.assertEqual(player.action_frame, raw + 1)
                self.assertAlmostEqual(self.frame_data.dj_height(player), 33.218964577 * (1 - raw / 60))

    def test_can_jump_during_late_normal_landing_iasa(self) -> None:
        stream = CounterStream()
        for fighter in range(27):
            lag = {23: 2, 3: 5, 25: 5, 5: 6}.get(fighter, 4)
            for raw, expected in ((lag - 1, False), (lag, True)):
                with self.subTest(fighter=fighter, raw=raw):
                    player = stream.step(fighter, melee.Action.LANDING.value, raw)
                    self.assertEqual(player.action_frame, raw + 1)
                    controls, _ = self.controls(player)

                    self.assertEqual(can_jump(player, self.frame_data), expected)
                    self.assertEqual(controls.character_state.can_jump(), expected)

    def test_can_jump_rejects_other_landing_actions(self) -> None:
        for action in (
            melee.Action.LANDING_SPECIAL,
            melee.Action.NAIR_LANDING,
            melee.Action.FAIR_LANDING,
            melee.Action.BAIR_LANDING,
            melee.Action.UAIR_LANDING,
            melee.Action.DAIR_LANDING,
        ):
            with self.subTest(action=action):
                player = melee.PlayerState(
                    character=melee.Character.FOX,
                    action=action,
                    action_frame=100,
                    on_ground=True,
                )
                controls, _ = self.controls(player)

                self.assertFalse(can_jump(player, self.frame_data))
                self.assertFalse(controls.character_state.can_jump())

    def test_can_jump_during_normal_landing_keeps_hitlag_gate(self) -> None:
        player = melee.PlayerState(
            character=melee.Character.FOX,
            action=melee.Action.LANDING,
            action_frame=5,
            on_ground=True,
            hitlag_left=1,
        )
        controls, _ = self.controls(player)

        self.assertFalse(can_jump(player, self.frame_data))
        self.assertFalse(controls.character_state.can_jump())


class RecordingMontage(InputMontage):
    def __init__(
        self,
        frame_limit=3,
        cancel_montage=None,
        *,
        start_allowed=True,
        abort=None,
        results=(),
        name=None,
    ):
        super().__init__(frame_limit, cancel_montage, name=name)
        self.start_allowed = start_allowed
        self.abort = abort
        self.results = list(results)
        self.can_start_calls = 0
        self.should_abort_calls = 0
        self.on_tick_calls = 0

    def can_start(self, controls, player_state, opponent_state, state):
        self.can_start_calls += 1
        return self.start_allowed

    def should_abort(self, controls, player_state, opponent_state, state):
        self.should_abort_calls += 1
        return self.abort

    def on_tick(self, controls, player_state, opponent_state, state):
        self.on_tick_calls += 1
        if self.results:
            return self.results.pop(0)
        return self


class RecordingStatefulMontage(StatefulInputMontage[int]):
    def __init__(
        self,
        initial_state,
        *,
        abort=None,
        fallback=None,
        results=(),
        name=None,
    ):
        super().__init__(3, initial_state, name=name)
        self.abort = abort
        self.fallback = fallback
        self.results = list(results)
        self.on_tick_states = []
        self.should_abort_states = []
        self.cancel_states = []

    def can_start(self, controls, player_state, opponent_state, state):
        return True

    def stateful_on_tick(
        self,
        controls,
        player_state,
        opponent_state,
        state,
        input_state,
    ):
        self.on_tick_states.append(input_state)
        result = self.results.pop(0) if self.results else self
        return input_state + 1, result

    def stateful_should_abort(
        self,
        controls,
        player_state,
        opponent_state,
        state,
        input_state,
    ):
        self.should_abort_states.append(input_state)
        return self.abort

    def stateful_cancel(
        self,
        controls,
        player_state,
        opponent_state,
        state,
        input_state,
    ):
        self.cancel_states.append(input_state)
        return self.fallback


class RecordingMontageControls:
    def __init__(self):
        self.release_count = 0

    def release_all(self):
        self.release_count += 1


class InputMontageTests(unittest.TestCase):
    def setUp(self):
        self.controls = RecordingMontageControls()
        self.player_state = object()
        self.opponent_state = object()
        self.game_state = melee.GameState()

    def tick(self, montage):
        return montage.tick(
            self.controls,
            self.player_state,
            self.opponent_state,
            self.game_state,
        )

    def cancel(self, montage):
        return montage.cancel(
            self.controls,
            self.player_state,
            self.opponent_state,
            self.game_state,
        )

    def test_frame_limit_must_be_positive(self):
        for frame_limit in (0, -1):
            with (
                self.subTest(frame_limit=frame_limit),
                self.assertRaisesRegex(ValueError, "greater than zero"),
            ):
                RecordingMontage(frame_limit)

    def test_waiting_montage_returns_itself_without_using_frame_budget(self):
        montage = RecordingMontage(frame_limit=1, start_allowed=False)

        self.assertIs(self.tick(montage), montage)
        self.assertIs(self.tick(montage), montage)
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(montage.on_tick_calls, 0)

        montage.start_allowed = True
        self.assertIs(self.tick(montage), montage)
        self.assertEqual(montage.get_montage_state(), MontageState.Active)
        self.assertEqual(montage.on_tick_calls, 1)

    def test_montage_name_defaults_to_concrete_class_and_accepts_override(self):
        self.assertEqual(RecordingMontage().get_name(), "RecordingMontage")
        self.assertEqual(RecordingMontage(name="approach").get_name(), "approach")
        self.assertEqual(RecordingStatefulMontage(0).get_name(), "RecordingStatefulMontage")
        self.assertEqual(RecordingStatefulMontage(0, name="stateful").get_name(), "stateful")

    def test_true_finishes_montage_and_terminal_instances_cannot_restart(self):
        montage = RecordingMontage(results=(True,))

        self.assertIs(self.tick(montage), True)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertIs(self.tick(montage), False)
        self.assertEqual(montage.on_tick_calls, 1)

    def test_false_aborts_montage(self):
        montage = RecordingMontage(results=(False,))

        with self.assertWarnsRegex(
            DeprecationWarning,
            r"Returning False from InputMontage\.on_tick\(\) is deprecated",
        ):
            self.assertEqual(self.tick(montage), Abort("on_tick returned False"))
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertIs(self.tick(montage), False)
        self.assertEqual(montage.on_tick_calls, 1)
        self.assertEqual(self.controls.release_count, 1)

    def test_reasoned_on_tick_abort_is_returned_unchanged(self):
        abort = Abort("target moved out of range")
        montage = RecordingMontage(results=(abort,))

        self.assertIs(self.tick(montage), abort)
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.release_count, 1)

    def test_abort_notifies_named_listeners_once_with_same_result(self):
        abort = Abort("target moved out of range")
        montage = RecordingMontage(results=(abort,))
        observed = []
        montage.add_abort_listener(Listener.create("observer", lambda result: observed.append(("first", result))))
        replacement = Listener.create(
            "observer",
            lambda result: observed.append(("replacement", result)),
        )

        self.assertIs(montage.add_abort_listener(replacement), montage)
        self.assertIs(montage.get_abort_listeners().get("observer"), replacement)
        self.assertIs(self.tick(montage), abort)
        self.assertIs(self.tick(montage), False)
        self.assertEqual(observed, [("replacement", abort)])

    def test_abort_logs_montage_name_at_warning(self):
        abort = Abort("spacing became unsafe")
        montage = RecordingMontage(abort=abort, name="unsafe approach")

        with self.assertLogs("melee.bot.input_montage", level="WARNING") as captured:
            self.assertIs(self.tick(montage), abort)

        self.assertEqual(
            captured.output,
            ["WARNING:melee.bot.input_montage:Input montage unsafe approach aborted: spacing became unsafe"],
        )

    def test_should_abort_prevents_input_tick(self):
        abort = Abort("player was hit")
        montage = RecordingMontage(abort=abort)

        self.assertIs(self.tick(montage), abort)
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(montage.should_abort_calls, 1)
        self.assertEqual(montage.on_tick_calls, 0)
        self.assertEqual(self.controls.release_count, 1)

    def test_should_abort_prevents_pre_tick_listeners(self):
        calls = []
        montage = RecordingMontage(abort=True)
        montage.add_pre_tick_listener(
            lambda controls, player_state, opponent_state, state: calls.append("listener") or PreTickResult.CONTINUE
        )

        with self.assertWarnsRegex(
            DeprecationWarning,
            r"Returning bool from InputMontage\.should_abort\(\) is deprecated",
        ):
            self.assertEqual(self.tick(montage), Abort("should_abort returned True"))
        self.assertEqual(calls, [])
        self.assertEqual(montage.on_tick_calls, 0)
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)

    def test_false_should_abort_result_is_deprecated_but_continues(self):
        montage = RecordingMontage(abort=False, results=(True,))

        with self.assertWarnsRegex(
            DeprecationWarning,
            r"Returning bool from InputMontage\.should_abort\(\) is deprecated",
        ):
            self.assertIs(self.tick(montage), True)

    def test_invalid_tick_result_aborts_and_raises(self):
        montage = RecordingMontage(results=(None,))

        with self.assertRaisesRegex(TypeError, "InputMontage, Abort, or bool"):
            self.tick(montage)
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertIs(self.tick(montage), False)
        self.assertEqual(self.controls.release_count, 1)

    def test_frame_limit_allows_exact_number_of_active_ticks(self):
        montage = RecordingMontage(frame_limit=2)

        self.assertIs(self.tick(montage), montage)
        self.assertIs(self.tick(montage), montage)
        self.assertEqual(montage.on_tick_calls, 2)
        self.assertIs(self.tick(montage), False)
        self.assertEqual(montage.get_montage_state(), MontageState.TimedOut)
        self.assertEqual(montage.on_tick_calls, 2)
        self.assertEqual(self.controls.release_count, 1)

    def test_returning_another_montage_finishes_current_node(self):
        follow_up = RecordingMontage(results=(True,))
        montage = RecordingMontage(results=(follow_up,))

        self.assertIs(self.tick(montage), follow_up)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(follow_up.get_montage_state(), MontageState.Waiting)
        self.assertEqual(follow_up.on_tick_calls, 0)

        self.assertIs(self.tick(follow_up), True)
        self.assertEqual(follow_up.get_montage_state(), MontageState.Finished)

    def test_branches_are_checked_in_insertion_order(self):
        unavailable = RecordingMontage(start_allowed=False, results=(True,))
        selected = RecordingMontage(results=(True,))
        ignored = RecordingMontage(results=(True,))
        montage = RecordingMontage(results=(True,))
        self.assertIs(
            montage.add_branch(unavailable).add_branch(selected).add_branch(ignored),
            montage,
        )

        self.assertIs(self.tick(montage), selected)
        self.assertEqual(unavailable.can_start_calls, 1)
        self.assertEqual(selected.can_start_calls, 1)
        self.assertEqual(ignored.can_start_calls, 0)
        self.assertEqual(unavailable.get_montage_state(), MontageState.Waiting)
        self.assertEqual(selected.get_montage_state(), MontageState.Active)
        self.assertEqual(selected.on_tick_calls, 0)
        self.assertEqual(ignored.get_montage_state(), MontageState.Waiting)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

        self.assertIs(self.tick(selected), True)
        self.assertEqual(selected.get_montage_state(), MontageState.Finished)

    def test_completed_montage_returns_branch_without_ticking_it(self):
        branch = RecordingMontage(results=(True,))
        montage = RecordingMontage(results=(True,))
        montage.add_branch(branch)

        self.assertIs(self.tick(montage), branch)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(branch.get_montage_state(), MontageState.Active)
        self.assertEqual(branch.on_tick_calls, 0)

        self.assertIs(self.tick(branch), True)
        self.assertEqual(branch.get_montage_state(), MontageState.Finished)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_each_segment_finishes_before_returning_its_branch(self):
        terminal = RecordingMontage(results=(True,))
        middle = RecordingMontage(results=(True,))
        middle.add_branch(terminal)
        montage = RecordingMontage(results=(True,))
        montage.add_branch(middle)

        self.assertIs(self.tick(montage), middle)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(middle.get_montage_state(), MontageState.Active)

        self.assertIs(self.tick(middle), terminal)
        self.assertEqual(middle.get_montage_state(), MontageState.Finished)
        self.assertEqual(terminal.get_montage_state(), MontageState.Active)

        self.assertIs(self.tick(terminal), True)
        self.assertEqual(terminal.get_montage_state(), MontageState.Finished)

    def test_completed_segment_aborts_when_no_branch_can_start(self):
        montage = RecordingMontage(results=(True,))
        montage.add_branch(RecordingMontage(start_allowed=False))
        montage.add_branch(RecordingMontage(start_allowed=False))

        self.assertEqual(self.tick(montage), Abort("no configured branch could start"))
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.release_count, 1)

    def test_branch_failure_does_not_change_finished_predecessor(self):
        abort = Abort("branch failed")
        branch = RecordingMontage(results=(abort,))
        montage = RecordingMontage(results=(True,))
        montage.add_branch(branch)

        self.assertIs(self.tick(montage), branch)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(self.controls.release_count, 0)

        self.assertIs(self.tick(branch), abort)
        self.assertEqual(branch.get_montage_state(), MontageState.Aborted)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(self.controls.release_count, 1)

    def test_add_branch_rejects_self_reference(self):
        montage = RecordingMontage()

        with self.assertRaisesRegex(ValueError, "itself"):
            montage.add_branch(montage)

    def test_pre_tick_result_combines_by_precedence(self):
        for left, right, expected in (
            (PreTickResult.CONTINUE, PreTickResult.CONTINUE, PreTickResult.CONTINUE),
            (
                PreTickResult.CONTINUE,
                PreTickResult.EARLY_COMPLETION,
                PreTickResult.EARLY_COMPLETION,
            ),
            (PreTickResult.CONTINUE, PreTickResult.ABORTED, PreTickResult.ABORTED),
            (
                PreTickResult.EARLY_COMPLETION,
                PreTickResult.CONTINUE,
                PreTickResult.EARLY_COMPLETION,
            ),
            (
                PreTickResult.EARLY_COMPLETION,
                PreTickResult.EARLY_COMPLETION,
                PreTickResult.EARLY_COMPLETION,
            ),
            (
                PreTickResult.EARLY_COMPLETION,
                PreTickResult.ABORTED,
                PreTickResult.ABORTED,
            ),
            (PreTickResult.ABORTED, PreTickResult.CONTINUE, PreTickResult.ABORTED),
            (
                PreTickResult.ABORTED,
                PreTickResult.EARLY_COMPLETION,
                PreTickResult.ABORTED,
            ),
            (PreTickResult.ABORTED, PreTickResult.ABORTED, PreTickResult.ABORTED),
        ):
            with self.subTest(left=left, right=right):
                self.assertIs(left.combine(right), expected)

    def test_pre_tick_aborted_creates_reasoned_abort(self):
        self.assertEqual(
            PreTickResult.Aborted("opponent left range"),
            Abort("opponent left range"),
        )

    def test_pre_tick_continue_listeners_run_in_insertion_order_before_tick(self):
        calls = []
        montage = RecordingMontage(results=(True,))

        def listener(name):
            def run(controls, player_state, opponent_state, state):
                self.assertIs(controls, self.controls)
                self.assertIs(player_state, self.player_state)
                self.assertIs(opponent_state, self.opponent_state)
                self.assertIs(state, self.game_state)
                calls.append(name)
                return PreTickResult.CONTINUE

            return run

        self.assertIs(
            montage.add_pre_tick_listener(listener("first")).add_pre_tick_listener(listener("second")),
            montage,
        )

        self.assertIs(self.tick(montage), True)
        self.assertEqual(calls, ["first", "second"])
        self.assertEqual(montage.on_tick_calls, 1)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_named_pre_tick_listener_replaces_in_original_order(self):
        calls = []
        montage = RecordingMontage(results=(True,))

        def listener(name):
            return lambda controls, player_state, opponent_state, state: calls.append(name) or PreTickResult.CONTINUE

        montage.add_pre_tick_listener(Listener.create("shared", listener("first")))
        montage.add_pre_tick_listener(Listener.create("middle", listener("middle")))
        replacement = Listener.create("shared", listener("replacement"))
        montage.add_pre_tick_listener(replacement)

        self.assertIs(self.tick(montage), True)
        self.assertEqual(calls, ["replacement", "middle"])
        self.assertIs(montage.get_pre_tick_listeners().get("shared"), replacement)

    def test_pre_tick_early_completion_selects_branch_without_ticking(self):
        branch = RecordingMontage(results=(True,))
        montage = RecordingMontage()
        montage.add_branch(branch).add_pre_tick_listener(
            lambda controls, player_state, opponent_state, state: PreTickResult.EARLY_COMPLETION
        )

        self.assertIs(self.tick(montage), branch)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(montage.on_tick_calls, 0)
        self.assertEqual(branch.get_montage_state(), MontageState.Active)
        self.assertEqual(branch.on_tick_calls, 0)

    def test_pre_tick_abort_overrides_early_completion_after_all_listeners_run(self):
        calls = []
        montage = RecordingMontage(results=(True,))
        for name, result in (
            ("continue", PreTickResult.CONTINUE),
            ("complete", PreTickResult.EARLY_COMPLETION),
            ("abort", PreTickResult.ABORTED),
            ("after-abort", PreTickResult.CONTINUE),
        ):
            montage.add_pre_tick_listener(
                lambda controls, player_state, opponent_state, state, name=name, result=result: (
                    calls.append(name) or result
                )
            )

        with self.assertWarnsRegex(
            DeprecationWarning,
            r"PreTickResult\.ABORTED is deprecated",
        ):
            self.assertEqual(
                self.tick(montage),
                Abort("pre-tick listener returned ABORTED"),
            )
        self.assertEqual(calls, ["continue", "complete", "abort", "after-abort"])
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(montage.on_tick_calls, 0)
        self.assertEqual(self.controls.release_count, 1)

    def test_reasoned_pre_tick_abort_uses_first_reason_and_runs_all_listeners(self):
        calls = []
        first_abort = PreTickResult.Aborted("opponent left range")
        montage = RecordingMontage(results=(True,))
        for name, result in (
            ("first", first_abort),
            ("complete", PreTickResult.EARLY_COMPLETION),
            ("second", PreTickResult.Aborted("later reason")),
        ):
            montage.add_pre_tick_listener(
                lambda controls, player_state, opponent_state, state, name=name, result=result: (
                    calls.append(name) or result
                )
            )

        self.assertIs(self.tick(montage), first_abort)
        self.assertEqual(calls, ["first", "complete", "second"])
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(montage.on_tick_calls, 0)

    def test_pre_tick_early_completion_overrides_continue(self):
        montage = RecordingMontage(results=(False,))
        montage.add_pre_tick_listener(
            lambda controls, player_state, opponent_state, state: PreTickResult.EARLY_COMPLETION
        ).add_pre_tick_listener(lambda controls, player_state, opponent_state, state: PreTickResult.CONTINUE)

        self.assertIs(self.tick(montage), True)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(montage.on_tick_calls, 0)
        self.assertEqual(self.controls.release_count, 0)

    def test_stateful_montage_replaces_state_between_ticks(self):
        montage = RecordingStatefulMontage(10)
        montage.results = [montage, True]

        self.assertIs(self.tick(montage), montage)
        self.assertIs(self.tick(montage), True)
        self.assertEqual(montage.should_abort_states, [10, 11])
        self.assertEqual(montage.on_tick_states, [10, 11])
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_stateful_pre_tick_listeners_receive_current_state_in_shared_order(self):
        calls = []
        montage = RecordingStatefulMontage(10)
        montage.results = [montage, montage]

        def base_listener(controls, player_state, opponent_state, state):
            calls.append(("base", None))
            return PreTickResult.CONTINUE

        def stateful_listener(controls, player_state, opponent_state, state, input_state):
            calls.append(("stateful", input_state))
            if input_state == 11:
                return PreTickResult.EARLY_COMPLETION
            return PreTickResult.CONTINUE

        self.assertIs(
            montage.add_pre_tick_listener(base_listener)
            .add_stateful_pre_tick_listener(stateful_listener)
            .add_pre_tick_listener(
                lambda controls, player_state, opponent_state, state: (
                    calls.append(("last", None)) or PreTickResult.CONTINUE
                )
            ),
            montage,
        )

        self.assertIs(self.tick(montage), montage)
        self.assertIs(self.tick(montage), True)
        self.assertEqual(
            calls,
            [
                ("base", None),
                ("stateful", 10),
                ("last", None),
                ("base", None),
                ("stateful", 11),
                ("last", None),
            ],
        )
        self.assertEqual(montage.on_tick_states, [10])
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_named_stateful_listener_preserves_identifier_when_adapted(self):
        calls = []
        montage = RecordingStatefulMontage(10)
        montage.results = [True]

        def listener(name):
            return lambda controls, player_state, opponent_state, state, input_state: (
                calls.append((name, input_state)) or PreTickResult.CONTINUE
            )

        montage.add_stateful_pre_tick_listener(Listener.create("shared", listener("first")))
        montage.add_stateful_pre_tick_listener(Listener.create("shared", listener("replacement")))

        self.assertIs(self.tick(montage), True)
        self.assertEqual(calls, [("replacement", 10)])
        self.assertEqual(montage.on_tick_states, [10])
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_stateful_abort_reads_initial_state_without_ticking(self):
        abort = Abort("state no longer viable")
        montage = RecordingStatefulMontage(4, abort=abort)

        self.assertIs(self.tick(montage), abort)
        self.assertEqual(montage.should_abort_states, [4])
        self.assertEqual(montage.on_tick_states, [])
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.release_count, 1)

    def test_stateful_cancel_receives_latest_state(self):
        fallback = RecordingMontage()
        montage = RecordingStatefulMontage(7, fallback=fallback)

        self.assertIsNone(self.cancel(montage))
        self.assertEqual(montage.cancel_states, [])

        self.assertIs(self.tick(montage), montage)
        self.assertIs(self.cancel(montage), fallback)
        self.assertEqual(montage.cancel_states, [8])
        self.assertEqual(montage.get_montage_state(), MontageState.Cancelled)
        self.assertEqual(self.controls.release_count, 1)

        self.assertIsNone(self.cancel(montage))
        self.assertEqual(montage.cancel_states, [8])

    def test_anonymous_montage_delegates_to_supplied_callables(self):
        calls = []
        fallback = RecordingMontage()
        montage = None

        def on_tick(controls, player_state, opponent_state, state, input_state):
            calls.append(("on_tick", input_state))
            return input_state + 1, montage

        montage = AnonymousInputMontage(
            frame_limit=2,
            initial_state=20,
            name="anonymous",
            can_start=lambda controls, player_state, opponent_state, state: calls.append(("can_start", None)) or True,
            on_tick=on_tick,
            should_abort=lambda controls, player_state, opponent_state, state, input_state: (
                calls.append(("should_abort", input_state)) or None
            ),
            cancel=lambda controls, player_state, opponent_state, state, input_state: (
                calls.append(("cancel", input_state)) or fallback
            ),
        )

        self.assertEqual(montage.get_name(), "anonymous")
        self.assertIs(self.tick(montage), montage)
        self.assertEqual(
            calls,
            [
                ("can_start", None),
                ("should_abort", 20),
                ("on_tick", 20),
            ],
        )

        self.assertIs(self.cancel(montage), fallback)
        self.assertEqual(calls[-1], ("cancel", 21))

    def test_anonymous_montage_propagates_abort_reason(self):
        abort = Abort("anonymous condition failed")
        overloads = get_overloads(AnonymousInputMontage.__init__)
        self.assertEqual(
            overloads[1].__deprecated__,
            "Pass an explicit name to AnonymousInputMontage().",
        )
        with self.assertWarnsRegex(DeprecationWarning, "without a name is deprecated"):
            montage = AnonymousInputMontage(
                frame_limit=2,
                initial_state=20,
                can_start=lambda controls, player_state, opponent_state, state: True,
                on_tick=lambda controls, player_state, opponent_state, state, input_state: (
                    input_state,
                    True,
                ),
                should_abort=lambda controls, player_state, opponent_state, state, input_state: abort,
                cancel=lambda controls, player_state, opponent_state, state, input_state: None,
            )

        self.assertEqual(montage.get_name(), "Anonymous Montage")
        self.assertIs(self.tick(montage), abort)
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)

    def test_anonymous_montage_validates_frame_limit(self):
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            AnonymousInputMontage(
                frame_limit=0,
                initial_state=None,
                name="Invalid Montage",
                can_start=lambda controls, player_state, opponent_state, state: True,
                on_tick=lambda controls, player_state, opponent_state, state, input_state: (
                    input_state,
                    True,
                ),
                should_abort=lambda controls, player_state, opponent_state, state, input_state: None,
                cancel=lambda controls, player_state, opponent_state, state, input_state: None,
            )

    def test_cancel_active_montage_returns_configured_fallback(self):
        fallback = RecordingMontage()
        montage = RecordingMontage(cancel_montage=fallback)

        self.assertIsNone(self.cancel(montage))
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)

        self.assertIs(self.tick(montage), montage)
        self.assertIs(self.cancel(montage), fallback)
        self.assertEqual(montage.get_montage_state(), MontageState.Cancelled)
        self.assertEqual(fallback.get_montage_state(), MontageState.Waiting)
        self.assertIs(self.tick(montage), False)
        self.assertEqual(self.controls.release_count, 1)

    def test_cancel_without_fallback_returns_none(self):
        montage = RecordingMontage()
        self.assertIs(self.tick(montage), montage)

        self.assertIsNone(self.cancel(montage))
        self.assertEqual(montage.get_montage_state(), MontageState.Cancelled)
        self.assertEqual(self.controls.release_count, 1)


class RecordingTechniqueControls:
    def __init__(self):
        self.calls = []
        self.attack_result = object()
        self.release_result = object()

    def release_all(self):
        self.calls.append(("release_all",))

    def _button_was_held(self, button: melee.Button) -> bool:
        return False

    def press_button(self, button):
        self.calls.append(("press_button", button))

    def attack(self, attack_type, *, hold=None):
        self.calls.append(("attack", attack_type, hold))
        return self.attack_result

    def release(self, hold):
        self.calls.append(("release", hold))
        return self.release_result

    def smash_turn(self):
        self.calls.append(("smash_turn",))

    def tilt_stick(
        self,
        reference_axis,
        angle_degrees,
        *,
        magnitude=1.0,
        stick=melee.Button.BUTTON_MAIN,
    ):
        self.calls.append(
            (
                "tilt_stick",
                reference_axis,
                angle_degrees,
                magnitude,
                stick,
            )
        )

    def tilt_analog(self, button, x, y):
        if button not in {melee.Button.BUTTON_MAIN, melee.Button.BUTTON_C}:
            raise ValueError(f"Invalid button type {button} for tilt_analog.")
        if not math.isfinite(x) or not math.isfinite(y) or not 0.0 <= x <= 1.0 or not 0.0 <= y <= 1.0:
            raise ValueError("stick coordinates must be finite and between 0 and 1 inclusive")
        self.calls.append(("tilt_analog", button, x, y))

    def platform_drop(self):
        self.calls.append(("platform_drop",))
        return True

    def take_calls(self):
        calls = self.calls
        self.calls = []
        return calls


class AttackMontageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame_data = melee.FrameData()

    def setUp(self):
        self.controller = RecordingSimpleController()
        self.player = melee.PlayerState(character=melee.Character.MARIO, action=melee.Action.STANDING, on_ground=True)

    def snapshot(self, frame, *, port=1):
        game = melee.GameState(frame=frame, players={port: self.player})
        controls = SimpleControls(game, port, self.controller, frame_data=self.frame_data)
        opponent = CharacterState(game, 3, frame_data=self.frame_data)
        return controls, controls.character_state, opponent, game

    def assert_neutral(self):
        self.assertFalse(self.controller.buttons)
        self.assertEqual(self.controller.main_stick, (0.5, 0.5))
        self.assertEqual(self.controller.c_stick, (0.5, 0.5))

    def test_jab_retries_alternate_packets_and_only_later_startup_succeeds(self):
        montage = AttackMontage(AttackType.JAB)
        for frame, pressed in enumerate((True, False, True)):
            args = self.snapshot(frame)
            self.assertIs(montage.tick(*args), montage)
            self.assertEqual(self.controller.buttons, {melee.Button.BUTTON_A} if pressed else set())
            self.controller.prev = copy.deepcopy(self.controller.current)
        self.player.action = melee.Action.NEUTRAL_ATTACK_1
        self.assertIs(montage.tick(*self.snapshot(2)), montage)
        self.assertIsNone(montage.get_framedata())
        self.assertIn(melee.Button.BUTTON_A, self.controller.buttons)
        self.assertIs(montage.tick(*self.snapshot(3)), True)
        self.assertIs(montage.get_framedata().action, melee.Action.NEUTRAL_ATTACK_1)
        self.assert_neutral()

    def test_neutral_preparation_alone_cannot_confirm_startup(self):
        for move, button, action in (
            (AttackType.JAB, melee.Button.BUTTON_A, melee.Action.NEUTRAL_ATTACK_1),
            (AttackType.UTILT, melee.Button.BUTTON_A, melee.Action.UPTILT),
            (AttackType.SIDE_B, melee.Button.BUTTON_B, melee.Action.MARIO_SPECIAL_S),
        ):
            with self.subTest(move=move):
                self.player.action = melee.Action.STANDING
                self.controller.prev.button[button] = True
                montage = AttackMontage(move)
                self.assertIs(montage.tick(*self.snapshot(0)), montage)
                self.assert_neutral()
                self.player.action = action
                self.assertIsInstance(montage.tick(*self.snapshot(1)), Abort)
                self.assertIsNone(montage.get_framedata())
                self.controller.prev.button[button] = False

    def test_reset_or_earlier_snapshot_cannot_confirm_requested_action(self):
        for reset in ("stock", "frame"):
            with self.subTest(reset=reset):
                self.player.action = melee.Action.STANDING
                self.player.stock = 3
                montage = AttackMontage(AttackType.JAB)
                self.assertIs(montage.tick(*self.snapshot(10)), montage)
                self.player.action = melee.Action.NEUTRAL_ATTACK_1
                if reset == "stock":
                    self.player.stock = 2
                self.assertIsInstance(montage.tick(*self.snapshot(11 if reset == "stock" else 9)), Abort)
                self.assertIsNone(montage.get_framedata())
                self.assert_neutral()

    def test_branch_handoff_rechecks_eligibility_before_first_input(self):
        opener = AttackMontage(AttackType.JAB)
        child = AttackMontage(AttackType.UTILT)
        opener.add_branch(child)
        opener.add_pre_tick_listener(lambda *_: PreTickResult.EARLY_COMPLETION)
        self.assertIs(opener.tick(*self.snapshot(0)), child)
        self.assertIsNone(opener.get_framedata())
        self.player.action = melee.Action.UPTILT
        self.assertIsInstance(child.tick(*self.snapshot(1)), Abort)
        self.assertIsNone(child.get_framedata())
        self.assert_neutral()

    def test_aerial_resets_held_c_stick_and_accepts_delayed_start_after_release(self):
        self.player.action = melee.Action.FALLING
        self.player.on_ground = False
        self.player.controller_state.c_stick = (0.0, 0.5)
        montage = AttackMontage(AttackType.FAIR)
        self.assertIs(montage.tick(*self.snapshot(1)), montage)
        self.assert_neutral()
        self.player.controller_state.c_stick = (0.5, 0.5)
        self.assertIs(montage.tick(*self.snapshot(2)), montage)
        self.assertEqual(self.controller.c_stick, (1.0, 0.5))
        self.assertFalse(self.controller.buttons)
        self.assertIs(montage.tick(*self.snapshot(3)), montage)
        self.assert_neutral()
        self.player.action = melee.Action.FAIR
        self.assertIs(montage.tick(*self.snapshot(4)), True)
        self.assert_neutral()

    def test_observed_starts_use_character_and_move_specific_actions(self):
        for character, move, before, after, on_ground in (
            (melee.Character.FOX, AttackType.DASH_ATTACK, melee.Action.RUNNING, melee.Action.DASH_ATTACK, True),
            (melee.Character.PEACH, AttackType.FAIR, melee.Action.FALLING, melee.Action(345), False),
            (melee.Character.GAMEANDWATCH, AttackType.DTILT, melee.Action.STANDING, melee.Action(345), True),
            (melee.Character.GAMEANDWATCH, AttackType.JAB, melee.Action.STANDING, melee.Action(341), True),
            (melee.Character.GAMEANDWATCH, AttackType.UAIR, melee.Action.FALLING, melee.Action(349), False),
            (melee.Character.MARIO, AttackType.UP_B, melee.Action.FALLING, melee.Action.MARIO_SPECIAL_AIR_HI, False),
            (melee.Character.MARIO, AttackType.NEUTRAL_B, melee.Action.STANDING, melee.Action.MARIO_SPECIAL_N, True),
        ):
            with self.subTest(character=character, move=move):
                self.player = melee.PlayerState(character=character, action=before, on_ground=on_ground)
                montage = AttackMontage(move)
                self.assertIs(montage.tick(*self.snapshot(0)), montage)
                self.assertIs(montage.get_montage_state(), MontageState.Active)
                self.player.action = after
                self.assertIs(montage.tick(*self.snapshot(1)), True)
                self.assertIs(montage.get_framedata().action, after)
                self.assert_neutral()

    def test_kirby_dash_attack_confirms_only_grounded_character_specific_startup(self):
        for character, action, grounded, expected in (
            (melee.Character.KIRBY, melee.Action(351), True, True),
            (melee.Character.KIRBY, melee.Action.DASH_ATTACK, True, False),
            (melee.Character.KIRBY, melee.Action(352), False, False),
            (melee.Character.KIRBY, melee.Action(351), False, False),
            (melee.Character.FOX, melee.Action(351), True, False),
        ):
            with self.subTest(character=character, action=action, grounded=grounded):
                self.player = melee.PlayerState(character=character, action=melee.Action.RUNNING, on_ground=True)
                montage = AttackMontage(AttackType.DASH_ATTACK)
                self.assertTrue(montage.can_start(*self.snapshot(0)))
                self.assertIs(montage.tick(*self.snapshot(0)), montage)
                self.assertIn(melee.Button.BUTTON_A, self.controller.buttons)
                self.assertIsNone(montage.get_framedata())
                self.player.action, self.player.on_ground = action, grounded
                result = montage.tick(*self.snapshot(1))
                if expected:
                    self.assertIs(result, True)
                    self.assertIs(montage.get_framedata().character, character)
                    self.assertIs(montage.get_framedata().action, action)
                else:
                    self.assertIsInstance(result, Abort)
                    self.assertIsNone(montage.get_framedata())
                self.assert_neutral()

    def test_ineligible_active_and_specialized_moves_do_not_write_inputs(self):
        self.controller.press_button(melee.Button.BUTTON_Y)
        for character, move, action in (
            (melee.Character.MARIO, AttackType.FAIR, melee.Action.STANDING),
            (melee.Character.MARIO, AttackType.JAB, melee.Action.NEUTRAL_ATTACK_1),
            (melee.Character.KIRBY, AttackType.DASH_ATTACK, melee.Action(351)),
            (melee.Character.MARIO, AttackType.DTILT, melee.Action.SHIELD_STUN),
            (melee.Character.SAMUS, AttackType.NEUTRAL_B, melee.Action.STANDING),
            (melee.Character.MARTH, AttackType.SIDE_B, melee.Action.STANDING),
            (melee.Character.PIKACHU, AttackType.UP_B, melee.Action.STANDING),
        ):
            with self.subTest(character=character, move=move):
                self.player.character, self.player.action = character, action
                montage = AttackMontage(move)
                self.assertFalse(montage.can_start(*self.snapshot(0)))
                self.assertIs(montage.tick(*self.snapshot(0)), montage)
                self.assertIs(montage.get_montage_state(), MontageState.Waiting)
                self.assertEqual(self.controller.buttons, {melee.Button.BUTTON_Y})
        for move in (AttackType.FSMASH, AttackType.USMASH, AttackType.GRAB, AttackType.FTHROW, AttackType.DOWN_B):
            with self.assertRaises(ValueError):
                AttackMontage(move)

    def test_wrong_actions_and_interruption_abort_cleanly(self):
        for move, wrong, ground in (
            (AttackType.JAB, melee.Action.NEUTRAL_ATTACK_2, True),
            (AttackType.FTILT, melee.Action.FTILT_HIGH, True),
            (AttackType.LTILT, melee.Action.FTILT_MID, True),
            (AttackType.UTILT, melee.Action.DAMAGE_HIGH_1, True),
            (AttackType.FAIR, melee.Action.BAIR, False),
            (AttackType.FAIR, melee.Action.FAIR_LANDING, False),
            (AttackType.UP_B, melee.Action.MARIO_SPECIAL_HI, False),
            (AttackType.NEUTRAL_B, melee.Action.MARIO_SPECIAL_S, True),
        ):
            with self.subTest(move=move, wrong=wrong):
                self.player.action = melee.Action.STANDING if ground else melee.Action.FALLING
                self.player.on_ground = ground
                montage = AttackMontage(move)
                self.assertIs(montage.tick(*self.snapshot(0)), montage)
                self.player.action = wrong
                self.assertIsInstance(montage.tick(*self.snapshot(1)), Abort)
                self.assertIsNone(montage.get_framedata())
                self.assert_neutral()

    def test_port_character_snapshot_and_follower_cannot_supply_startup(self):
        self.player.character = melee.Character.POPO
        self.player.nana = melee.PlayerState(character=melee.Character.NANA, action=melee.Action.STANDING, on_ground=True)
        controls, leader, opponent, game = self.snapshot(0)
        follower = leader.get_nana()
        self.assertFalse(AttackMontage(AttackType.JAB).can_start(controls, follower, opponent, game))
        for change in ("port", "character", "follower", "snapshot", "controller"):
            with self.subTest(change=change):
                self.controller.port = 1
                self.player.character = melee.Character.POPO
                self.player.action = melee.Action.STANDING
                montage = AttackMontage(AttackType.JAB)
                self.assertIs(montage.tick(*self.snapshot(0)), montage)
                self.player.action = self.player.nana.action = melee.Action.NEUTRAL_ATTACK_1
                controls, view, opponent, game = self.snapshot(1, port=2 if change == "port" else 1)
                if change == "character":
                    self.player.character = melee.Character.FOX
                if change == "follower":
                    view = view.get_nana()
                if change == "snapshot":
                    game = self.snapshot(2)[3]
                if change in {"port", "controller"}:
                    self.controller.port = 2
                self.assertIsInstance(montage.tick(controls, view, opponent, game), Abort)
                self.assert_neutral()

    def test_timeout_cancel_and_lost_ground_clear_input(self):
        for terminal in (MontageState.TimedOut, MontageState.Cancelled, MontageState.Aborted):
            with self.subTest(terminal=terminal):
                montage = AttackMontage(AttackType.DTILT, frame_limit=1 if terminal is MontageState.TimedOut else 12)
                self.assertIs(montage.tick(*self.snapshot(0)), montage)
                self.assertIn(melee.Button.BUTTON_A, self.controller.buttons)
                if terminal is MontageState.Cancelled:
                    montage.cancel(*self.snapshot(1))
                else:
                    self.player.on_ground = terminal is not MontageState.Aborted
                    montage.tick(*self.snapshot(1))
                self.assertIs(montage.get_montage_state(), terminal)
                self.assertIsNone(montage.get_framedata())
                self.assert_neutral()


class TechniqueMontageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame_data = melee.FrameData()

    def setUp(self):
        self.controls = RecordingTechniqueControls()
        self.frame = 0

    @staticmethod
    def egg_aim(x=0.5, y=0.5):
        return lambda player_state, opponent_state, game_state: (x, y)

    def test_technique_montages_use_stateful_base_and_human_readable_names(self):
        montages = (
            (AttackMontage(AttackType.JAB), "Jab"),
            (InitiateDashMontage(StickReferenceAxis.RIGHT), "Initiate Dash"),
            (DonkeyKongGiantPunchMontage(), "Giant Punch"),
            (DoubleJumpCancelMontage(AttackType.FAIR), "Double Jump Cancel"),
            (FlareBladeMontage(), "Flare Blade"),
            (JigglypuffRolloutMontage(), "Rollout"),
            (LinkBowMontage(), "Link Bow"),
            (LinkForwardSmashMontage(StickReferenceAxis.RIGHT), "Link Forward Smash"),
            (MewtwoShadowBallMontage(), "Shadow Ball"),
            (LuigiGreenMissileMontage(StickReferenceAxis.RIGHT), "Green Missile"),
            (MultishineMontage(), "Multishine"),
            (WavedashMontage(WavedashDirection.Right, angle_degrees=45.0), "Wavedash"),
            (YoshiEggThrowMontage(self.egg_aim()), "Yoshi Egg Throw"),
            (LedgedashMontage(angle_degrees=45.0), "Ledgedash"),
            (SDIMontage(StickReferenceAxis.RIGHT), "SDI"),
            (SamusChargeShotMontage(), "Charge Shot"),
            (SheikNeedleStormMontage(), "Needle Storm"),
            (ShieldBreakerMontage(), "Shield Breaker"),
            (PerfectPivotMontage(AttackType.JAB), "Perfect Pivot"),
            (PlatformDropFastFallMontage(), "Platform Drop Fast Fall"),
            (
                QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.UP)),
                "Quick Attack / Agility",
            ),
            (SmashAttackMontage(StickReferenceAxis.UP), "Up Smash"),
            (SmashTurnJumpMontage(), "Smash Turn Jump"),
            (SkullBashMontage(StickReferenceAxis.RIGHT), "Skull Bash"),
            (
                SwordDanceMontage(StickReferenceAxis.RIGHT),
                "Dancing Blade / Double-Edge Dance",
            ),
            (SuperWavedashMontage(WavedashDirection.Right), "Super Wavedash"),
        )

        for montage, name in montages:
            with self.subTest(montage=type(montage).__name__):
                self.assertIsInstance(montage, StatefulInputMontage)
                self.assertEqual(montage.get_name(), name)

    def test_super_wavedash_applies_standard_grounded_route_in_both_directions(self):
        for direction, opposite_axis, desired_axis in (
            (WavedashDirection.Right, StickReferenceAxis.LEFT, StickReferenceAxis.RIGHT),
            (WavedashDirection.Left, StickReferenceAxis.RIGHT, StickReferenceAxis.LEFT),
        ):
            with self.subTest(direction=direction):
                montage = SuperWavedashMontage(direction)

                self.assertIs(
                    self.tick(montage, melee.Action.STANDING, character=melee.Character.SAMUS),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        ("tilt_stick", StickReferenceAxis.DOWN, 0.0, 1.0, melee.Button.BUTTON_MAIN),
                        ("press_button", melee.Button.BUTTON_B),
                    ],
                )
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
                        character=melee.Character.SAMUS,
                        action_frame=20,
                        on_ground=False,
                    ),
                    montage,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
                        character=melee.Character.SAMUS,
                        action_frame=36,
                        on_ground=False,
                    ),
                    montage,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.SAMUS_SPECIAL_LW_BOMB,
                        character=melee.Character.SAMUS,
                        action_frame=37,
                        on_ground=True,
                    ),
                    montage,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.SAMUS_SPECIAL_LW_BOMB,
                        character=melee.Character.SAMUS,
                        action_frame=40,
                        on_ground=True,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        ("tilt_stick", opposite_axis, 0.0, 1.0, melee.Button.BUTTON_MAIN),
                    ],
                )
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.SAMUS_SPECIAL_LW_BOMB,
                        character=melee.Character.SAMUS,
                        action_frame=41,
                        on_ground=True,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        ("tilt_stick", desired_axis, 0.0, 1.0, melee.Button.BUTTON_MAIN),
                    ],
                )
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.SAMUS_SPECIAL_LW_BOMB,
                        character=melee.Character.SAMUS,
                        action_frame=42,
                        on_ground=True,
                    ),
                    montage,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.SAMUS_SPECIAL_LW_BOMB,
                        character=melee.Character.SAMUS,
                        action_frame=43,
                    ),
                    montage,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertIs(
                    self.tick(montage, melee.Action.CROUCHING, character=melee.Character.SAMUS),
                    True,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_super_wavedash_supports_crouched_bomb_start(self):
        montage = SuperWavedashMontage(WavedashDirection.Right)

        self.assertIs(
            self.tick(montage, melee.Action.CROUCHING, character=melee.Character.SAMUS),
            montage,
        )
        self.assertIn(("press_button", melee.Button.BUTTON_B), self.controls.take_calls())

    def test_super_wavedash_airborne_start_lands_without_resetting_animation(self):
        for direction in WavedashDirection:
            for height in (0.0, 27.2):
                with self.subTest(direction=direction, height=height):
                    landing_frame = 40
                    geometry = self.launch_geometry(-50, 50, height)
                    montage = SuperWavedashMontage(direction, swd_type=SWDType.Aerial)
                    self.assertIs(self.tick(montage, melee.Action.FALLING,
                        character=melee.Character.SAMUS, on_ground=False,
                        position_y=height + 14.4, stage_geometry=geometry), montage)
                    self.assertIn(("press_button", melee.Button.BUTTON_B), self.controls.take_calls())
                    for frame in range(1, 43):
                        grounded = frame >= landing_frame
                        self.assertIs(self.tick(montage,
                            melee.Action.SAMUS_SPECIAL_LW_BOMB if grounded else melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
                            character=melee.Character.SAMUS, action_frame=frame,
                            on_ground=grounded, position_y=height if grounded else height + 5,
                            stage_geometry=geometry), montage)
                        calls = self.controls.take_calls()
                        if frame in (40, 41):
                            expected = (direction is WavedashDirection.Right) == (frame == 41)
                            self.assertEqual(self.requested_stick_coordinates(calls), (1.0 if expected else 0.0, 0.5))
                        else:
                            self.assertEqual(calls, [("release_all",)])
                    self.assertIs(self.tick(montage, melee.Action.STANDING,
                        character=melee.Character.SAMUS, position_y=height, stage_geometry=geometry), True)
                    self.controls.take_calls()

    @staticmethod
    def launch_geometry(left=90.0, right=100.0, height=27.2):
        # Split and reversed segment endpoints must not become false edges.
        middle = (left + right) / 2
        kind = melee.gamestate.StageSurfaceKind.SEMISOLID
        point = melee.gamestate.StagePoint
        segments = (
            melee.gamestate.StageSegment(1, point(middle, height), point(left, height), kind),
            melee.gamestate.StageSegment(2, point(right, height), point(middle, height), kind),
        )
        surface = melee.gamestate.StageSurface(kind, segments)
        return melee.gamestate.StageGeometry(melee.Stage.FINAL_DESTINATION, 0, segments, (surface,))

    def test_super_wavedash_aerial_waits_without_input_until_height_window(self):
        montage = SuperWavedashMontage(WavedashDirection.Right, swd_type=SWDType.Aerial)
        geometry = self.launch_geometry(-50, 50, 27.2)
        for clearance in (40, 15.2, 13.6, 5):
            self.assertIs(self.tick(montage, melee.Action.FALLING,
                character=melee.Character.SAMUS, on_ground=False,
                position_y=27.2 + clearance, stage_geometry=geometry), montage)
            self.assertIs(montage.get_montage_state(), MontageState.Waiting)
            self.assertEqual(self.controls.take_calls(), [])
        self.assertIs(self.tick(montage, melee.Action.FALLING,
            character=melee.Character.SAMUS, on_ground=False,
            position_y=27.2 + 14.4, stage_geometry=geometry), montage)
        self.assertIn(("press_button", melee.Button.BUTTON_B), self.controls.take_calls())
        self.assertIsNot(montage.get_montage_state(), MontageState.Waiting)

    def test_super_wavedash_aerial_height_predicts_first_landing_at_frame_40(self):
        # Independent trajectory with stock gravity/terminal speed: a suitable
        # height crosses the morph ECB bottom on frame 40, not frames 1..39.
        for surface_height in (0, 27.2, 52.7):
            for drift in (-0.3, 0.0, 0.3):
                with self.subTest(height=surface_height, drift=drift):
                    geometry = self.launch_geometry(-100, 100, surface_height)
                    montage = SuperWavedashMontage(WavedashDirection.Left, swd_type=SWDType.Aerial)
                    self.assertIs(self.tick(montage, melee.Action.FALLING,
                        character=melee.Character.SAMUS, on_ground=False,
                        position_y=surface_height + 14.4, speed_air_x_self=drift,
                        stage_geometry=geometry), montage)
                    self.assertIn(("press_button", melee.Button.BUTTON_B), self.controls.take_calls())
                    y, vy, x = surface_height + 14.4, 0.9, 0.0
                    for frame in range(1, 41):
                        previous_bottom = y + 2
                        vy = max(vy - 0.066, -1.4)
                        y = y + vy
                        grounded = vy < 0 and previous_bottom > surface_height >= y + 2
                        self.assertEqual(grounded, frame == 40)
                        result = self.tick(montage,
                            melee.Action.SAMUS_SPECIAL_LW_BOMB if grounded else melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
                            character=melee.Character.SAMUS, action_frame=frame, on_ground=grounded,
                            position_x=x, position_y=surface_height if grounded else y,
                            speed_air_x_self=drift, speed_y_self=vy, stage_geometry=geometry)
                        self.assertIs(result, montage)
                        self.controls.take_calls()

    def test_super_wavedash_aerial_rejects_missing_geometry_and_intercepting_surface(self):
        floor = self.launch_geometry(-50, 50, 0)
        upper = self.launch_geometry(-50, 50, 7)
        intercepted = dataclasses.replace(floor, surfaces=floor.surfaces + upper.surfaces,
            segments=floor.segments + upper.segments)
        dynamic = dataclasses.replace(floor, stage=melee.Stage.FOUNTAIN_OF_DREAMS, requested_at_frame=-1000)
        for geometry, drift, grounded in (
            (None, 0, False), (intercepted, 0, False), (dynamic, 0, False),
            (dataclasses.replace(floor, requested_at_frame=100), 0, False),
            (floor, 0, True),
        ):
            montage = SuperWavedashMontage(WavedashDirection.Right, swd_type=SWDType.Aerial)
            self.assertIs(self.tick(montage, melee.Action.STANDING if grounded else melee.Action.FALLING,
                character=melee.Character.SAMUS, on_ground=grounded,
                position_y=14.4, speed_air_x_self=drift, stage_geometry=geometry), montage)
            self.assertIs(montage.get_montage_state(), MontageState.Waiting)
            self.assertEqual(self.controls.take_calls(), [])

    def test_super_wavedash_aerial_accepts_slopes_and_junctions_on_stadium(self):
        point = melee.gamestate.StagePoint
        kind = melee.gamestate.StageSurfaceKind.SOLID_FLOOR
        segment = melee.gamestate.StageSegment
        for points in (
            ((-20, -10), (20, 10)),  # Ascending slope.
            ((-20, 10), (20, -10)),  # Descending slope.
            ((-20, -10), (0, 0), (20, -10)),  # Crest junction.
            ((-20, 10), (0, 0), (20, 10)),  # Valley junction.
            ((-20, 0), (0, 0), (20, 10)),  # Flat/slope junction.
        ):
            with self.subTest(points=points):
                segments = tuple(segment(i, point(*a), point(*b), kind)
                    for i, (a, b) in enumerate(zip(points, points[1:])))
                surface = melee.gamestate.StageSurface(kind, segments)
                geometry = melee.gamestate.StageGeometry(melee.Stage.POKEMON_STADIUM,
                    self.frame, segments, (surface,))
                montage = SuperWavedashMontage(WavedashDirection.Right, swd_type=SWDType.Aerial)
                self.assertIs(self.tick(montage, melee.Action.FALLING,
                    character=melee.Character.SAMUS, on_ground=False,
                    position_y=14.4, stage_geometry=geometry), montage)
                self.assertIsNot(montage.get_montage_state(), MontageState.Waiting)
                self.assertIn(("press_button", melee.Button.BUTTON_B), self.controls.take_calls())

    def test_super_wavedash_aerial_floor_sweep_uses_bottom_not_diamond_edges(self):
        # mpColl_80044628_Floor sweeps the bottom point with zero expansion;
        # mpLineIntersectionH rejects a vertical path outside either endpoint.
        platform_y = 27.20009994506836
        left, right = 20.0, 57.60000228881836
        platform = self.launch_geometry(left, right, platform_y)
        main = self.launch_geometry(-68.4, 68.4, 0)
        for reverse in (False, True):
            surfaces = main.surfaces + platform.surfaces
            geometry = dataclasses.replace(platform, stage=melee.Stage.BATTLEFIELD,
                segments=main.segments + platform.segments,
                surfaces=tuple(reversed(surfaces)) if reverse else surfaces)
            for x, starts in ((19.5, False), (left - 0.0001, False),
                    (left, True), (left + 0.0001, True),
                    (right - 0.0001, True), (right, True),
                    (right + 0.0001, False), (right + 0.5, False)):
                with self.subTest(reverse=reverse, x=x):
                    # Independent vertical bottom sweep against the two real
                    # floor spans: outside the platform, main-floor contact is 59.
                    y, vy = 41.10009994506836, 0.8999999761581421
                    first_contact = None
                    for frame in range(1, 60):
                        previous_bottom = y + 2
                        vy = max(vy - 0.066, -1.4)
                        y += vy
                        heights = (0, platform_y) if left <= x <= right else (0,)
                        if vy < 0 and any(previous_bottom > height >= y + 2 for height in heights):
                            first_contact = frame
                            break
                    self.assertEqual(first_contact, 40 if starts else 59)
                    montage = SuperWavedashMontage(WavedashDirection.Right, swd_type=SWDType.Aerial)
                    self.assertIs(self.tick(montage, melee.Action.FALLING,
                        character=melee.Character.SAMUS, on_ground=False,
                        position_x=x, position_y=41.10009994506836,
                        stage_geometry=geometry), montage)
                    calls = self.controls.take_calls()
                    self.assertEqual(montage.get_montage_state() is not MontageState.Waiting, starts)
                    if starts:
                        self.assertIn(("press_button", melee.Button.BUTTON_B), calls)
                    else:
                        self.assertEqual(calls, [])

    def test_super_wavedash_aerial_selects_first_contact_within_same_frame(self):
        lower = self.launch_geometry(-50, 50, 0)
        upper = self.launch_geometry(-50, 50, 0.5)
        # Both crossings occur on frame 40. Keep only the upper surface after
        # initiation: the public tick must retain that first contact, not abort.
        for surfaces in (lower.surfaces + upper.surfaces, upper.surfaces + lower.surfaces):
            geometry = dataclasses.replace(upper, surfaces=surfaces,
                segments=lower.segments + upper.segments)
            montage = SuperWavedashMontage(WavedashDirection.Right, swd_type=SWDType.Aerial)
            self.assertIs(self.tick(montage, melee.Action.FALLING,
                character=melee.Character.SAMUS, on_ground=False,
                position_y=14.4, stage_geometry=geometry), montage)
            self.assertIn(("press_button", melee.Button.BUTTON_B), self.controls.take_calls())
            self.assertIs(self.tick(montage, melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
                character=melee.Character.SAMUS, on_ground=False, action_frame=1,
                position_y=15, stage_geometry=upper), montage)
            self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_super_wavedash_aerial_steep_slopes_use_bottom_height(self):
        point = melee.gamestate.StagePoint
        kind = melee.gamestate.StageSurfaceKind.SOLID_FLOOR
        for ends in (((-10, -20), (10, 20)), ((-10, 20), (10, -20))):
            for reverse in (False, True):
                segment = melee.gamestate.StageSegment(0,
                    point(*ends[1 if reverse else 0]), point(*ends[0 if reverse else 1]), kind)
                surface = melee.gamestate.StageSurface(kind, (segment,))
                geometry = melee.gamestate.StageGeometry(melee.Stage.POKEMON_STADIUM,
                    self.frame, (segment,), (surface,))
                montage = SuperWavedashMontage(WavedashDirection.Right, swd_type=SWDType.Aerial)
                self.assertIs(self.tick(montage, melee.Action.FALLING,
                    character=melee.Character.SAMUS, on_ground=False,
                    position_y=14.4, stage_geometry=geometry), montage)
                self.assertIsNot(montage.get_montage_state(), MontageState.Waiting)
                self.assertIn(("press_button", melee.Button.BUTTON_B), self.controls.take_calls())

    def test_super_wavedash_aerial_neutral_brakes_horizontal_velocity(self):
        for velocity in (-2.0, 2.0):
            geometry = self.launch_geometry(-5, 5, 0)
            montage = SuperWavedashMontage(WavedashDirection.Right, swd_type=SWDType.Aerial)
            self.tick(montage, melee.Action.FALLING, character=melee.Character.SAMUS,
                on_ground=False, position_y=14.4, speed_air_x_self=velocity, stage_geometry=geometry)
            self.assertIsNot(montage.get_montage_state(), MontageState.Waiting)
            self.assertIn(("press_button", melee.Button.BUTTON_B), self.controls.take_calls())

    def test_super_wavedash_grounded_mode_waits_in_air(self):
        montage = SuperWavedashMontage(WavedashDirection.Right)
        self.assertIs(self.tick(montage, melee.Action.FALLING,
            character=melee.Character.SAMUS, on_ground=False, position_y=14.4), montage)
        self.assertIs(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

    def test_super_wavedash_aerial_aborts_instead_of_retrying_wrong_height(self):
        for failure in ("missed input", "early landing", "late landing", "changed geometry"):
            with self.subTest(failure=failure):
                geometry = self.launch_geometry(-50, 50, 0)
                montage = SuperWavedashMontage(WavedashDirection.Right, swd_type=SWDType.Aerial)
                self.tick(montage, melee.Action.FALLING, character=melee.Character.SAMUS,
                    on_ground=False, position_y=14.4, stage_geometry=geometry)
                self.controls.take_calls()
                result = self.tick(montage,
                    melee.Action.FALLING if failure == "missed input" else (
                        melee.Action.SAMUS_SPECIAL_LW_BOMB if failure == "early landing"
                        else melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB),
                    character=melee.Character.SAMUS, on_ground=failure == "early landing",
                    action_frame=40 if failure == "late landing" else 20,
                    stage_geometry=None if failure == "changed geometry" else geometry)
                self.assertIsInstance(result, Abort)
                self.assertTrue(all(call == ("release_all",) for call in self.controls.take_calls()))

    def prepare_platform_reversal(self, direction, *, height=27.2, offset=0.0):
        geometry = self.launch_geometry(90 + offset, 100 + offset, height)
        sign = 1 if direction is WavedashDirection.Right else -1
        x = (99.6 if sign > 0 else 90.4) + offset
        montage = SuperWavedashMontage(direction, swd_type=SWDType.PlatformLaunch)
        for action, frame, grounded in (
            (melee.Action.FALLING, 1, False),
            (melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB, 1, False),
            (melee.Action.SAMUS_SPECIAL_LW_BOMB, 12, True),
            (melee.Action.SAMUS_SPECIAL_LW_BOMB, 13, True),
            (melee.Action.SAMUS_SPECIAL_LW_BOMB, 14, True),
        ):
            self.assertIs(self.tick(montage, action, character=melee.Character.SAMUS,
                action_frame=frame, on_ground=grounded, position_x=x, position_y=height,
                stage_geometry=geometry), montage)
            calls = self.controls.take_calls()
        self.assertEqual(self.requested_stick_coordinates(calls), (0.0 if sign > 0 else 1.0, 0.5))
        return montage, geometry, x, sign

    def test_super_wavedash_platform_launch_uses_surface_not_stage_coordinates(self):
        for direction in WavedashDirection:
            for height, offset in ((27.2, 0.0), (52.7, -187.3)):
                with self.subTest(direction=direction, height=height):
                    montage, geometry, x, sign = self.prepare_platform_reversal(direction, height=height, offset=offset)
                    self.assertIs(self.tick(montage, melee.Action.SAMUS_SPECIAL_LW_BOMB,
                        character=melee.Character.SAMUS, action_frame=15, position_x=x - sign * 0.8,
                        position_y=height, speed_ground_x_self=-sign * 0.8, stage_geometry=geometry), montage)
                    self.assertEqual(self.requested_stick_coordinates(self.controls.take_calls()), (1.0 if sign > 0 else 0.0, 0.5))
                    self.assertIs(self.tick(montage, melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
                        character=melee.Character.SAMUS, action_frame=16, on_ground=False,
                        off_stage=True, position_x=x + sign * 0.6, position_y=height,
                        speed_air_x_self=sign * 1.4, stage_geometry=geometry), True)
                    self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_super_wavedash_platform_approach_reaches_edge_under_stock_physics_model(self):
        for direction in WavedashDirection:
            with self.subTest(direction=direction):
                geometry = self.launch_geometry()
                montage = SuperWavedashMontage(direction, swd_type=SWDType.PlatformLaunch)
                self.tick(montage, melee.Action.STANDING, character=melee.Character.SAMUS, stage_geometry=geometry)
                self.controls.take_calls()
                x, velocity, grounded = 95.0, 3.0, True
                for frame in range(10, 40):
                    result = self.tick(montage,
                        melee.Action.SAMUS_SPECIAL_LW_BOMB if grounded else melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
                        character=melee.Character.SAMUS, action_frame=frame, on_ground=grounded,
                        position_x=x, position_y=27.2, speed_ground_x_self=velocity if grounded else 0,
                        speed_air_x_self=velocity if not grounded else 0, stage_geometry=geometry)
                    calls = self.controls.take_calls()
                    if result is True:
                        break
                    self.assertIs(result, montage)
                    requests = [call for call in calls if call[0] == "tilt_stick"]
                    stick = 0.0
                    if requests:
                        coordinates = self.requested_stick_coordinates(calls)
                        stick = 2 * coordinates[0] - 1
                    # Independent scalar model of CalcGroundAccel_AccelToVel:
                    # same-direction acceleration clamps; reversal does not.
                    acceleration, target = stick * 2.2, stick * 0.8
                    if stick == 0:
                        velocity = 0.0
                    elif velocity * acceleration >= 0:
                        velocity = min(velocity + acceleration, target) if stick > 0 else max(velocity + acceleration, target)
                    else:
                        velocity += acceleration
                    x += velocity
                    grounded = 90 <= x <= 100
                else:
                    self.fail("platform launch did not finish within the morph window")
                self.assertFalse(grounded)
                self.assertGreater(velocity if direction is WavedashDirection.Right else -velocity, 0.8)

    def test_super_wavedash_platform_launch_rejects_ordinary_air_drift(self):
        montage, geometry, x, sign = self.prepare_platform_reversal(WavedashDirection.Right)
        self.tick(montage, melee.Action.SAMUS_SPECIAL_LW_BOMB, character=melee.Character.SAMUS,
            action_frame=15, position_x=x - 0.8, position_y=27.2,
            speed_ground_x_self=-0.8, stage_geometry=geometry)
        self.controls.take_calls()
        result = self.tick(montage, melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
            character=melee.Character.SAMUS, action_frame=16, on_ground=False,
            position_x=100.1, position_y=27.2, speed_air_x_self=0.7, stage_geometry=geometry)
        self.assertIsInstance(result, Abort)
        self.assertIn("airborne", result.reason)

    def test_super_wavedash_platform_launch_rejects_unsupported_geometry(self):
        for failure in ("solid", "slope", "height mismatch", "stale", "future"):
            with self.subTest(failure=failure):
                self.frame = 0
                geometry = self.launch_geometry()
                if failure == "solid":
                    kind = melee.gamestate.StageSurfaceKind.SOLID_FLOOR
                    segments = tuple(dataclasses.replace(segment, kind=kind) for segment in geometry.segments)
                    geometry = dataclasses.replace(geometry, segments=segments,
                        surfaces=(melee.gamestate.StageSurface(kind, segments),))
                elif failure == "slope":
                    segment = melee.gamestate.StageSegment(1,
                        melee.gamestate.StagePoint(90, 26), melee.gamestate.StagePoint(100, 28),
                        melee.gamestate.StageSurfaceKind.SEMISOLID)
                    geometry = dataclasses.replace(geometry, segments=(segment,),
                        surfaces=(melee.gamestate.StageSurface(segment.kind, (segment,)),))
                elif failure == "stale":
                    geometry = dataclasses.replace(geometry, stage=melee.Stage.FOUNTAIN_OF_DREAMS,
                        requested_at_frame=-31)
                elif failure == "future":
                    geometry = dataclasses.replace(geometry, requested_at_frame=100)
                montage = SuperWavedashMontage(WavedashDirection.Right, swd_type=SWDType.PlatformLaunch)
                initial_geometry = dataclasses.replace(geometry, requested_at_frame=0)
                self.assertIs(self.tick(montage, melee.Action.STANDING,
                    character=melee.Character.SAMUS, stage_geometry=initial_geometry), montage)
                self.controls.take_calls()
                result = self.tick(montage, melee.Action.SAMUS_SPECIAL_LW_BOMB,
                    character=melee.Character.SAMUS, action_frame=12, position_x=95,
                    position_y=28.2 if failure == "height mismatch" else 27.2,
                    stage_geometry=geometry)
                self.assertIsInstance(result, Abort)
                self.assertTrue(all(call == ("release_all",) for call in self.controls.take_calls()))

    def test_super_wavedash_platform_launch_rejects_missed_input_or_changed_platform(self):
        for failure in ("skipped animation", "skipped game frame", "moving platform", "no geometry", "wrong velocity"):
            with self.subTest(failure=failure):
                montage, geometry, x, sign = self.prepare_platform_reversal(WavedashDirection.Right)
                if failure == "skipped game frame":
                    self.frame += 1
                result = self.tick(montage, melee.Action.SAMUS_SPECIAL_LW_BOMB,
                    character=melee.Character.SAMUS,
                    action_frame=16 if failure == "skipped animation" else 15,
                    position_x=x - 0.8, position_y=27.2,
                    speed_ground_x_self=0 if failure == "wrong velocity" else -0.8,
                    stage_geometry=None if failure == "no geometry" else (
                        self.launch_geometry(height=28) if failure == "moving platform" else geometry))
                self.assertIsInstance(result, Abort)
                self.assertTrue(all(call == ("release_all",) for call in self.controls.take_calls()))

    def test_super_wavedash_platform_launch_does_not_accept_grounded_burst_as_success(self):
        montage, geometry, x, sign = self.prepare_platform_reversal(WavedashDirection.Right)
        self.tick(montage, melee.Action.SAMUS_SPECIAL_LW_BOMB, character=melee.Character.SAMUS,
            action_frame=15, position_x=x - 0.8, position_y=27.2,
            speed_ground_x_self=-0.8, stage_geometry=geometry)
        self.controls.take_calls()
        result = self.tick(montage, melee.Action.SAMUS_SPECIAL_LW_BOMB,
            character=melee.Character.SAMUS, action_frame=16, position_x=99.9,
            position_y=27.2, speed_ground_x_self=1.4, stage_geometry=geometry)
        self.assertIsInstance(result, Abort)
        self.assertIn("airborne", result.reason)
        self.assertTrue(all(call == ("release_all",) for call in self.controls.take_calls()))

    def test_super_wavedash_rejects_falling_route_at_frame_40_and_neutralizes(self):
        montage = SuperWavedashMontage(WavedashDirection.Right)
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.SAMUS),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
                character=melee.Character.SAMUS,
                action_frame=20,
                on_ground=False,
            ),
            montage,
        )
        self.controls.take_calls()

        result = self.tick(
            montage,
            melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
            character=melee.Character.SAMUS,
            action_frame=40,
            on_ground=False,
        )

        self.assertIsInstance(result, Abort)
        self.assertIn("grounded bomb", result.reason)
        self.assertEqual(self.controls.take_calls(), [("release_all",), ("release_all",)])

    def test_super_wavedash_rejects_missed_frame_40_and_neutralizes(self):
        montage = SuperWavedashMontage(WavedashDirection.Right)
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.SAMUS),
            montage,
        )
        self.controls.take_calls()

        result = self.tick(
            montage,
            melee.Action.SAMUS_SPECIAL_LW_BOMB,
            character=melee.Character.SAMUS,
            action_frame=41,
        )

        self.assertIsInstance(result, Abort)
        self.assertIn("opposite-direction window", result.reason)
        self.assertEqual(self.controls.take_calls(), [("release_all",), ("release_all",)])

    def test_super_wavedash_rejects_airborne_frame_41_and_neutralizes(self):
        montage = SuperWavedashMontage(WavedashDirection.Right)
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.SAMUS),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.SAMUS_SPECIAL_LW_BOMB,
                character=melee.Character.SAMUS,
                action_frame=40,
                on_ground=True,
            ),
            montage,
        )
        self.controls.take_calls()

        result = self.tick(
            montage,
            melee.Action.SAMUS_SPECIAL_AIR_LW_BOMB,
            character=melee.Character.SAMUS,
            action_frame=41,
            on_ground=False,
        )

        self.assertIsInstance(result, Abort)
        self.assertIn("grounded bomb", result.reason)
        self.assertEqual(self.controls.take_calls(), [("release_all",), ("release_all",)])

    def test_double_jump_cancel_performs_every_aerial_for_supported_characters(self):
        aerial_actions = {
            AttackType.NAIR: melee.Action.NAIR,
            AttackType.FAIR: melee.Action.FAIR,
            AttackType.BAIR: melee.Action.BAIR,
            AttackType.UAIR: melee.Action.UAIR,
            AttackType.DAIR: melee.Action.DAIR,
        }
        characters = (
            melee.Character.YOSHI,
            melee.Character.NESS,
            melee.Character.PEACH,
            melee.Character.MEWTWO,
        )

        for character in characters:
            for attack_type, action in aerial_actions.items():
                with self.subTest(character=character, attack_type=attack_type):
                    montage = DoubleJumpCancelMontage(attack_type)
                    self.assertIs(
                        self.tick(montage, melee.Action.STANDING, character=character),
                        montage,
                    )
                    self.assertEqual(
                        self.controls.take_calls(),
                        [("release_all",), ("press_button", melee.Button.BUTTON_Y)],
                    )
                    self.assertIs(
                        self.tick(montage, melee.Action.KNEE_BEND, character=character),
                        montage,
                    )
                    self.assertEqual(self.controls.take_calls(), [("release_all",)])
                    self.assertIs(
                        self.tick(
                            montage,
                            melee.Action.JUMPING_FORWARD,
                            character=character,
                            on_ground=False,
                        ),
                        montage,
                    )
                    self.assertEqual(
                        self.controls.take_calls(),
                        [("release_all",), ("press_button", melee.Button.BUTTON_Y)],
                    )

                    hold = self.commit_hold(attack_type, action, character=character)
                    self.controls.attack_result = hold
                    self.assertIs(
                        self.tick(
                            montage,
                            melee.Action.JUMPING_ARIAL_FORWARD,
                            character=character,
                            on_ground=False,
                            jumps_left=0,
                        ),
                        montage,
                    )
                    self.assertEqual(
                        self.controls.take_calls(),
                        [("release_all",), ("attack", attack_type, None)],
                    )

                    frame_data = AttackFrameData(
                        character=character,
                        action=action,
                        frame_data=self.frame_data,
                    )
                    self.controls.attack_result = frame_data
                    self.assertIs(
                        self.tick(
                            montage,
                            action,
                            character=character,
                            on_ground=False,
                            jumps_left=0,
                        ),
                        True,
                    )
                    self.assertEqual(
                        self.controls.take_calls(),
                        [("release_all",)],
                    )

    def test_double_jump_cancel_airborne_start_resets_jump_before_fresh_edge(self):
        montage = DoubleJumpCancelMontage(
            AttackType.FAIR,
            jump_button=melee.Button.BUTTON_X,
        )

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FALLING,
                character=melee.Character.NESS,
                on_ground=False,
                jumps_left=1,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FALLING,
                character=melee.Character.NESS,
                on_ground=False,
                jumps_left=1,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_X)],
        )

    def test_double_jump_cancel_can_begin_during_existing_jump_squat(self):
        montage = DoubleJumpCancelMontage(AttackType.NAIR)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.KNEE_BEND,
                character=melee.Character.YOSHI,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_BACKWARD,
                character=melee.Character.YOSHI,
                on_ground=False,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_Y)],
        )

    def test_double_jump_cancel_aborts_when_aerial_input_is_rejected(self):
        montage = DoubleJumpCancelMontage(AttackType.DAIR)
        for _ in range(2):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.FALLING,
                    character=melee.Character.MEWTWO,
                    on_ground=False,
                    jumps_left=1,
                ),
                montage,
            )
            self.controls.take_calls()
        self.controls.attack_result = None

        result = self.tick(
            montage,
            melee.Action.JUMPING_ARIAL_BACKWARD,
            character=melee.Character.MEWTWO,
            on_ground=False,
            jumps_left=0,
        )

        self.assertIsInstance(result, Abort)
        self.assertIn("aerial attack could not start", result.reason)

    def test_double_jump_cancel_does_not_reissue_aerial_input_after_landing(self):
        montage = DoubleJumpCancelMontage(AttackType.FAIR)
        for _ in range(2):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.FALLING,
                    character=melee.Character.NESS,
                    on_ground=False,
                    jumps_left=1,
                ),
                montage,
            )
            self.controls.take_calls()
        hold = self.commit_hold(
            AttackType.FAIR,
            melee.Action.FAIR,
            character=melee.Character.NESS,
        )
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_ARIAL_FORWARD,
                character=melee.Character.NESS,
                on_ground=False,
                jumps_left=0,
            ),
            montage,
        )
        self.controls.take_calls()

        result = self.tick(
            montage,
            melee.Action.STANDING,
            character=melee.Character.NESS,
            on_ground=True,
            jumps_left=0,
        )

        self.assertIsInstance(result, Abort)
        self.assertIn("landed before", result.reason)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_double_jump_cancel_reapplies_noncharging_hold_until_aerial_is_observed(self):
        montage = DoubleJumpCancelMontage(AttackType.BAIR)
        for _ in range(2):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.FALLING,
                    character=melee.Character.MEWTWO,
                    on_ground=False,
                    jumps_left=1,
                ),
                montage,
            )
            self.controls.take_calls()
        hold = self.commit_hold(
            AttackType.BAIR,
            melee.Action.BAIR,
            character=melee.Character.MEWTWO,
        )
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_ARIAL_BACKWARD,
                character=melee.Character.MEWTWO,
                on_ground=False,
                jumps_left=0,
            ),
            montage,
        )
        self.controls.take_calls()

        replacement_hold = self.commit_hold(
            AttackType.BAIR,
            melee.Action.BAIR,
            character=melee.Character.MEWTWO,
        )
        self.controls.attack_result = replacement_hold
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_ARIAL_BACKWARD,
                character=melee.Character.MEWTWO,
                action_frame=2,
                on_ground=False,
                jumps_left=0,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("attack", AttackType.BAIR, hold)],
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.BAIR,
                character=melee.Character.MEWTWO,
                on_ground=False,
                jumps_left=0,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_double_jump_cancel_honors_attack_delay(self):
        montage = DoubleJumpCancelMontage(
            AttackType.UAIR,
            attack_delay_frames=2,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_FORWARD,
                character=melee.Character.PEACH,
                on_ground=False,
                jumps_left=1,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_FORWARD,
                character=melee.Character.PEACH,
                on_ground=False,
                jumps_left=1,
            ),
            montage,
        )
        self.controls.take_calls()

        for action_frame in (1, 2):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.JUMPING_ARIAL_FORWARD,
                    character=melee.Character.PEACH,
                    action_frame=action_frame,
                    on_ground=False,
                    jumps_left=0,
                ),
                montage,
            )
            self.assertEqual(self.controls.take_calls(), [("release_all",)])

        self.controls.attack_result = self.commit_hold(
            AttackType.UAIR,
            melee.Action.UAIR,
            character=melee.Character.PEACH,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_ARIAL_FORWARD,
                character=melee.Character.PEACH,
                action_frame=3,
                on_ground=False,
                jumps_left=0,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("attack", AttackType.UAIR, None)],
        )

    def test_double_jump_cancel_validates_configuration(self):
        for attack_type in (AttackType.JAB, AttackType.UP_B, AttackType.GRAB):
            with self.subTest(attack_type=attack_type), self.assertRaisesRegex(ValueError, "aerial attack"):
                DoubleJumpCancelMontage(attack_type)
        with self.assertRaisesRegex(ValueError, "greater than or equal to zero"):
            DoubleJumpCancelMontage(AttackType.FAIR, attack_delay_frames=-1)
        for frame_limit, attack_delay_frames, minimum in (
            (8, 0, 9),
            (24, 16, 25),
        ):
            with (
                self.subTest(
                    frame_limit=frame_limit,
                    attack_delay_frames=attack_delay_frames,
                ),
                self.assertRaisesRegex(ValueError, f"at least {minimum}"),
            ):
                DoubleJumpCancelMontage(
                    AttackType.FAIR,
                    frame_limit=frame_limit,
                    attack_delay_frames=attack_delay_frames,
                )
        DoubleJumpCancelMontage(
            AttackType.FAIR,
            frame_limit=24,
            attack_delay_frames=15,
        )
        with self.assertRaisesRegex(ValueError, "jump_button"):
            DoubleJumpCancelMontage(
                AttackType.FAIR,
                jump_button=melee.Button.BUTTON_A,
            )

    def test_double_jump_cancel_completes_at_exact_grounded_frame_budget(self):
        montage = DoubleJumpCancelMontage(
            AttackType.FAIR,
            frame_limit=24,
            attack_delay_frames=15,
        )
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.PEACH),
            montage,
        )
        for action_frame in range(1, 6):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.KNEE_BEND,
                    character=melee.Character.PEACH,
                    action_frame=action_frame,
                ),
                montage,
            )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_FORWARD,
                character=melee.Character.PEACH,
                on_ground=False,
            ),
            montage,
        )
        for action_frame in range(1, 16):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.JUMPING_ARIAL_FORWARD,
                    character=melee.Character.PEACH,
                    action_frame=action_frame,
                    on_ground=False,
                    jumps_left=0,
                ),
                montage,
            )
        self.controls.attack_result = self.commit_hold(
            AttackType.FAIR,
            melee.Action.FAIR,
            character=melee.Character.PEACH,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_ARIAL_FORWARD,
                character=melee.Character.PEACH,
                action_frame=16,
                on_ground=False,
                jumps_left=0,
            ),
            montage,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FAIR,
                character=melee.Character.PEACH,
                on_ground=False,
                jumps_left=0,
            ),
            True,
        )

    def test_double_jump_cancel_rejects_unsupported_character_and_spent_jump(self):
        for character, jumps_left in (
            (melee.Character.FOX, 1),
            (melee.Character.YOSHI, 0),
        ):
            with self.subTest(character=character, jumps_left=jumps_left):
                montage = DoubleJumpCancelMontage(AttackType.FAIR)

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.FALLING,
                        character=character,
                        on_ground=False,
                        jumps_left=jumps_left,
                    ),
                    montage,
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
                self.assertEqual(self.controls.take_calls(), [])

    def test_smash_attack_montage_names_absolute_direction(self):
        names = {
            StickReferenceAxis.UP: "Up Smash",
            StickReferenceAxis.DOWN: "Down Smash",
            StickReferenceAxis.LEFT: "Left Smash",
            StickReferenceAxis.RIGHT: "Right Smash",
        }

        for axis, name in names.items():
            with self.subTest(axis=axis):
                self.assertEqual(SmashAttackMontage(axis).get_name(), name)

    def test_platform_drop_fast_fall_resets_down_before_second_press(self):
        montage = PlatformDropFastFallMontage()
        geometry, _ = StageGeometryTests._geometry()

        for action in (melee.Action.STANDING, melee.Action.CROUCHING):
            self.assertIs(
                self.tick(
                    montage,
                    action,
                    stage_geometry=geometry,
                    position_y=6.0,
                ),
                montage,
            )
            self.assertEqual(
                self.controls.take_calls(),
                [("release_all",), ("platform_drop",)],
            )

        self.assertIs(
            self.tick(
                montage,
                melee.Action.PLATFORM_DROP,
                stage_geometry=geometry,
                on_ground=False,
                position_y=5.5,
                speed_y_self=-0.1,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

        self.assertIs(
            self.tick(
                montage,
                melee.Action.PLATFORM_DROP,
                stage_geometry=geometry,
                on_ground=False,
                position_y=5.0,
                speed_y_self=-0.2,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.DOWN,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FALLING,
                stage_geometry=geometry,
                on_ground=False,
                position_y=4.0,
                speed_y_self=-0.5,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.DOWN,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FALLING,
                stage_geometry=geometry,
                on_ground=False,
                position_y=3.0,
                speed_y_self=-3.4,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_platform_drop_fast_fall_rejects_falling_without_platform_drop(self):
        montage = PlatformDropFastFallMontage()
        geometry, _ = StageGeometryTests._geometry()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                stage_geometry=geometry,
                position_y=6.0,
            ),
            montage,
        )
        self.controls.take_calls()

        result = self.tick(
            montage,
            melee.Action.FALLING,
            stage_geometry=geometry,
            on_ground=False,
            position_y=5.0,
        )

        self.assertIsInstance(result, Abort)
        self.assertIn("without dropping through", result.reason)

    def requested_stick_coordinates(
        self,
        calls,
        *,
        stick=melee.Button.BUTTON_MAIN,
    ):
        requests = [call for call in calls if call[0] == "tilt_stick" and call[4] is stick]
        self.assertTrue(requests)
        _, axis, angle, magnitude, _ = requests[-1]
        return stick_coordinates(axis, angle, magnitude=magnitude)

    def tick(
        self,
        montage,
        action,
        *,
        character=melee.Character.FOX,
        action_frame=1,
        on_ground=True,
        off_stage=False,
        jumps_left=2,
        position_x=0.0,
        position_y=0.0,
        ecb_bottom_y=0.0,
        speed_y_self=0.0,
        speed_ground_x_self=0.0,
        speed_air_x_self=0.0,
        main_stick_x=0.5,
        hitlag_left=0,
        hitstun_frames_left=0,
        is_powershield=False,
        is_defender_in_hitlag=False,
        stock=4,
        facing=True,
        neutral_b_charge=None,
        stage_geometry=None,
    ):
        game_state = melee.GameState(frame=self.frame, stage_geometry=stage_geometry)
        if stage_geometry is not None:
            game_state.stage = stage_geometry.stage
        player = melee.PlayerState(
            character=character,
            action=action,
            action_frame=action_frame,
            on_ground=on_ground,
            off_stage=off_stage,
            jumps_left=jumps_left,
            speed_y_self=speed_y_self,
            speed_ground_x_self=speed_ground_x_self,
            speed_air_x_self=speed_air_x_self,
            hitlag_left=hitlag_left,
            hitstun_frames_left=hitstun_frames_left,
            is_powershield=is_powershield,
            is_defender_in_hitlag=is_defender_in_hitlag,
            stock=stock,
            facing=facing,
            neutral_b_charge=neutral_b_charge,
        )
        player.position.x = position_x
        player.position.y = position_y
        player.ecb.bottom.y = ecb_bottom_y
        player.controller_state.main_stick = (main_stick_x, 0.5)
        opponent = melee.PlayerState(
            character=melee.Character.MARTH,
            action=melee.Action.STANDING,
        )
        game_state.players = {1: player, 2: opponent}
        player_state = CharacterState(
            game_state,
            1,
            frame_data=self.frame_data,
        )
        opponent_state = CharacterState(
            game_state,
            2,
            frame_data=self.frame_data,
        )
        self.game_state = game_state
        self.player_state = player_state
        self.opponent_state = opponent_state
        self.frame += 1
        return montage.tick(
            self.controls,
            player_state,
            opponent_state,
            game_state,
        )

    def smash_hold(
        self,
        attack_type,
        action,
        *,
        character=melee.Character.FOX,
    ):
        return Hold(
            attack_type=attack_type,
            character=character,
            action=action,
            frame_data=self.frame_data,
            max_hold_frames=60,
            started_frame=self.frame,
            stick_x=0.5,
            stick_y=0.5,
            port=1,
            charging=True,
        )

    def commit_hold(
        self,
        attack_type,
        action,
        *,
        character=melee.Character.FOX,
    ):
        return Hold(
            attack_type=attack_type,
            character=character,
            action=action,
            frame_data=self.frame_data,
            max_hold_frames=0,
            started_frame=self.frame,
            stick_x=0.5,
            stick_y=0.5,
            port=1,
            charging=False,
        )

    def bow_hold(self, *, character=melee.Character.LINK):
        return Hold(
            attack_type=AttackType.NEUTRAL_B,
            character=character,
            action=melee.Action.LINK_SPECIAL_N_START,
            frame_data=self.frame_data,
            max_hold_frames=120,
            started_frame=self.frame,
            stick_x=0.5,
            stick_y=0.5,
            port=1,
            charging=True,
        )

    def sword_dance_input_calls(self, direction):
        return [
            ("release_all",),
            (
                "tilt_stick",
                direction,
                0.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            ("press_button", melee.Button.BUTTON_B),
        ]

    def start_sword_dance(
        self,
        montage,
        *,
        direction=StickReferenceAxis.RIGHT,
        character=melee.Character.MARTH,
        on_ground=True,
    ):
        initial_action = melee.Action.STANDING if on_ground else melee.Action.FALLING
        first_action = melee.Action(349) if on_ground else melee.Action(358)
        self.assertIs(
            self.tick(
                montage,
                initial_action,
                character=character,
                on_ground=on_ground,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            self.sword_dance_input_calls(direction),
        )
        self.assertIs(
            self.tick(
                montage,
                first_action,
                character=character,
                on_ground=on_ground,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def add_sword_dance_segment_on_pre_tick(self, montage, direction, observed_windows):
        def add_segment(controls, player_state, opponent_state, state):
            del controls, player_state, opponent_state, state
            observed_windows.append(montage.can_add_segment(direction))
            montage.add_segment(direction)
            return PreTickResult.CONTINUE

        montage.add_pre_tick_listener(add_segment)

    def start_link_forward_smash(
        self,
        montage,
        *,
        direction=StickReferenceAxis.RIGHT,
        character=melee.Character.LINK,
    ):
        attack_type = AttackType.RSMASH if direction is StickReferenceAxis.RIGHT else AttackType.LSMASH
        hold = self.smash_hold(
            attack_type,
            melee.Action.FSMASH_MID,
            character=character,
        )
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=character),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("attack", attack_type, None)],
        )

        self.controls.release_result = AttackFrameData(
            character=character,
            action=melee.Action.FSMASH_MID,
            frame_data=self.frame_data,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=character,
                action_frame=1,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release", hold)])

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=character,
                action_frame=2,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        return hold

    def test_smash_attack_maps_every_axis_and_zero_is_minimum_charge(self):
        cases = (
            (StickReferenceAxis.UP, AttackType.USMASH, melee.Action.UPSMASH),
            (StickReferenceAxis.DOWN, AttackType.DSMASH, melee.Action.DOWNSMASH),
            (StickReferenceAxis.LEFT, AttackType.LSMASH, melee.Action.FSMASH_MID),
            (StickReferenceAxis.RIGHT, AttackType.RSMASH, melee.Action.FSMASH_MID),
        )
        for axis, attack_type, action in cases:
            with self.subTest(axis=axis):
                montage = SmashAttackMontage(axis, max_charge_frames=0)
                hold = self.smash_hold(attack_type, action)
                self.controls.attack_result = hold

                self.assertIsNone(montage.get_framedata())
                self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
                self.assertEqual(
                    self.controls.take_calls(),
                    [("attack", attack_type, None)],
                )
                frame_data = montage.get_framedata()
                self.assertIsNotNone(frame_data)
                self.assertEqual(frame_data.character, melee.Character.FOX)
                self.assertEqual(frame_data.action, action)
                self.assertIs(frame_data.frame_data, self.frame_data)

                released = AttackFrameData(
                    character=melee.Character.FOX,
                    action=action,
                    frame_data=self.frame_data,
                )
                self.controls.release_result = released
                self.assertIs(self.tick(montage, action), montage)
                self.assertEqual(
                    self.controls.take_calls(),
                    [("release", hold)],
                )
                self.assertIs(montage.get_framedata(), released)
                self.assertIs(
                    self.tick(montage, action),
                    True,
                )
                self.assertEqual(self.controls.take_calls(), [])
                self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_smash_attack_honors_charge_cap_and_early_release(self):
        montage = SmashAttackMontage(
            StickReferenceAxis.RIGHT,
            max_charge_frames=2,
        )
        hold = self.smash_hold(AttackType.RSMASH, melee.Action.FSMASH_MID)
        self.controls.attack_result = hold
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.assertEqual(
            self.controls.take_calls(),
            [("attack", AttackType.RSMASH, hold)],
        )

        observed = AttackFrameData(
            character=melee.Character.FOX,
            action=melee.Action.FSMASH_MID,
            frame_data=self.frame_data,
        )
        self.controls.attack_result = observed
        self.assertIs(
            self.tick(montage, melee.Action.FSMASH_MID, action_frame=1),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("attack", AttackType.RSMASH, hold),
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.RIGHT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
                ("press_button", melee.Button.BUTTON_A),
            ],
        )

        self.assertEqual(montage.current_power(), 1.0)
        self.controls.release_result = observed
        self.assertIs(
            self.tick(montage, melee.Action.FSMASH_MID, action_frame=1),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("attack", AttackType.RSMASH, hold), ("release", hold)],
        )
        self.assertAlmostEqual(montage.current_power(), 1.0 + (2 / 60) * 0.3671)

        early = SmashAttackMontage(StickReferenceAxis.LEFT)
        self.assertIs(early.release_charge(), early)
        early_hold = self.smash_hold(AttackType.LSMASH, melee.Action.FSMASH_MID)
        self.controls.attack_result = early_hold
        self.assertIs(self.tick(early, melee.Action.STANDING), early)
        self.controls.take_calls()
        self.controls.release_result = observed
        self.assertIs(self.tick(early, melee.Action.FSMASH_MID), early)
        self.assertEqual(self.controls.take_calls(), [("release", early_hold)])

    def test_smash_attack_current_power_spans_damage_multiplier(self):
        montage = SmashAttackMontage(
            StickReferenceAxis.UP,
            max_charge_frames=60,
        )
        self.assertEqual(montage.current_power(), 1.0)
        hold = self.smash_hold(AttackType.USMASH, melee.Action.UPSMASH)
        self.controls.attack_result = hold
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.assertEqual(montage.current_power(), 1.0)
        self.controls.take_calls()

        observed = AttackFrameData(
            character=melee.Character.FOX,
            action=melee.Action.UPSMASH,
            frame_data=self.frame_data,
        )
        self.controls.attack_result = observed
        self.controls.release_result = observed
        for startup_frame in range(1, 8):
            self.assertIs(
                self.tick(montage, melee.Action.UPSMASH, action_frame=startup_frame),
                montage,
            )
            self.assertEqual(montage.current_power(), 1.0)
            self.controls.take_calls()

        for charge_frame in range(1, 59):
            self.assertIs(
                self.tick(montage, melee.Action.UPSMASH, action_frame=7),
                montage,
            )
            self.assertAlmostEqual(
                montage.current_power(),
                1.0 + (charge_frame / 60) * 0.3671,
            )
            self.controls.take_calls()

        self.assertIs(
            self.tick(montage, melee.Action.UPSMASH, action_frame=7),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("attack", AttackType.USMASH, hold), ("release", hold)],
        )

        self.assertEqual(montage.get_montage_state(), MontageState.Active)
        self.assertAlmostEqual(montage.current_power(), 1.3671)

    def test_manual_smash_release_freezes_projected_engine_power(self):
        montage = SmashAttackMontage(StickReferenceAxis.UP, max_charge_frames=60)
        hold = self.smash_hold(AttackType.USMASH, melee.Action.UPSMASH)
        observed = AttackFrameData(
            character=melee.Character.FOX,
            action=melee.Action.UPSMASH,
            frame_data=self.frame_data,
        )
        self.controls.attack_result = hold
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()
        self.controls.attack_result = observed

        self.assertIs(self.tick(montage, melee.Action.UPSMASH, action_frame=7), montage)
        self.controls.take_calls()
        self.assertIs(self.tick(montage, melee.Action.UPSMASH, action_frame=7), montage)
        self.controls.take_calls()
        self.assertAlmostEqual(montage.current_power(), 1.0 + (1 / 60) * 0.3671)

        montage.release_charge()
        self.controls.release_result = observed
        self.assertIs(self.tick(montage, melee.Action.UPSMASH, action_frame=7), montage)
        self.assertEqual(self.controls.take_calls(), [("release", hold)])
        self.assertAlmostEqual(montage.current_power(), 1.0 + (3 / 60) * 0.3671)

        self.assertIs(self.tick(montage, melee.Action.UPSMASH, action_frame=8), True)
        self.assertAlmostEqual(montage.current_power(), 1.0 + (3 / 60) * 0.3671)

    def test_smash_attack_queues_release_before_sixtieth_engine_charge_tick(self):
        montage = SmashAttackMontage(
            StickReferenceAxis.UP,
            max_charge_frames=60,
        )
        hold = self.smash_hold(AttackType.USMASH, melee.Action.UPSMASH)
        self.controls.attack_result = hold
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()

        observed = AttackFrameData(
            character=melee.Character.FOX,
            action=melee.Action.UPSMASH,
            frame_data=self.frame_data,
        )
        self.controls.attack_result = observed
        self.controls.release_result = observed
        self.assertIs(
            self.tick(montage, melee.Action.UPSMASH, action_frame=7),
            montage,
        )
        self.controls.take_calls()
        for _ in range(58):
            self.assertIs(
                self.tick(montage, melee.Action.UPSMASH, action_frame=7),
                montage,
            )
            self.assertEqual(
                self.controls.take_calls(),
                [
                    ("attack", AttackType.USMASH, hold),
                    ("release_all",),
                    (
                        "tilt_stick",
                        StickReferenceAxis.UP,
                        0.0,
                        1.0,
                        melee.Button.BUTTON_MAIN,
                    ),
                    ("press_button", melee.Button.BUTTON_A),
                ],
            )

        self.assertIs(
            self.tick(montage, melee.Action.UPSMASH, action_frame=7),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("attack", AttackType.USMASH, hold), ("release", hold)],
        )

    def test_smash_attack_accepts_automatic_full_charge_release(self):
        montage = SmashAttackMontage(StickReferenceAxis.UP)
        hold = self.smash_hold(AttackType.USMASH, melee.Action.UPSMASH)
        observed = AttackFrameData(
            character=melee.Character.FOX,
            action=melee.Action.UPSMASH,
            frame_data=self.frame_data,
        )
        self.controls.attack_result = hold
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()
        self.controls.attack_result = observed
        self.assertIs(
            self.tick(montage, melee.Action.UPSMASH, action_frame=7),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(montage, melee.Action.UPSMASH, action_frame=7),
            montage,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.UPSMASH,
                action_frame=8,
                hitlag_left=2,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertAlmostEqual(montage.current_power(), 1.3671)

    def test_smash_attack_detects_automatic_release_before_real_controls_reject_hitlag(self):
        montage = SmashAttackMontage(StickReferenceAxis.UP)
        controller = RecordingSimpleController()

        def tick(action, action_frame=1, hitlag_left=0):
            game_state = melee.GameState(frame=self.frame)
            game_state.players = {
                1: melee.PlayerState(
                    character=melee.Character.FOX,
                    action=action,
                    action_frame=action_frame,
                    hitlag_left=hitlag_left,
                ),
                2: melee.PlayerState(
                    character=melee.Character.MARTH,
                    action=melee.Action.STANDING,
                ),
            }
            controls = SimpleControls(
                game_state,
                1,
                controller,
                frame_data=self.frame_data,
            )
            player_state = CharacterState(game_state, 1, frame_data=self.frame_data)
            opponent_state = CharacterState(game_state, 2, frame_data=self.frame_data)
            self.frame += 1
            return montage.tick(controls, player_state, opponent_state, game_state)

        self.assertIs(tick(melee.Action.STANDING), montage)
        self.assertIs(tick(melee.Action.UPSMASH, action_frame=7), montage)
        self.assertIs(tick(melee.Action.UPSMASH, action_frame=7), montage)
        self.assertIs(
            tick(melee.Action.UPSMASH, action_frame=8, hitlag_left=2),
            True,
        )
        self.assertEqual(controller.buttons, set())
        self.assertEqual(controller.main_stick, (0.5, 0.5))

    def test_smash_attack_accepts_character_owned_release_states(self):
        cases = (
            (melee.Character.NESS, StickReferenceAxis.UP, AttackType.USMASH, 344),
            (melee.Character.NESS, StickReferenceAxis.DOWN, AttackType.DSMASH, 347),
            (melee.Character.PEACH, StickReferenceAxis.RIGHT, AttackType.RSMASH, 350),
            (melee.Character.GAMEANDWATCH, StickReferenceAxis.LEFT, AttackType.LSMASH, 346),
        )
        for character, axis, attack_type, action_id in cases:
            with self.subTest(character=character, axis=axis):
                self.setUp()
                montage = SmashAttackMontage(axis, max_charge_frames=0)
                hold = self.smash_hold(
                    attack_type,
                    melee.Action.FSMASH_MID,
                    character=character,
                )
                self.controls.attack_result = hold
                self.assertIs(
                    self.tick(montage, melee.Action.STANDING, character=character),
                    montage,
                )
                self.controls.take_calls()
                self.controls.release_result = AttackFrameData(
                    character=character,
                    action=melee.Action.FSMASH_MID,
                    frame_data=self.frame_data,
                )
                action = melee.Action(action_id)
                self.assertIs(self.tick(montage, action, character=character), montage)
                self.controls.take_calls()
                self.assertIs(self.tick(montage, action, character=character), True)

    def test_ness_explicit_smash_charge_state_counts_only_active_ticks(self):
        montage = SmashAttackMontage(StickReferenceAxis.UP, max_charge_frames=2)
        hold = self.smash_hold(
            AttackType.USMASH,
            melee.Action(342),
            character=melee.Character.NESS,
        )
        startup = AttackFrameData(
            character=melee.Character.NESS,
            action=melee.Action(342),
            frame_data=self.frame_data,
        )
        observed = AttackFrameData(
            character=melee.Character.NESS,
            action=melee.Action(343),
            frame_data=self.frame_data,
        )
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.NESS),
            montage,
        )
        self.controls.take_calls()
        self.controls.attack_result = startup
        self.assertIs(
            self.tick(montage, melee.Action(342), character=melee.Character.NESS),
            montage,
        )
        self.controls.take_calls()
        self.controls.attack_result = observed
        self.assertIs(
            self.tick(
                montage,
                melee.Action(343),
                character=melee.Character.NESS,
                action_frame=1,
            ),
            montage,
        )
        self.assertEqual(montage.current_power(), 1.0)
        self.controls.take_calls()
        self.controls.release_result = observed
        self.assertIs(
            self.tick(
                montage,
                melee.Action(343),
                character=melee.Character.NESS,
                action_frame=2,
            ),
            montage,
        )
        self.assertGreater(montage.current_power(), 1.0)
        self.assertEqual(
            self.controls.take_calls(),
            [("attack", AttackType.USMASH, hold), ("release", hold)],
        )

    def test_ness_first_charge_packet_projects_release_increment(self):
        montage = SmashAttackMontage(StickReferenceAxis.UP)
        hold = self.smash_hold(
            AttackType.USMASH,
            melee.Action(342),
            character=melee.Character.NESS,
        )
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.NESS),
            montage,
        )
        self.controls.take_calls()

        montage.release_charge()
        self.controls.release_result = AttackFrameData(
            character=melee.Character.NESS,
            action=melee.Action(343),
            frame_data=self.frame_data,
        )
        self.assertIs(
            self.tick(montage, melee.Action(343), character=melee.Character.NESS),
            montage,
        )
        self.assertAlmostEqual(
            montage.current_power(),
            1.0 + (1 / 60) * 0.3671,
        )

    def test_ness_duplicate_release_packet_preserves_accumulated_charge(self):
        montage = SmashAttackMontage(StickReferenceAxis.UP)
        hold = self.smash_hold(
            AttackType.USMASH,
            melee.Action(342),
            character=melee.Character.NESS,
        )
        observed = AttackFrameData(
            character=melee.Character.NESS,
            action=melee.Action(343),
            frame_data=self.frame_data,
        )
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.NESS),
            montage,
        )
        self.controls.take_calls()
        self.controls.attack_result = observed

        for action_frame in (1, 2, 3):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action(343),
                    action_frame=action_frame,
                    character=melee.Character.NESS,
                ),
                montage,
            )
            self.controls.take_calls()

        self.assertAlmostEqual(
            montage.current_power(),
            1.0 + (2 / 60) * 0.3671,
        )
        montage.release_charge()
        self.controls.release_result = observed
        self.frame -= 1
        self.assertIs(
            self.tick(
                montage,
                melee.Action(343),
                action_frame=3,
                character=melee.Character.NESS,
            ),
            montage,
        )
        self.assertAlmostEqual(
            montage.current_power(),
            1.0 + (3 / 60) * 0.3671,
        )

    def test_common_smash_duplicate_release_packet_projects_final_increment(self):
        montage = SmashAttackMontage(StickReferenceAxis.UP)
        hold = self.smash_hold(
            AttackType.USMASH,
            melee.Action.UPSMASH,
        )
        observed = AttackFrameData(
            character=melee.Character.FOX,
            action=melee.Action.UPSMASH,
            frame_data=self.frame_data,
        )
        self.controls.attack_result = hold
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()
        self.controls.attack_result = observed

        for _ in range(3):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.UPSMASH,
                    action_frame=7,
                ),
                montage,
            )
            self.controls.take_calls()

        self.assertAlmostEqual(
            montage.current_power(),
            1.0 + (2 / 60) * 0.3671,
        )
        montage.release_charge()
        self.controls.release_result = observed
        self.frame -= 1
        self.assertIs(
            self.tick(
                montage,
                melee.Action.UPSMASH,
                action_frame=7,
            ),
            montage,
        )
        self.assertAlmostEqual(
            montage.current_power(),
            1.0 + (3 / 60) * 0.3671,
        )

    def test_smash_attack_aborts_when_requested_release_fails(self):
        montage = SmashAttackMontage(
            StickReferenceAxis.DOWN,
            max_charge_frames=0,
        )
        hold = self.smash_hold(AttackType.DSMASH, melee.Action.DOWNSMASH)
        self.controls.attack_result = hold
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()
        self.controls.release_result = None

        self.assertEqual(
            self.tick(montage, melee.Action.DOWNSMASH),
            Abort("smash attack could not be released"),
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release", hold), ("release_all",)],
        )

    def test_smash_attack_waits_for_an_actionable_ground_state(self):
        montage = SmashAttackMontage(StickReferenceAxis.DOWN)

        self.assertIs(
            self.tick(montage, melee.Action.FALLING, on_ground=False),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [])
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)

    def test_smash_attack_aborts_if_attack_cannot_continue(self):
        montage = SmashAttackMontage(StickReferenceAxis.RIGHT, max_charge_frames=2)
        self.controls.attack_result = None

        self.assertEqual(
            self.tick(montage, melee.Action.STANDING),
            Abort("smash attack input was not accepted"),
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("attack", AttackType.RSMASH, None),
                ("release_all",),
            ],
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)

    def test_smash_attack_validates_charge_cap(self):
        for value in (-1, 1, 61):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(
                    ValueError,
                    "max_charge_frames must be 0 or between 2 and 60",
                ),
            ):
                SmashAttackMontage(StickReferenceAxis.UP, max_charge_frames=value)

    def test_yoshi_egg_throw_starts_cardinal_up_b_from_ground_and_air(self):
        for action, on_ground in (
            (melee.Action.STANDING, True),
            (melee.Action.FALLING, False),
        ):
            with self.subTest(action=action):
                montage = YoshiEggThrowMontage(self.egg_aim())

                self.assertIs(
                    self.tick(
                        montage,
                        action,
                        character=melee.Character.YOSHI,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [("release_all",)],
                )
                self.assertIs(
                    self.tick(
                        montage,
                        action,
                        character=melee.Character.YOSHI,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        (
                            "tilt_stick",
                            StickReferenceAxis.UP,
                            0.0,
                            1.0,
                            melee.Button.BUTTON_MAIN,
                        ),
                        ("press_button", melee.Button.BUTTON_B),
                    ],
                )

    def test_yoshi_egg_throw_keeps_running_during_start_release_packets(self):
        for facing, forward_axis in (
            (True, StickReferenceAxis.RIGHT),
            (False, StickReferenceAxis.LEFT),
        ):
            with self.subTest(facing=facing):
                montage = YoshiEggThrowMontage(self.egg_aim())
                expected_release_calls = [
                    ("release_all",),
                    (
                        "tilt_stick",
                        forward_axis,
                        0.0,
                        1.0,
                        melee.Button.BUTTON_MAIN,
                    ),
                ]

                for _ in range(2):
                    self.assertIs(
                        self.tick(
                            montage,
                            melee.Action.RUNNING,
                            character=melee.Character.YOSHI,
                            facing=facing,
                        ),
                        montage,
                    )
                    self.assertEqual(self.controls.take_calls(), expected_release_calls)

                    self.assertIs(
                        self.tick(
                            montage,
                            melee.Action.RUNNING,
                            character=melee.Character.YOSHI,
                            facing=facing,
                        ),
                        montage,
                    )
                    self.controls.take_calls()

    def test_yoshi_egg_throw_commits_fresh_b_edges_for_start_and_retry(self):
        controller = PacketRecordingSimpleController()
        controller.press_button(melee.Button.BUTTON_B)
        controller.flush()
        montage = YoshiEggThrowMontage(self.egg_aim())

        for frame in range(4):
            game_state = melee.GameState(frame=frame)
            game_state.players = {
                1: melee.PlayerState(
                    character=melee.Character.YOSHI,
                    action=melee.Action.STANDING,
                    on_ground=True,
                ),
                2: melee.PlayerState(
                    character=melee.Character.MARTH,
                    action=melee.Action.STANDING,
                ),
            }
            controls = SimpleControls(
                game_state,
                1,
                controller,
                frame_data=self.frame_data,
            )

            self.assertIs(
                montage.tick(
                    controls,
                    CharacterState(game_state, 1, frame_data=self.frame_data),
                    CharacterState(game_state, 2, frame_data=self.frame_data),
                    game_state,
                ),
                montage,
            )
            controller.flush()

        self.assertEqual(
            [melee.Button.BUTTON_B in buttons for buttons, _ in controller.packets],
            [True, False, True, False, True],
        )

    def test_yoshi_egg_throw_waits_for_yoshi_in_an_up_b_actionable_state(self):
        for character, action, hitstun_frames_left in (
            (melee.Character.FOX, melee.Action.STANDING, 0),
            (melee.Character.YOSHI, melee.Action.DAMAGE_HIGH_1, 10),
        ):
            with self.subTest(character=character, action=action):
                montage = YoshiEggThrowMontage(self.egg_aim())

                self.assertIs(
                    self.tick(
                        montage,
                        action,
                        character=character,
                        hitstun_frames_left=hitstun_frames_left,
                    ),
                    montage,
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
                self.assertEqual(self.controls.take_calls(), [])

    def test_yoshi_egg_throw_applies_raw_aim_coordinates(self):
        cases = (
            (0.0, 0.2),
            (0.5, 0.5),
            (1.0, 0.8),
        )
        for x, y in cases:
            with self.subTest(x=x, y=y):
                montage = YoshiEggThrowMontage(self.egg_aim(x, y))
                self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
                self.controls.take_calls()

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.YOSHI_SPECIAL_HI,
                        character=melee.Character.YOSHI,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        ("tilt_analog", melee.Button.BUTTON_MAIN, x, y),
                        ("press_button", melee.Button.BUTTON_B),
                    ],
                )

    def test_yoshi_egg_throw_accepts_coordinate_boundaries(self):
        for x, y in ((0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0)):
            with self.subTest(x=x, y=y):
                montage = YoshiEggThrowMontage(self.egg_aim(x, y))
                self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
                self.controls.take_calls()
                self.tick(
                    montage,
                    melee.Action.YOSHI_SPECIAL_HI,
                    character=melee.Character.YOSHI,
                )

                self.assertIn(
                    ("tilt_analog", melee.Button.BUTTON_MAIN, x, y),
                    self.controls.take_calls(),
                )

    def test_yoshi_egg_throw_rejects_invalid_callback_coordinates(self):
        for x, y in (
            (-0.01, 0.5),
            (1.01, 0.5),
            (math.nan, 0.5),
            (0.5, math.inf),
            (0.5, -math.inf),
        ):
            with self.subTest(x=x, y=y):
                montage = YoshiEggThrowMontage(self.egg_aim(x, y))
                self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
                self.controls.take_calls()
                with self.assertRaisesRegex(
                    ValueError,
                    "stick coordinates must be finite and between 0 and 1 inclusive",
                ):
                    self.tick(
                        montage,
                        melee.Action.YOSHI_SPECIAL_HI,
                        character=melee.Character.YOSHI,
                    )

    def test_yoshi_egg_throw_evaluates_aim_each_tick_after_charge_release(self):
        aim_calls = []

        def aim(player_state, opponent_state, game_state):
            aim_calls.append(
                (
                    game_state.frame,
                    player_state.player().character,
                    opponent_state.player().character,
                )
            )
            if game_state.frame == 2:
                return 0.25, 0.4
            if game_state.frame == 3:
                montage.release_charge()
                return 0.75, 0.6
            return 0.5, 0.5

        montage = YoshiEggThrowMontage(aim)
        self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
        self.controls.take_calls()
        self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
        self.controls.take_calls()

        expected_aims = (
            (0.25, 0.4, True),
            (0.75, 0.6, False),
            (0.5, 0.5, False),
        )
        for x, y, holds_b in expected_aims:
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.YOSHI_SPECIAL_HI,
                    character=melee.Character.YOSHI,
                ),
                montage,
            )
            expected_calls = [
                ("release_all",),
                ("tilt_analog", melee.Button.BUTTON_MAIN, x, y),
            ]
            if holds_b:
                expected_calls.append(("press_button", melee.Button.BUTTON_B))
            self.assertEqual(self.controls.take_calls(), expected_calls)
        self.assertEqual(
            aim_calls,
            [
                (2, melee.Character.YOSHI, melee.Character.MARTH),
                (3, melee.Character.YOSHI, melee.Character.MARTH),
                (4, melee.Character.YOSHI, melee.Character.MARTH),
            ],
        )

    def test_yoshi_egg_throw_holds_b_until_sticky_charge_release(self):
        montage = YoshiEggThrowMontage(self.egg_aim(0.2, 0.7))
        self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
        self.controls.take_calls()

        self.tick(
            montage,
            melee.Action.YOSHI_SPECIAL_HI,
            character=melee.Character.YOSHI,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_B),
            self.controls.take_calls(),
        )

        self.assertIs(montage.release_charge(), montage)
        self.assertIs(montage.release_charge(), montage)
        self.assertIs(
            self.tick(
                montage,
                melee.Action.YOSHI_SPECIAL_HI,
                character=melee.Character.YOSHI,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                ("tilt_analog", melee.Button.BUTTON_MAIN, 0.2, 0.7),
            ],
        )

    def test_yoshi_egg_throw_prequeued_release_still_commits_initial_up_b(self):
        montage = YoshiEggThrowMontage(self.egg_aim(0.9, 0.3)).release_charge()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FALLING,
                character=melee.Character.YOSHI,
                on_ground=False,
            ),
            montage,
        )
        self.assertIn(
            ("release_all",),
            self.controls.take_calls(),
        )
        self.tick(
            montage,
            melee.Action.FALLING,
            character=melee.Character.YOSHI,
            on_ground=False,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_B),
            self.controls.take_calls(),
        )
        self.tick(
            montage,
            melee.Action.YOSHI_SPECIAL_AIR_HI,
            character=melee.Character.YOSHI,
            on_ground=False,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                ("tilt_analog", melee.Button.BUTTON_MAIN, 0.9, 0.3),
            ],
        )

    def test_yoshi_egg_throw_preserves_inputs_across_ground_air_transitions(self):
        montage = YoshiEggThrowMontage(self.egg_aim(0.3, 0.6))
        self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
        self.controls.take_calls()

        for action, on_ground in (
            (melee.Action.YOSHI_SPECIAL_HI, True),
            (melee.Action.YOSHI_SPECIAL_AIR_HI, False),
            (melee.Action.YOSHI_SPECIAL_HI, True),
        ):
            with self.subTest(action=action):
                self.assertIs(
                    self.tick(
                        montage,
                        action,
                        character=melee.Character.YOSHI,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        ("tilt_analog", melee.Button.BUTTON_MAIN, 0.3, 0.6),
                        ("press_button", melee.Button.BUTTON_B),
                    ],
                )

    def test_yoshi_egg_throw_completes_after_grounded_or_aerial_action(self):
        for egg_action, completion_action, on_ground in (
            (melee.Action.YOSHI_SPECIAL_HI, melee.Action.STANDING, True),
            (melee.Action.YOSHI_SPECIAL_AIR_HI, melee.Action.FALLING, False),
        ):
            with self.subTest(egg_action=egg_action):
                montage = YoshiEggThrowMontage(self.egg_aim())
                self.tick(
                    montage,
                    completion_action,
                    character=melee.Character.YOSHI,
                    on_ground=on_ground,
                )
                self.controls.take_calls()
                self.tick(
                    montage,
                    egg_action,
                    character=melee.Character.YOSHI,
                    on_ground=on_ground,
                )
                self.controls.take_calls()

                self.assertIs(
                    self.tick(
                        montage,
                        completion_action,
                        character=melee.Character.YOSHI,
                        on_ground=on_ground,
                    ),
                    True,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_yoshi_egg_throw_completes_on_aerial_ledge_catch_or_hang(self):
        for completion_action in (
            melee.Action.EDGE_CATCHING,
            melee.Action.EDGE_HANGING,
        ):
            with self.subTest(completion_action=completion_action):
                montage = YoshiEggThrowMontage(self.egg_aim())
                self.tick(
                    montage,
                    melee.Action.FALLING,
                    character=melee.Character.YOSHI,
                    on_ground=False,
                    off_stage=True,
                )
                self.controls.take_calls()
                self.tick(
                    montage,
                    melee.Action.YOSHI_SPECIAL_AIR_HI,
                    character=melee.Character.YOSHI,
                    on_ground=False,
                    off_stage=True,
                )
                self.controls.take_calls()

                self.assertIs(
                    self.tick(
                        montage,
                        completion_action,
                        character=melee.Character.YOSHI,
                        on_ground=False,
                        off_stage=True,
                    ),
                    True,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_yoshi_egg_throw_aborts_on_damage_or_unexpected_action_exit(self):
        for action, hitstun_frames_left, reason in (
            (melee.Action.DAMAGE_HIGH_1, 10, "player was interrupted"),
            (melee.Action.NEUTRAL_ATTACK_1, 0, "Yoshi Egg Throw was interrupted"),
        ):
            with self.subTest(action=action):
                montage = YoshiEggThrowMontage(self.egg_aim())
                self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
                self.controls.take_calls()
                self.tick(
                    montage,
                    melee.Action.YOSHI_SPECIAL_HI,
                    character=melee.Character.YOSHI,
                )
                self.controls.take_calls()

                self.assertEqual(
                    self.tick(
                        montage,
                        action,
                        character=melee.Character.YOSHI,
                        hitstun_frames_left=hitstun_frames_left,
                    ),
                    Abort(reason),
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_yoshi_egg_throw_aborts_if_the_captured_character_changes(self):
        montage = YoshiEggThrowMontage(self.egg_aim())
        self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.FOX),
            Abort("player character changed"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_yoshi_egg_throw_timeout_neutralizes_and_is_single_use(self):
        montage = YoshiEggThrowMontage(self.egg_aim(), frame_limit=2)
        self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI)
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.YOSHI_SPECIAL_HI,
            character=melee.Character.YOSHI,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.YOSHI_SPECIAL_HI,
                character=melee.Character.YOSHI,
            ),
            False,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.TimedOut)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

        self.assertIs(montage.release_charge(), montage)
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.YOSHI),
            False,
        )
        self.assertEqual(self.controls.take_calls(), [])

    def test_link_bow_queued_release_uses_first_safe_link_frame(self):
        montage = LinkBowMontage()
        self.assertIsNone(montage.current_power())
        self.assertFalse(montage.can_release())
        self.assertIs(montage.release(), montage)
        hold = self.bow_hold()
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.LINK,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("attack", AttackType.NEUTRAL_B, None)],
        )

        self.assertIs(
            self.tick(
                montage,
                melee.Action.LINK_SPECIAL_N_START,
                character=melee.Character.LINK,
                action_frame=16,
            ),
            montage,
        )
        self.assertIsNone(montage.current_power())
        self.assertFalse(montage.can_release())
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_B)],
        )

        self.controls.release_result = AttackFrameData(
            character=melee.Character.LINK,
            action=melee.Action.LINK_SPECIAL_N_START,
            frame_data=self.frame_data,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.LINK_SPECIAL_N_START,
                character=melee.Character.LINK,
                action_frame=17,
            ),
            montage,
        )
        self.assertIsNone(montage.current_power())
        self.assertFalse(montage.can_release())
        self.assertEqual(self.controls.take_calls(), [("release", hold)])

        self.assertIs(
            self.tick(
                montage,
                melee.Action.LINK_SPECIAL_N_END,
                character=melee.Character.LINK,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertIsNone(montage.current_power())
        self.assertFalse(montage.can_release())
        self.assertIs(montage.release(), montage)

    def test_link_bow_tracks_young_link_charge_and_full_power(self):
        montage = LinkBowMontage()
        hold = self.bow_hold(character=melee.Character.YLINK)
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.YLINK,
            ),
            montage,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.YLINK_SPECIAL_N_START,
                character=melee.Character.YLINK,
                action_frame=14,
            ),
            montage,
        )
        self.assertIsNone(montage.current_power())
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.YLINK_SPECIAL_N_START,
                character=melee.Character.YLINK,
                action_frame=15,
            ),
            montage,
        )
        self.assertIsNone(montage.current_power())
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.YLINK_SPECIAL_N_START,
                character=melee.Character.YLINK,
                action_frame=17,
            ),
            montage,
        )
        self.assertAlmostEqual(montage.current_power(), 1 / 45)
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.YLINK_SPECIAL_N_LOOP,
                character=melee.Character.YLINK,
            ),
            montage,
        )
        self.assertEqual(montage.current_power(), 1.0)
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_B)],
        )

        self.assertIs(montage.release(), montage)
        self.controls.release_result = AttackFrameData(
            character=melee.Character.YLINK,
            action=melee.Action.YLINK_SPECIAL_N_LOOP,
            frame_data=self.frame_data,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.YLINK_SPECIAL_N_LOOP,
                character=melee.Character.YLINK,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release", hold)])
        self.assertIsNone(montage.current_power())

    def test_link_bow_supports_aerial_charge_and_rejects_other_characters(self):
        montage = LinkBowMontage()
        self.assertIs(
            self.tick(montage, melee.Action.STANDING),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [])
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)

        aerial = LinkBowMontage()
        self.controls.attack_result = self.bow_hold()
        self.assertIs(
            self.tick(
                aerial,
                melee.Action.FALLING,
                character=melee.Character.LINK,
                on_ground=False,
            ),
            aerial,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                aerial,
                melee.Action.LINK_SPECIAL_AIR_N_START,
                character=melee.Character.LINK,
                action_frame=17,
                on_ground=False,
            ),
            aerial,
        )
        self.assertAlmostEqual(aerial.current_power(), 1 / 60)
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_B)],
        )

    def test_link_bow_aborts_when_release_fails(self):
        montage = LinkBowMontage().release()
        hold = self.bow_hold()
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.LINK,
            ),
            montage,
        )
        self.controls.take_calls()
        self.controls.release_result = None

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.LINK_SPECIAL_N_START,
                character=melee.Character.LINK,
                action_frame=17,
            ),
            Abort("bow shot could not be released"),
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release", hold), ("release_all",)],
        )

    def test_hold_to_release_neutral_specials_track_power_and_release(self):
        cases = (
            (
                JigglypuffRolloutMontage,
                melee.Character.JIGGLYPUFF,
                melee.Action.JIGGLYPUFF_SPECIAL_N_START_R,
                melee.Action.JIGGLYPUFF_SPECIAL_N_LOOP,
                melee.Action.JIGGLYPUFF_SPECIAL_N_RELEASE,
                3 / 130,
                True,
            ),
            (
                JigglypuffRolloutMontage,
                melee.Character.JIGGLYPUFF,
                melee.Action.JIGGLYPUFF_SPECIAL_AIR_N_START_R,
                melee.Action.JIGGLYPUFF_SPECIAL_AIR_N_CHARGE_LOOP,
                melee.Action.JIGGLYPUFF_SPECIAL_AIR_N_CHARGE_RELEASE,
                3 / 130,
                False,
            ),
            (
                ShieldBreakerMontage,
                melee.Character.MARTH,
                melee.Action.MARTH_SPECIAL_N_START,
                melee.Action.MARTH_SPECIAL_N_LOOP,
                melee.Action.MARTH_SPECIAL_N_END0,
                1 / 121,
                True,
            ),
            (
                ShieldBreakerMontage,
                melee.Character.MARTH,
                melee.Action.MARTH_SPECIAL_AIR_N_START,
                melee.Action.MARTH_SPECIAL_AIR_N_LOOP,
                melee.Action.MARTH_SPECIAL_AIR_N_END0,
                1 / 121,
                False,
            ),
            (
                FlareBladeMontage,
                melee.Character.ROY,
                melee.Action.ROY_SPECIAL_N_START,
                melee.Action.ROY_SPECIAL_N_LOOP,
                melee.Action.ROY_SPECIAL_N_END0,
                1 / 211,
                True,
            ),
            (
                FlareBladeMontage,
                melee.Character.ROY,
                melee.Action.ROY_SPECIAL_AIR_N_START,
                melee.Action.ROY_SPECIAL_AIR_N_LOOP,
                melee.Action.ROY_SPECIAL_AIR_N_END0,
                1 / 211,
                False,
            ),
        )
        for (
            montage_type,
            character,
            start_action,
            charge_action,
            release_action,
            power,
            on_ground,
        ) in cases:
            with self.subTest(character=character, on_ground=on_ground):
                self.setUp()
                montage = montage_type()
                self.assertIsNone(montage.current_power())

                self.assertFalse(montage.can_release())
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.STANDING if on_ground else melee.Action.FALLING,
                        character=character,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [("release_all",), ("press_button", melee.Button.BUTTON_B)],
                )
                self.assertIs(
                    self.tick(
                        montage,
                        start_action,
                        character=character,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.controls.take_calls()
                self.assertIs(
                    self.tick(
                        montage,
                        charge_action,
                        character=character,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.assertAlmostEqual(montage.current_power(), power)
                self.assertTrue(montage.can_release())
                self.controls.take_calls()

                self.assertIs(montage.release(), montage)
                self.assertIs(
                    self.tick(
                        montage,
                        charge_action,
                        character=character,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertIsNone(montage.current_power())
                self.assertFalse(montage.can_release())
                self.assertIs(
                    self.tick(
                        montage,
                        release_action,
                        character=character,
                        on_ground=on_ground,
                    ),
                    True,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_rollout_immediate_hit_confirms_release(self):
        montage = JigglypuffRolloutMontage().release()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.JIGGLYPUFF,
            ),
            montage,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.JIGGLYPUFF_SPECIAL_N_HIT,
                character=melee.Character.JIGGLYPUFF,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_hold_to_release_side_specials_prepare_direction_and_release(self):
        cases = (
            (
                LuigiGreenMissileMontage,
                melee.Character.LUIGI,
                melee.Action.LUIGI_SPECIAL_S_START,
                melee.Action.LUIGI_SPECIAL_S_HOLD,
                melee.Action.LUIGI_SPECIAL_S_MISFIRE,
                21 / 91,
                True,
            ),
            (
                LuigiGreenMissileMontage,
                melee.Character.LUIGI,
                melee.Action.LUIGI_SPECIAL_AIR_S_START,
                melee.Action.LUIGI_SPECIAL_AIR_S_HOLD,
                melee.Action.LUIGI_SPECIAL_AIR_S_MISFIRE,
                21 / 91,
                False,
            ),
            (
                SkullBashMontage,
                melee.Character.PIKACHU,
                melee.Action.PIKACHU_SPECIAL_S_START,
                melee.Action.PIKACHU_SPECIAL_S_HOLD,
                melee.Action.PIKACHU_SPECIAL_S0,
                21 / 91,
                True,
            ),
            (
                SkullBashMontage,
                melee.Character.PIKACHU,
                melee.Action.PIKACHU_SPECIAL_AIR_S_START,
                melee.Action.PIKACHU_SPECIAL_AIR_S_HOLD,
                melee.Action.PIKACHU_SPECIAL_AIR_S0,
                21 / 91,
                False,
            ),
            (
                SkullBashMontage,
                melee.Character.PICHU,
                melee.Action.PICHU_SPECIAL_S_START,
                melee.Action.PICHU_SPECIAL_S_HOLD,
                melee.Action.PICHU_SPECIAL_S0,
                21 / 181,
                True,
            ),
            (
                SkullBashMontage,
                melee.Character.PICHU,
                melee.Action.PICHU_SPECIAL_AIR_S_START,
                melee.Action.PICHU_SPECIAL_AIR_S_HOLD,
                melee.Action.PICHU_SPECIAL_AIR_S0,
                21 / 181,
                False,
            ),
        )
        for (
            montage_type,
            character,
            start_action,
            charge_action,
            release_action,
            power,
            on_ground,
        ) in cases:
            with self.subTest(character=character):
                self.setUp()
                montage = montage_type(StickReferenceAxis.LEFT)
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.STANDING if on_ground else melee.Action.FALLING,
                        character=character,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.STANDING if on_ground else melee.Action.FALLING,
                        character=character,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        (
                            "tilt_stick",
                            StickReferenceAxis.LEFT,
                            0.0,
                            1.0,
                            melee.Button.BUTTON_MAIN,
                        ),
                        ("press_button", melee.Button.BUTTON_B),
                    ],
                )
                self.assertIs(
                    self.tick(montage, start_action, character=character, on_ground=on_ground),
                    montage,
                )
                self.controls.take_calls()
                self.assertIs(
                    self.tick(montage, charge_action, character=character, on_ground=on_ground),
                    montage,
                )
                self.assertAlmostEqual(montage.current_power(), power)
                self.controls.take_calls()
                montage.release()
                self.assertIs(
                    self.tick(montage, charge_action, character=character, on_ground=on_ground),
                    montage,
                )
                self.controls.take_calls()
                self.assertIs(
                    self.tick(montage, release_action, character=character, on_ground=on_ground),
                    True,
                )

    def test_side_specials_can_disable_the_smash_bonus(self):
        cases = (
            (
                LuigiGreenMissileMontage,
                melee.Character.LUIGI,
                melee.Action.LUIGI_SPECIAL_S_HOLD,
                1 / 91,
            ),
            (
                SkullBashMontage,
                melee.Character.PIKACHU,
                melee.Action.PIKACHU_SPECIAL_S_HOLD,
                1 / 91,
            ),
            (
                SkullBashMontage,
                melee.Character.PICHU,
                melee.Action.PICHU_SPECIAL_S_HOLD,
                1 / 181,
            ),
        )
        for montage_type, character, charge_action, power in cases:
            with self.subTest(character=character):
                self.setUp()
                montage = montage_type(
                    StickReferenceAxis.RIGHT,
                    use_smash_bonus=False,
                )
                for _ in range(4):
                    self.assertIs(
                        self.tick(
                            montage,
                            melee.Action.STANDING,
                            character=character,
                        ),
                        montage,
                    )
                    self.assertEqual(
                        self.controls.take_calls(),
                        [
                            ("release_all",),
                            (
                                "tilt_stick",
                                StickReferenceAxis.RIGHT,
                                0.0,
                                1.0,
                                melee.Button.BUTTON_MAIN,
                            ),
                        ],
                    )

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.STANDING,
                        character=character,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        (
                            "tilt_stick",
                            StickReferenceAxis.RIGHT,
                            0.0,
                            1.0,
                            melee.Button.BUTTON_MAIN,
                        ),
                        ("press_button", melee.Button.BUTTON_B),
                    ],
                )
                self.assertIs(
                    self.tick(
                        montage,
                        charge_action,
                        character=character,
                    ),
                    montage,
                )
                self.assertAlmostEqual(montage.current_power(), power)

    def test_hold_to_release_specials_accept_release_before_startup(self):
        rollout = JigglypuffRolloutMontage().release()
        self.assertIs(
            self.tick(
                rollout,
                melee.Action.STANDING,
                character=melee.Character.JIGGLYPUFF,
            ),
            rollout,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                rollout,
                melee.Action.JIGGLYPUFF_SPECIAL_N_LOOP,
                character=melee.Character.JIGGLYPUFF,
            ),
            rollout,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertFalse(rollout.can_release())

        self.setUp()
        missile = LuigiGreenMissileMontage(StickReferenceAxis.RIGHT).release()
        self.assertIs(
            self.tick(
                missile,
                melee.Action.STANDING,
                character=melee.Character.LUIGI,
            ),
            missile,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                missile,
                melee.Action.STANDING,
                character=melee.Character.LUIGI,
            ),
            missile,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                missile,
                melee.Action.LUIGI_SPECIAL_S_HOLD,
                character=melee.Character.LUIGI,
            ),
            missile,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertFalse(missile.can_release())

    def test_hold_to_release_full_charge_and_character_gate(self):
        rollout = JigglypuffRolloutMontage()
        self.assertIs(
            self.tick(
                rollout,
                melee.Action.STANDING,
                character=melee.Character.JIGGLYPUFF,
            ),
            rollout,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                rollout,
                melee.Action.JIGGLYPUFF_SPECIAL_N_FULL,
                character=melee.Character.JIGGLYPUFF,
            ),
            rollout,
        )
        self.assertEqual(rollout.current_power(), 1.0)
        self.assertTrue(rollout.can_release())
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_B)],
        )

        shield_breaker = ShieldBreakerMontage()
        self.assertIs(
            self.tick(
                shield_breaker,
                melee.Action.STANDING,
                character=melee.Character.MARTH,
            ),
            shield_breaker,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                shield_breaker,
                melee.Action.MARTH_SPECIAL_N_END1,
                character=melee.Character.MARTH,
            ),
            True,
        )
        self.controls.take_calls()

        wrong_character = LuigiGreenMissileMontage(StickReferenceAxis.RIGHT)
        self.assertIs(self.tick(wrong_character, melee.Action.STANDING), wrong_character)
        self.assertEqual(wrong_character.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

    def test_charge_only_montages_can_hold_for_thirty_seconds_after_full_power(self):
        bow = LinkBowMontage()
        self.controls.attack_result = self.bow_hold()
        self.assertIs(
            self.tick(
                bow,
                melee.Action.STANDING,
                character=melee.Character.LINK,
            ),
            bow,
        )
        self.controls.take_calls()
        for _ in range(60 * 30):
            self.assertIs(
                self.tick(
                    bow,
                    melee.Action.LINK_SPECIAL_N_LOOP,
                    character=melee.Character.LINK,
                ),
                bow,
            )
            self.controls.take_calls()
        self.assertEqual(bow.current_power(), 1.0)
        self.assertEqual(bow.get_montage_state(), MontageState.Active)

        rollout = JigglypuffRolloutMontage()
        self.assertIs(
            self.tick(
                rollout,
                melee.Action.STANDING,
                character=melee.Character.JIGGLYPUFF,
            ),
            rollout,
        )
        self.controls.take_calls()
        for _ in range(60 * 30):
            self.assertIs(
                self.tick(
                    rollout,
                    melee.Action.JIGGLYPUFF_SPECIAL_N_FULL,
                    character=melee.Character.JIGGLYPUFF,
                ),
                rollout,
            )
            self.controls.take_calls()
        self.assertEqual(rollout.current_power(), 1.0)
        self.assertEqual(rollout.get_montage_state(), MontageState.Active)

        shadow_ball = MewtwoShadowBallMontage()
        self.assertIs(
            self.tick(
                shadow_ball,
                melee.Action.STANDING,
                character=melee.Character.MEWTWO,
                neutral_b_charge=6,
            ),
            shadow_ball,
        )
        self.controls.take_calls()
        for _ in range(60 * 30):
            self.assertIs(
                self.tick(
                    shadow_ball,
                    melee.Action.MEWTWO_SPECIAL_N_LOOP_FULL,
                    character=melee.Character.MEWTWO,
                    neutral_b_charge=7,
                ),
                shadow_ball,
            )
            self.controls.take_calls()
        self.assertEqual(shadow_ball.current_power(), 1.0)
        self.assertEqual(shadow_ball.get_montage_state(), MontageState.Active)

    def test_storable_chargeable_special_power_and_fire_transitions(self):
        cases = (
            (
                DonkeyKongGiantPunchMontage,
                melee.Character.DK,
                melee.Action.DK_SPECIAL_N_LOOP,
                melee.Action.DK_SPECIAL_N,
                5,
                0.5,
                True,
            ),
            (
                SamusChargeShotMontage,
                melee.Character.SAMUS,
                melee.Action.SAMUS_SPECIAL_N_HOLD,
                melee.Action.SAMUS_SPECIAL_N,
                3,
                3 / 7,
                True,
            ),
            (
                SheikNeedleStormMontage,
                melee.Character.SHEIK,
                melee.Action.SHEIK_SPECIAL_N_LOOP,
                melee.Action.SHEIK_SPECIAL_N_END,
                3,
                0.4,
                False,
            ),
            (
                MewtwoShadowBallMontage,
                melee.Character.MEWTWO,
                melee.Action.MEWTWO_SPECIAL_N_LOOP,
                melee.Action.MEWTWO_SPECIAL_N_END,
                3,
                3 / 7,
                True,
            ),
        )
        for montage_type, character, loop_action, fire_action, charge, power, fire_b in cases:
            with self.subTest(character=character):
                self.setUp()
                montage = montage_type()
                self.assertIsNone(montage.current_power())
                self.assertFalse(montage.can_fire())
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.STANDING,
                        character=character,
                        neutral_b_charge=charge,
                    ),
                    montage,
                )
                self.assertAlmostEqual(montage.current_power(), power)
                self.assertEqual(
                    self.controls.take_calls(),
                    [("release_all",), ("press_button", melee.Button.BUTTON_B)],
                )

                self.assertIs(
                    self.tick(
                        montage,
                        loop_action,
                        character=character,
                        neutral_b_charge=charge,
                    ),
                    montage,
                )
                expected_charge_calls = [("release_all",)]
                if character is melee.Character.SHEIK:
                    expected_charge_calls.append(("press_button", melee.Button.BUTTON_B))
                self.assertEqual(self.controls.take_calls(), expected_charge_calls)
                self.assertTrue(montage.can_fire())
                self.assertTrue(montage.can_store())

                self.assertIs(montage.fire(), montage)
                self.assertIs(
                    self.tick(
                        montage,
                        loop_action,
                        character=character,
                        neutral_b_charge=charge,
                    ),
                    montage,
                )
                expected_fire_calls = [("release_all",)]
                if fire_b:
                    expected_fire_calls.append(("press_button", melee.Button.BUTTON_B))
                self.assertEqual(self.controls.take_calls(), expected_fire_calls)
                self.assertIs(
                    self.tick(
                        montage,
                        fire_action,
                        character=character,
                        neutral_b_charge=0,
                    ),
                    True,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_storable_chargeable_special_shield_and_grab_storage(self):
        cases = (
            (
                DonkeyKongGiantPunchMontage,
                melee.Character.DK,
                melee.Action.DK_SPECIAL_N_LOOP,
                melee.Action.DK_SPECIAL_N_CANCEL,
            ),
            (
                SamusChargeShotMontage,
                melee.Character.SAMUS,
                melee.Action.SAMUS_SPECIAL_N_HOLD,
                melee.Action.SAMUS_SPECIAL_N_CANCEL,
            ),
            (
                SheikNeedleStormMontage,
                melee.Character.SHEIK,
                melee.Action.SHEIK_SPECIAL_N_LOOP,
                melee.Action.SHEIK_SPECIAL_N_CANCEL,
            ),
            (
                MewtwoShadowBallMontage,
                melee.Character.MEWTWO,
                melee.Action.MEWTWO_SPECIAL_N_LOOP,
                melee.Action.MEWTWO_SPECIAL_N_CANCEL,
            ),
        )
        for montage_type, character, loop_action, cancel_action in cases:
            with self.subTest(character=character, transition="shield"):
                self.setUp()
                montage = montage_type()
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.STANDING,
                        character=character,
                        neutral_b_charge=2,
                    ),
                    montage,
                )
                self.controls.take_calls()
                self.assertIs(
                    self.tick(
                        montage,
                        loop_action,
                        character=character,
                        neutral_b_charge=2,
                    ),
                    montage,
                )
                self.controls.take_calls()
                self.assertIs(montage.store(ChargeStoreInput.SHIELD), montage)
                self.assertIs(
                    self.tick(
                        montage,
                        loop_action,
                        character=character,
                        neutral_b_charge=2,
                    ),
                    montage,
                )
                expected_calls = [("release_all",)]
                if character is melee.Character.SHEIK:
                    expected_calls.append(("press_button", melee.Button.BUTTON_B))
                expected_calls.append(("press_button", melee.Button.BUTTON_L))
                self.assertEqual(self.controls.take_calls(), expected_calls)
                self.assertIs(
                    self.tick(
                        montage,
                        cancel_action,
                        character=character,
                        neutral_b_charge=2,
                    ),
                    True,
                )

        for montage_type in (
            DonkeyKongGiantPunchMontage,
            SamusChargeShotMontage,
            SheikNeedleStormMontage,
        ):
            self.assertIs(
                montage_type().store(ChargeStoreInput.GRAB).get_montage_state(),
                MontageState.Waiting,
            )
        mewtwo = MewtwoShadowBallMontage()
        self.assertFalse(mewtwo.can_store(ChargeStoreInput.GRAB))
        with self.assertRaisesRegex(ValueError, "GRAB cannot store MEWTWO"):
            mewtwo.store(ChargeStoreInput.GRAB)

    def test_storable_chargeable_special_intent_is_fixed_after_transition_input(self):
        fire = SamusChargeShotMontage().fire()
        self.tick(
            fire,
            melee.Action.STANDING,
            character=melee.Character.SAMUS,
            neutral_b_charge=2,
        )
        self.controls.take_calls()
        self.tick(
            fire,
            melee.Action.SAMUS_SPECIAL_N_HOLD,
            character=melee.Character.SAMUS,
            neutral_b_charge=2,
        )
        self.controls.take_calls()
        fire.store()
        self.assertIs(
            self.tick(
                fire,
                melee.Action.SAMUS_SPECIAL_N,
                character=melee.Character.SAMUS,
                neutral_b_charge=0,
            ),
            True,
        )

        self.setUp()
        store = SamusChargeShotMontage().store()
        self.tick(
            store,
            melee.Action.STANDING,
            character=melee.Character.SAMUS,
            neutral_b_charge=2,
        )
        self.controls.take_calls()
        self.tick(
            store,
            melee.Action.SAMUS_SPECIAL_N_HOLD,
            character=melee.Character.SAMUS,
            neutral_b_charge=2,
        )
        self.controls.take_calls()
        store.fire()
        self.assertIs(
            self.tick(
                store,
                melee.Action.SAMUS_SPECIAL_N_CANCEL,
                character=melee.Character.SAMUS,
                neutral_b_charge=2,
            ),
            True,
        )

    def test_storable_chargeable_special_accepts_natural_full_charge_storage(self):
        montage = SamusChargeShotMontage()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.SAMUS,
                neutral_b_charge=6,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.SAMUS_SPECIAL_N_HOLD,
                character=melee.Character.SAMUS,
                neutral_b_charge=6,
            ),
            montage,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.SAMUS_SPECIAL_N_CANCEL,
                character=melee.Character.SAMUS,
                neutral_b_charge=7,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [])

    def test_dk_storage_waits_for_the_arm_swing_cancel_window(self):
        for transition, button in (
            (ChargeStoreInput.SHIELD, melee.Button.BUTTON_L),
            (ChargeStoreInput.GRAB, melee.Button.BUTTON_Z),
        ):
            with self.subTest(transition=transition):
                self.setUp()
                montage = DonkeyKongGiantPunchMontage()
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.STANDING,
                        character=melee.Character.DK,
                        neutral_b_charge=2,
                    ),
                    montage,
                )
                self.controls.take_calls()
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.DK_SPECIAL_N_LOOP,
                        character=melee.Character.DK,
                        neutral_b_charge=2,
                    ),
                    montage,
                )
                self.controls.take_calls()
                montage.store(transition)
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.DK_SPECIAL_N_LOOP,
                        character=melee.Character.DK,
                        neutral_b_charge=2,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [("release_all",), ("press_button", button)],
                )
                for _ in range(5):
                    self.assertIs(
                        self.tick(
                            montage,
                            melee.Action.DK_SPECIAL_N_LOOP,
                            character=melee.Character.DK,
                            neutral_b_charge=2,
                        ),
                        montage,
                    )
                    self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.DK_SPECIAL_N_CANCEL,
                        character=melee.Character.DK,
                        neutral_b_charge=2,
                    ),
                    True,
                )

    def test_dk_pending_storage_accepts_the_tenth_wind_auto_store(self):
        montage = DonkeyKongGiantPunchMontage()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.DK,
                neutral_b_charge=9,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.DK_SPECIAL_N_LOOP,
                character=melee.Character.DK,
                neutral_b_charge=9,
            ),
            montage,
        )
        self.controls.take_calls()
        montage.store(ChargeStoreInput.SHIELD)
        self.assertIs(
            self.tick(
                montage,
                melee.Action.DK_SPECIAL_N_LOOP,
                character=melee.Character.DK,
                neutral_b_charge=9,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.DK,
                neutral_b_charge=10,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_storable_chargeable_special_roll_support_and_ground_requirement(self):
        sheik = SheikNeedleStormMontage()
        self.assertFalse(sheik.can_store(ChargeStoreInput.ROLL_FORWARD))
        with self.assertRaisesRegex(ValueError, "ROLL_FORWARD cannot store SHEIK"):
            sheik.store(ChargeStoreInput.ROLL_FORWARD)

        montage = MewtwoShadowBallMontage().store(ChargeStoreInput.ROLL_FORWARD)
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FALLING,
                character=melee.Character.MEWTWO,
                on_ground=False,
                neutral_b_charge=3,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.MEWTWO_SPECIAL_AIR_N_LOOP,
                character=melee.Character.MEWTWO,
                on_ground=False,
                neutral_b_charge=3,
            ),
            montage,
        )
        self.assertFalse(montage.can_store(ChargeStoreInput.ROLL_FORWARD))
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertIs(
            self.tick(
                montage,
                melee.Action.MEWTWO_SPECIAL_N_LOOP,
                character=melee.Character.MEWTWO,
                on_ground=True,
                neutral_b_charge=3,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.RIGHT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.ROLL_FORWARD,
                character=melee.Character.MEWTWO,
                neutral_b_charge=3,
            ),
            True,
        )

    def test_storable_chargeable_special_requires_current_telemetry(self):
        montage = SamusChargeShotMontage()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.SAMUS,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

        aerial = SamusChargeShotMontage()
        self.assertIs(
            self.tick(
                aerial,
                melee.Action.FALLING,
                character=melee.Character.SAMUS,
                on_ground=False,
                neutral_b_charge=3,
            ),
            aerial,
        )
        self.assertEqual(aerial.get_montage_state(), MontageState.Waiting)
        self.assertIs(aerial.fire(), aerial)
        self.assertIs(
            self.tick(
                aerial,
                melee.Action.FALLING,
                character=melee.Character.SAMUS,
                on_ground=False,
                neutral_b_charge=3,
            ),
            aerial,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_B)],
        )

    def test_samus_pending_store_aborts_if_charge_becomes_airborne(self):
        montage = SamusChargeShotMontage().store()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.SAMUS,
                neutral_b_charge=2,
            ),
            montage,
        )
        self.controls.take_calls()

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.SAMUS_SPECIAL_AIR_N_START,
                character=melee.Character.SAMUS,
                on_ground=False,
                neutral_b_charge=2,
            ),
            Abort("player left the ground while neutral-B charge was active"),
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_link_forward_smash_fluent_followup_uses_first_valid_tick(self):
        montage = LinkForwardSmashMontage(StickReferenceAxis.RIGHT).followup()
        self.assertIs(montage.release_charge(), montage)
        self.start_link_forward_smash(montage)
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=18,
                hitlag_left=3,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=18,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                ("press_button", melee.Button.BUTTON_A),
            ],
        )

        self.assertIs(
            self.tick(
                montage,
                melee.Action(341),
                character=melee.Character.LINK,
                action_frame=1,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertIs(montage.followup(), montage)
        self.assertIs(montage.release_charge(), montage)
        self.assertFalse(montage.can_followup(self.player_state))
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=30,
            ),
            False,
        )
        self.assertEqual(self.controls.take_calls(), [])

    def test_link_forward_smash_uses_final_window_frame_on_first_confirmation(self):
        montage = LinkForwardSmashMontage(StickReferenceAxis.RIGHT).followup()
        hold = self.smash_hold(
            AttackType.RSMASH,
            melee.Action.FSMASH_MID,
            character=melee.Character.LINK,
        )
        self.controls.attack_result = hold
        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.LINK),
            montage,
        )
        self.controls.take_calls()
        self.controls.release_result = AttackFrameData(
            character=melee.Character.LINK,
            action=melee.Action.FSMASH_MID,
            frame_data=self.frame_data,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=1,
            ),
            montage,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=48,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_A)],
        )

    def test_link_forward_smash_uses_young_link_request_window(self):
        montage = LinkForwardSmashMontage(StickReferenceAxis.RIGHT).followup()
        self.start_link_forward_smash(
            montage,
            character=melee.Character.YLINK,
        )

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.YLINK,
                action_frame=18,
            ),
            montage,
        )
        self.assertFalse(montage.can_followup(self.player_state))
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.YLINK,
                action_frame=19,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_A)],
        )

        self.assertIs(
            self.tick(
                montage,
                melee.Action(341),
                character=melee.Character.YLINK,
                action_frame=1,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_link_forward_smash_delays_followup_with_pre_tick_listener(self):
        montage = LinkForwardSmashMontage(StickReferenceAxis.LEFT)
        requested_frames = []

        def delayed_followup(controls, player_state, opponent_state, state):
            del controls, opponent_state, state
            player = player_state.player()
            if player is not None and player.action_frame >= 30 and montage.can_followup(player_state):
                requested_frames.append(player.action_frame)
                montage.followup()
            return PreTickResult.CONTINUE

        montage.add_pre_tick_listener(delayed_followup)
        self.start_link_forward_smash(montage, direction=StickReferenceAxis.LEFT)
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=29,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertEqual(requested_frames, [])

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=30,
            ),
            montage,
        )
        self.assertEqual(requested_frames, [30])
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_A)],
        )

    def test_link_forward_smash_can_followup_covers_full_request_window(self):
        montage = LinkForwardSmashMontage(StickReferenceAxis.RIGHT)
        self.start_link_forward_smash(montage)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=17,
            ),
            montage,
        )
        self.assertFalse(montage.can_followup(self.player_state))
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=18,
            ),
            montage,
        )
        self.assertTrue(montage.can_followup(self.player_state))
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=48,
            ),
            montage,
        )
        self.assertTrue(montage.can_followup(self.player_state))
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=49,
            ),
            True,
        )
        self.assertFalse(montage.can_followup(self.player_state))
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_link_forward_smash_hitlag_preserves_late_followup_window(self):
        montage = LinkForwardSmashMontage(StickReferenceAxis.RIGHT)
        self.start_link_forward_smash(montage)

        for action_frame in range(3, 18):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.FSMASH_MID,
                    character=melee.Character.LINK,
                    action_frame=action_frame,
                ),
                montage,
            )
            self.controls.take_calls()

        for hitlag_left in range(8, 0, -1):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.FSMASH_MID,
                    character=melee.Character.LINK,
                    action_frame=18,
                    hitlag_left=hitlag_left,
                ),
                montage,
            )
            self.controls.take_calls()

        for action_frame in range(18, 48):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.FSMASH_MID,
                    character=melee.Character.LINK,
                    action_frame=action_frame,
                ),
                montage,
            )
            self.controls.take_calls()

        self.assertIs(montage.followup(), montage)
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=48,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",), ("press_button", melee.Button.BUTTON_A)],
        )

    def test_link_forward_smash_rejects_requested_late_followup(self):
        montage = LinkForwardSmashMontage(StickReferenceAxis.RIGHT)
        self.start_link_forward_smash(montage)
        self.assertIs(montage.followup(), montage)
        self.assertEqual(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                character=melee.Character.LINK,
                action_frame=49,
            ),
            Abort("requested follow-up window was missed"),
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",), ("release_all",)])

    def test_link_forward_smash_rejects_other_characters(self):
        montage = LinkForwardSmashMontage(StickReferenceAxis.LEFT)

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.assertEqual(self.controls.take_calls(), [])
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)

    def test_initiate_dash_neutralizes_before_smashing_in_current_movement_direction(
        self,
    ):
        for direction, speed_ground_x_self in (
            (StickReferenceAxis.LEFT, -1.0),
            (StickReferenceAxis.RIGHT, 1.0),
        ):
            with self.subTest(direction=direction):
                montage = InitiateDashMontage(direction)

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.RUNNING,
                        speed_ground_x_self=speed_ground_x_self,
                    ),
                    montage,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.RUN_BRAKE,
                        speed_ground_x_self=0.0,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        (
                            "tilt_stick",
                            direction,
                            0.0,
                            1.0,
                            melee.Button.BUTTON_MAIN,
                        ),
                    ],
                )

                self.assertIs(self.tick(montage, melee.Action.DASHING), True)
                self.assertEqual(self.controls.take_calls(), [])
                self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_initiate_dash_skips_neutral_when_stationary_or_moving_opposite_direction(
        self,
    ):
        for direction, speed_ground_x_self in (
            (StickReferenceAxis.LEFT, 0.0),
            (StickReferenceAxis.LEFT, 1.0),
            (StickReferenceAxis.RIGHT, 0.0),
            (StickReferenceAxis.RIGHT, -1.0),
        ):
            with self.subTest(direction=direction, speed_ground_x_self=speed_ground_x_self):
                montage = InitiateDashMontage(direction)

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.STANDING,
                        speed_ground_x_self=speed_ground_x_self,
                    ),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        (
                            "tilt_stick",
                            direction,
                            0.0,
                            1.0,
                            melee.Button.BUTTON_MAIN,
                        ),
                    ],
                )

                self.assertIs(self.tick(montage, melee.Action.DASHING), True)
                self.assertEqual(self.controls.take_calls(), [])
                self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_initiate_dash_neutralizes_held_stick_while_stationary(self):
        montage = InitiateDashMontage(StickReferenceAxis.RIGHT)

        self.assertIs(
            self.tick(montage, melee.Action.STANDING, main_stick_x=1.0),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

        self.assertIs(
            self.tick(montage, melee.Action.STANDING, main_stick_x=0.5),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.RIGHT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )

        self.assertIs(
            self.tick(montage, melee.Action.DASHING, main_stick_x=1.0),
            True,
        )

    def test_initiate_dash_handoff_leaves_stick_held_for_continuation(self):
        continuation = RecordingMontage()
        montage = InitiateDashMontage(StickReferenceAxis.RIGHT).add_branch(continuation)

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()

        self.assertIs(self.tick(montage, melee.Action.DASHING), continuation)
        self.assertEqual(self.controls.take_calls(), [])
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(continuation.get_montage_state(), MontageState.Active)
        self.assertEqual(continuation.on_tick_calls, 0)

    def test_initiate_dash_waits_until_grounded(self):
        montage = InitiateDashMontage(StickReferenceAxis.RIGHT)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FALLING,
                on_ground=False,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [])
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.RIGHT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Active)

    def test_initiate_dash_waits_until_ground_movement_is_actionable(self):
        montage = InitiateDashMontage(StickReferenceAxis.RIGHT)

        self.assertIs(self.tick(montage, melee.Action.NEUTRAL_ATTACK_1), montage)
        self.assertEqual(self.controls.take_calls(), [])
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.RIGHT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Active)

    def test_initiate_dash_aborts_and_neutralizes_if_player_leaves_ground(self):
        montage = InitiateDashMontage(StickReferenceAxis.LEFT)
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.FALLING,
                on_ground=False,
            ),
            Abort("player left the ground before dashing"),
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)

    def test_initiate_dash_aborts_if_horizontal_smash_does_not_start_dash(self):
        montage = InitiateDashMontage(StickReferenceAxis.RIGHT)
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(montage, melee.Action.STANDING),
            Abort("dash input did not produce DASHING"),
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)

    def test_initiate_dash_allows_one_delayed_result_frame(self):
        montage = InitiateDashMontage(StickReferenceAxis.RIGHT)
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.assertEqual(
            self.controls.take_calls(),
            [
                (
                    "tilt_stick",
                    StickReferenceAxis.RIGHT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                )
            ],
        )

        self.assertIs(self.tick(montage, melee.Action.DASHING), True)
        self.assertEqual(self.controls.take_calls(), [])

    def test_perfect_pivot_reverses_attacks_then_releases_for_each_facing_direction(
        self,
    ):
        for facing in (True, False):
            with self.subTest(facing=facing):
                montage = PerfectPivotMontage(AttackType.LSMASH)

                self.assertIs(
                    self.tick(montage, melee.Action.DASHING, facing=facing),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        ("smash_turn",),
                    ],
                )

                self.assertIs(
                    self.tick(montage, melee.Action.TURNING, facing=not facing),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [("attack", AttackType.LSMASH, None)],
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Active)

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.FSMASH_MID,
                        facing=not facing,
                        hitlag_left=2,
                    ),
                    True,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])
                self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_perfect_pivot_accepts_every_simple_controls_attack_type(self):
        for attack_type in AttackType:
            with self.subTest(attack_type=attack_type):
                montage = PerfectPivotMontage(attack_type)
                self.assertIs(
                    self.tick(montage, melee.Action.DASHING),
                    montage,
                )
                self.controls.take_calls()
                self.assertIs(
                    self.tick(montage, melee.Action.TURNING, facing=False),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [("attack", attack_type, None)],
                )
                self.assertIs(
                    self.tick(montage, melee.Action.STANDING, facing=False),
                    True,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_perfect_pivot_requires_a_grounded_onstage_dash(self):
        for action, on_ground, off_stage in (
            (melee.Action.STANDING, True, False),
            (melee.Action.RUNNING, True, False),
            (melee.Action.DASHING, False, False),
            (melee.Action.DASHING, True, True),
        ):
            with self.subTest(
                action=action,
                on_ground=on_ground,
                off_stage=off_stage,
            ):
                montage = PerfectPivotMontage(AttackType.JAB)
                self.assertIs(
                    self.tick(
                        montage,
                        action,
                        on_ground=on_ground,
                        off_stage=off_stage,
                    ),
                    montage,
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
                self.assertEqual(self.controls.take_calls(), [])

    def test_perfect_pivot_aborts_when_turn_frame_is_missed(self):
        montage = PerfectPivotMontage(AttackType.JAB)
        self.tick(montage, melee.Action.DASHING)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(montage, melee.Action.DASHING),
            Abort("one-frame TURNING attack window was missed"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_perfect_pivot_aborts_when_attack_cannot_start(self):
        montage = PerfectPivotMontage(AttackType.DASH_ATTACK)
        self.controls.attack_result = None
        self.tick(montage, melee.Action.DASHING)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(montage, melee.Action.TURNING, facing=False),
            Abort("requested attack could not start"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(
            self.controls.take_calls(),
            [("attack", AttackType.DASH_ATTACK, None), ("release_all",)],
        )

    def test_smash_turn_jump_reverses_then_finishes_with_jump_held(self):
        for jump_button in (melee.Button.BUTTON_X, melee.Button.BUTTON_Y):
            with self.subTest(jump_button=jump_button):
                montage = SmashTurnJumpMontage(jump_button=jump_button)

                self.assertIs(
                    self.tick(montage, melee.Action.DASHING),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [("release_all",), ("smash_turn",)],
                )

                self.assertIs(
                    self.tick(montage, melee.Action.TURNING, facing=False),
                    montage,
                )
                self.assertEqual(
                    self.controls.take_calls(),
                    [("release_all",), ("press_button", jump_button)],
                )

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.KNEE_BEND,
                        facing=False,
                        on_ground=True,
                    ),
                    True,
                )
                self.assertEqual(self.controls.take_calls(), [])
                self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_smash_turn_jump_hands_held_jump_to_branch_without_ticking_it(self):
        branch = RecordingMontage(results=(True,))
        montage = SmashTurnJumpMontage().add_branch(branch)
        self.tick(montage, melee.Action.DASHING)
        self.controls.take_calls()
        self.tick(montage, melee.Action.TURNING, facing=False)
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.KNEE_BEND,
                facing=False,
                on_ground=True,
            ),
            branch,
        )
        self.assertEqual(self.controls.take_calls(), [])
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(branch.get_montage_state(), MontageState.Active)
        self.assertEqual(branch.on_tick_calls, 0)

    def test_smash_turn_jump_aborts_when_jump_squat_does_not_start(self):
        montage = SmashTurnJumpMontage()
        self.tick(montage, melee.Action.DASHING)
        self.controls.take_calls()
        self.tick(montage, melee.Action.TURNING, facing=False)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(montage, melee.Action.STANDING, facing=False),
            Abort("turn or jump-squat confirmation was missed"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_smash_turn_jump_requires_a_grounded_onstage_dash(self):
        for action, on_ground, off_stage in (
            (melee.Action.STANDING, True, False),
            (melee.Action.RUNNING, True, False),
            (melee.Action.DASHING, False, False),
            (melee.Action.DASHING, True, True),
        ):
            with self.subTest(action=action, on_ground=on_ground, off_stage=off_stage):
                montage = SmashTurnJumpMontage()

                self.assertIs(
                    self.tick(
                        montage,
                        action,
                        on_ground=on_ground,
                        off_stage=off_stage,
                    ),
                    montage,
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
                self.assertEqual(self.controls.take_calls(), [])

    def test_smash_turn_jump_aborts_when_turn_frame_is_missed(self):
        montage = SmashTurnJumpMontage()
        self.tick(montage, melee.Action.DASHING)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(montage, melee.Action.DASHING),
            Abort("turn or jump-squat confirmation was missed"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_smash_turn_jump_validates_jump_button(self):
        for jump_button in (melee.Button.BUTTON_A, melee.Button.BUTTON_L):
            with (
                self.subTest(jump_button=jump_button),
                self.assertRaisesRegex(
                    ValueError,
                    "jump_button",
                ),
            ):
                SmashTurnJumpMontage(jump_button=jump_button)

    def test_multishine_completes_after_second_shine_starts(self):
        montage = MultishineMontage()

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        calls = self.controls.take_calls()
        self.assertIn(("press_button", melee.Button.BUTTON_B), calls)
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.DOWN,
                0.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            calls,
        )
        self.assertEqual(self.requested_stick_coordinates(calls), (0.5, 0.0))

        self.assertIs(
            self.tick(montage, melee.Action.DOWN_B_GROUND),
            montage,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )
        for action_frame in (1, 2):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.KNEE_BEND,
                    action_frame=action_frame,
                ),
                montage,
            )
            self.assertNotIn(
                ("press_button", melee.Button.BUTTON_B),
                self.controls.take_calls(),
            )

        self.assertIs(
            self.tick(montage, melee.Action.KNEE_BEND, action_frame=3),
            montage,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_B),
            self.controls.take_calls(),
        )
        self.assertIs(
            self.tick(montage, melee.Action.DOWN_B_GROUND_START),
            True,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_legacy_multishine_uses_spacie_jump_squat_timing(self):
        for character, jump_squat_frame in (
            (melee.Character.FOX, 3),
            (melee.Character.FALCO, 5),
        ):
            with self.subTest(character=character):
                player = melee.PlayerState(
                    character=character,
                    action=melee.Action.KNEE_BEND,
                    action_frame=jump_squat_frame - 1,
                )
                melee.techskill.multishine(player, self.controls)
                self.assertNotIn(
                    ("press_button", melee.Button.BUTTON_B),
                    self.controls.take_calls(),
                )

                player.action_frame = jump_squat_frame
                melee.techskill.multishine(player, self.controls)
                self.assertIn(
                    ("press_button", melee.Button.BUTTON_B),
                    self.controls.take_calls(),
                )

    def test_multishine_uses_falco_jump_squat_timing(self):
        montage = MultishineMontage()

        self.assertIs(
            self.tick(montage, melee.Action.STANDING, character=melee.Character.FALCO),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_GROUND,
                character=melee.Character.FALCO,
            ),
            montage,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

        for action_frame in range(1, 6):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.KNEE_BEND,
                    character=melee.Character.FALCO,
                    action_frame=action_frame,
                ),
                montage,
            )
            calls = self.controls.take_calls()
            self.assertEqual(
                ("press_button", melee.Button.BUTTON_B) in calls,
                action_frame == 5,
            )

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_AIR_START,
                character=melee.Character.FALCO,
                on_ground=False,
            ),
            True,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_multishine_repeats_until_configured_shine_count(self):
        shine_count = 8
        montage = MultishineMontage(shine_count=shine_count)

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()

        for shine_number in range(1, shine_count + 1):
            with self.subTest(shine_number=shine_number):
                result = self.tick(
                    montage,
                    melee.Action.DOWN_B_GROUND_START,
                    action_frame=4,
                )
                calls = self.controls.take_calls()
                if shine_number == shine_count:
                    self.assertIs(result, True)
                    self.assertNotIn(
                        ("press_button", melee.Button.BUTTON_Y),
                        calls,
                    )
                    continue

                self.assertIs(result, montage)
                self.assertIn(
                    ("press_button", melee.Button.BUTTON_Y),
                    calls,
                )
                for action_frame in (1, 2, 3):
                    self.assertIs(
                        self.tick(
                            montage,
                            melee.Action.KNEE_BEND,
                            action_frame=action_frame,
                        ),
                        montage,
                    )
                    calls = self.controls.take_calls()
                    self.assertEqual(
                        ("press_button", melee.Button.BUTTON_B) in calls,
                        action_frame == 3,
                    )

        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_multishine_continues_when_later_shines_start_in_air(self):
        montage = MultishineMontage(shine_count=3)

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()
        self.assertEqual(
            self.tick(
                montage,
                melee.Action.DOWN_B_GROUND_START,
                action_frame=4,
            ),
            montage,
        )
        self.controls.take_calls()

        for action_frame in (1, 2, 3):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.KNEE_BEND,
                    action_frame=action_frame,
                ),
                montage,
            )
            self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_AIR_START,
                on_ground=False,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Active)
        self.controls.take_calls()
        self.assertIs(
            self.tick(montage, melee.Action.DOWN_B_GROUND),
            montage,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

        for action_frame in (1, 2, 3):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.KNEE_BEND,
                    action_frame=action_frame,
                ),
                montage,
            )
            self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_AIR_START,
                on_ground=False,
            ),
            True,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_multishine_retries_shine_while_standing(self):
        montage = MultishineMontage()
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.assertIn(
            ("press_button", melee.Button.BUTTON_B),
            self.controls.take_calls(),
        )

        self.tick(montage, melee.Action.DOWN_B_GROUND)
        self.controls.take_calls()
        for action_frame in (1, 2, 3):
            self.tick(
                montage,
                melee.Action.KNEE_BEND,
                action_frame=action_frame,
            )
            self.controls.take_calls()

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.assertIn(
            ("press_button", melee.Button.BUTTON_B),
            self.controls.take_calls(),
        )

    def test_multishine_waits_for_jump_cancelable_shine_start_frame(self):
        montage = MultishineMontage()
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertIs(
            self.tick(montage, melee.Action.DOWN_B_GROUND_START, action_frame=3),
            montage,
        )
        self.assertNotIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

        self.assertIs(
            self.tick(montage, melee.Action.DOWN_B_GROUND_START, action_frame=4),
            montage,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

    def test_multishine_does_not_jump_cancel_aerial_shine_start(self):
        montage = MultishineMontage()
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_AIR_START,
                action_frame=4,
                on_ground=False,
            ),
            montage,
        )
        self.assertNotIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

    def test_multishine_jump_cancels_landed_aerial_shine_start(self):
        montage = MultishineMontage()
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_AIR_START,
                action_frame=4,
                on_ground=True,
            ),
            montage,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

    def test_multishine_does_not_jump_cancel_shine_turn(self):
        montage = MultishineMontage()
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.SHINE_TURN,
                action_frame=4,
            ),
            montage,
        )
        self.assertNotIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

    def test_multishine_jumps_from_active_ground_shine_without_ground_flag(self):
        montage = MultishineMontage()
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_GROUND,
                on_ground=False,
            ),
            montage,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

    def test_multishine_validates_shine_count(self):
        for shine_count in (0, 1):
            with (
                self.subTest(shine_count=shine_count),
                self.assertRaisesRegex(
                    ValueError,
                    "shine_count",
                ),
            ):
                MultishineMontage(shine_count=shine_count)

    def test_multishine_waits_for_supported_character_in_standing_state(self):
        montage = MultishineMontage()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.MARTH,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

    def test_multishine_starts_only_when_down_special_is_actionable(self):
        for action, expected in (
            (melee.Action.STANDING, True),
            (melee.Action.WALK_SLOW, True),
            (melee.Action.WALK_MIDDLE, True),
            (melee.Action.WALK_FAST, True),
            (melee.Action.TURNING, True),
            (melee.Action.RUNNING, True),
            (melee.Action.RUN_DIRECT, True),
            (melee.Action.CROUCH_START, True),
            (melee.Action.CROUCHING, True),
            (melee.Action.CROUCH_END, True),
            (melee.Action.EDGE_TEETERING_START, True),
            (melee.Action.EDGE_TEETERING, True),
            (melee.Action.DASHING, False),
            (melee.Action.TURNING_RUN, False),
            (melee.Action.RUN_BRAKE, False),
        ):
            with self.subTest(action=action):
                montage = MultishineMontage()

                self.assertIs(self.tick(montage, action), montage)
                self.assertEqual(
                    montage.get_montage_state(),
                    MontageState.Active if expected else MontageState.Waiting,
                )
                calls = self.controls.take_calls()
                self.assertEqual(
                    ("press_button", melee.Button.BUTTON_B) in calls,
                    expected,
                )

    def test_multishine_waits_during_jump_squat(self):
        montage = MultishineMontage()

        self.assertIs(self.tick(montage, melee.Action.KNEE_BEND), montage)
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

    def test_multishine_continues_through_shine_hitlag(self):
        montage = MultishineMontage()
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        for hitlag_left in range(4, 0, -1):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.DOWN_B_GROUND_START,
                    action_frame=1,
                    hitlag_left=hitlag_left,
                ),
                montage,
            )
            calls = self.controls.take_calls()
            self.assertNotIn(("press_button", melee.Button.BUTTON_Y), calls)
            self.assertIn(("press_button", melee.Button.BUTTON_B), calls)

        for action_frame in (2, 3):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.DOWN_B_GROUND_START,
                    action_frame=action_frame,
                ),
                montage,
            )
            self.assertNotIn(
                ("press_button", melee.Button.BUTTON_Y),
                self.controls.take_calls(),
            )

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_GROUND_START,
                action_frame=4,
            ),
            montage,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

        for action_frame in (1, 2, 3):
            self.assertIs(
                self.tick(montage, melee.Action.KNEE_BEND, action_frame=action_frame),
                montage,
            )
            self.controls.take_calls()

        self.assertIs(
            self.tick(montage, melee.Action.DOWN_B_AIR_START, on_ground=False),
            True,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_multishine_extends_budget_for_each_observed_hit(self):
        montage = MultishineMontage(frame_limit=18, shine_count=3)
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        for hitlag_left in range(4, 0, -1):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.DOWN_B_GROUND_START,
                    action_frame=1,
                    hitlag_left=hitlag_left,
                ),
                montage,
            )
            self.controls.take_calls()
        for action_frame in (2, 3, 4):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.DOWN_B_GROUND_START,
                    action_frame=action_frame,
                ),
                montage,
            )
            self.controls.take_calls()
        for action_frame in (1, 2, 3):
            self.assertIs(
                self.tick(montage, melee.Action.KNEE_BEND, action_frame=action_frame),
                montage,
            )
            self.controls.take_calls()

        for hitlag_left in range(4, 0, -1):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.DOWN_B_AIR_START,
                    action_frame=1,
                    on_ground=False,
                    hitlag_left=hitlag_left,
                ),
                montage,
            )
            self.controls.take_calls()
        for action_frame in (2, 3):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.DOWN_B_AIR_START,
                    action_frame=action_frame,
                    on_ground=False,
                ),
                montage,
            )
            self.controls.take_calls()
        self.assertIs(self.tick(montage, melee.Action.DOWN_B_GROUND), montage)
        self.controls.take_calls()
        for action_frame in (1, 2, 3):
            self.assertIs(
                self.tick(montage, melee.Action.KNEE_BEND, action_frame=action_frame),
                montage,
            )
            self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_AIR_START,
                on_ground=False,
                hitlag_left=4,
            ),
            True,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)

    def test_multishine_holds_reflector_through_followup_shine_hitlag(self):
        montage = MultishineMontage(shine_count=3)
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()
        self.tick(montage, melee.Action.DOWN_B_GROUND_START, action_frame=4)
        self.controls.take_calls()
        for action_frame in (1, 2, 3):
            self.tick(montage, melee.Action.KNEE_BEND, action_frame=action_frame)
            self.controls.take_calls()

        for hitlag_left in (4, 3):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.DOWN_B_AIR_START,
                    on_ground=False,
                    hitlag_left=hitlag_left,
                ),
                montage,
            )
            calls = self.controls.take_calls()
            self.assertIn(("press_button", melee.Button.BUTTON_B), calls)
            self.assertNotIn(("press_button", melee.Button.BUTTON_Y), calls)

    def test_multishine_extends_budget_once_per_hitlag_rise(self):
        for character, peak_hitlag in (
            (melee.Character.FOX, 4),
            (melee.Character.FALCO, 5),
        ):
            with self.subTest(character=character):
                self.setUp()
                montage = MultishineMontage(frame_limit=2)
                self.tick(montage, melee.Action.STANDING, character=character)
                self.controls.take_calls()

                for hitlag_left in range(peak_hitlag, 0, -1):
                    self.assertIs(
                        self.tick(
                            montage,
                            melee.Action.DOWN_B_GROUND_START,
                            character=character,
                            action_frame=1,
                            hitlag_left=hitlag_left,
                        ),
                        montage,
                    )
                    self.controls.take_calls()

                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.DOWN_B_GROUND_START,
                        character=character,
                        action_frame=2,
                    ),
                    montage,
                )
                self.controls.take_calls()
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.DOWN_B_GROUND_START,
                        character=character,
                        action_frame=3,
                    ),
                    False,
                )
                self.assertEqual(montage.get_montage_state(), MontageState.TimedOut)
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_multishine_hitlag_extension_adds_only_new_delta(self):
        montage = MultishineMontage(frame_limit=2)
        self.tick(
            montage,
            melee.Action.STANDING,
            character=melee.Character.FALCO,
        )
        self.controls.take_calls()

        for hitlag_left in (2, 5, 4, 3, 2, 1):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.DOWN_B_GROUND_START,
                    character=melee.Character.FALCO,
                    action_frame=1,
                    hitlag_left=hitlag_left,
                ),
                montage,
            )
            self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DOWN_B_GROUND_START,
                character=melee.Character.FALCO,
                action_frame=2,
            ),
            False,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.TimedOut)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_multishine_holds_reflector_through_nonfinal_hit_states(self):
        for action, on_ground in (
            (melee.Action.REFLECTOR_HIT_GROUND, True),
            (melee.Action.REFLECTOR_HIT_AIR, False),
        ):
            with self.subTest(action=action):
                montage = MultishineMontage()
                self.tick(montage, melee.Action.STANDING)
                self.controls.take_calls()

                self.assertIs(
                    self.tick(montage, action, on_ground=on_ground),
                    montage,
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Active)
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        ("press_button", melee.Button.BUTTON_B),
                    ],
                )

    def test_multishine_waits_neutrally_through_reflector_end_states(self):
        for action, on_ground in (
            (melee.Action.REFLECTOR_END_GROUND, True),
            (melee.Action.REFLECTOR_END_AIR, False),
        ):
            with self.subTest(action=action):
                montage = MultishineMontage()
                self.tick(montage, melee.Action.STANDING)
                self.controls.take_calls()

                self.assertIs(
                    self.tick(montage, action, on_ground=on_ground),
                    montage,
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Active)
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_multishine_reflector_wait_extension_remains_bounded(self):
        montage = MultishineMontage(frame_limit=2)
        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.controls.take_calls()

        for _ in range(77):
            self.assertIs(
                self.tick(montage, melee.Action.REFLECTOR_HIT_GROUND),
                montage,
            )
            self.controls.take_calls()

        self.assertIs(
            self.tick(montage, melee.Action.REFLECTOR_HIT_GROUND),
            False,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.TimedOut)

    def test_multishine_holds_reflector_after_nonfinal_followup_shine(self):
        montage = MultishineMontage(shine_count=3)
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()
        self.tick(montage, melee.Action.DOWN_B_GROUND_START, action_frame=4)
        self.controls.take_calls()
        for action_frame in (1, 2, 3):
            self.tick(montage, melee.Action.KNEE_BEND, action_frame=action_frame)
            self.controls.take_calls()

        self.assertEqual(
            self.tick(montage, melee.Action.REFLECTOR_HIT_GROUND),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                ("press_button", melee.Button.BUTTON_B),
            ],
        )

        self.assertIs(
            self.tick(montage, melee.Action.DOWN_B_GROUND),
            montage,
        )
        self.assertIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

    def test_multishine_finishes_after_final_reflector_hit_animation_resolves(self):
        montage = MultishineMontage()
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()
        self.tick(montage, melee.Action.DOWN_B_GROUND_START, action_frame=4)
        self.controls.take_calls()
        for action_frame in (1, 2, 3):
            self.tick(montage, melee.Action.KNEE_BEND, action_frame=action_frame)
            self.controls.take_calls()

        for action, frame_count in (
            (melee.Action.REFLECTOR_HIT_GROUND, 20),
            (melee.Action.REFLECTOR_END_GROUND, 18),
        ):
            for _ in range(frame_count):
                self.assertIs(self.tick(montage, action), montage)
                self.assertEqual(self.controls.take_calls(), [("release_all",)])

        self.assertIs(self.tick(montage, melee.Action.STANDING), True)
        self.assertEqual(montage.get_montage_state(), MontageState.Finished)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_sword_dance_starts_marth_and_roy_on_ground_or_in_air(self):
        for character in (melee.Character.MARTH, melee.Character.ROY):
            for direction in (StickReferenceAxis.LEFT, StickReferenceAxis.RIGHT):
                for on_ground in (False, True):
                    with self.subTest(
                        character=character,
                        direction=direction,
                        on_ground=on_ground,
                    ):
                        self.setUp()
                        montage = SwordDanceMontage(direction)
                        self.start_sword_dance(
                            montage,
                            direction=direction,
                            character=character,
                            on_ground=on_ground,
                        )

        unsupported = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.assertIs(
            self.tick(unsupported, melee.Action.STANDING),
            unsupported,
        )
        self.assertEqual(unsupported.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

    def test_sword_dance_add_segment_rejects_unavailable_slots(self):
        montage = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.assertTrue(montage.can_add_segment(StickReferenceAxis.DOWN))
        self.assertTrue(montage.add_segment(StickReferenceAxis.DOWN))
        self.assertTrue(montage.add_segment(StickReferenceAxis.DOWN))
        self.assertTrue(montage.add_segment(StickReferenceAxis.UP))
        self.assertFalse(montage.can_add_segment(StickReferenceAxis.RIGHT))
        self.assertFalse(montage.add_segment(StickReferenceAxis.RIGHT))

    def test_sword_dance_supports_every_directional_route(self):
        second_steps = (
            (StickReferenceAxis.UP, melee.Action(350)),
            (StickReferenceAxis.LEFT, melee.Action(351)),
            (StickReferenceAxis.RIGHT, melee.Action(351)),
            (StickReferenceAxis.DOWN, melee.Action(351)),
        )
        fourth_steps = (
            (StickReferenceAxis.UP, melee.Action(355)),
            (StickReferenceAxis.LEFT, melee.Action(356)),
            (StickReferenceAxis.DOWN, melee.Action(357)),
        )
        for character in (melee.Character.MARTH, melee.Character.ROY):
            third_steps = (
                (StickReferenceAxis.UP, melee.Action(352), 17),
                (StickReferenceAxis.RIGHT, melee.Action(353), 15),
                (StickReferenceAxis.DOWN, melee.Action(354), 18 if character is melee.Character.MARTH else 22),
            )
            for second_direction, second_action in second_steps:
                for third_direction, third_action, third_start in third_steps:
                    for fourth_direction, fourth_action in fourth_steps:
                        with self.subTest(
                            character=character,
                            second=second_direction,
                            third=third_direction,
                            fourth=fourth_direction,
                        ):
                            self.setUp()
                            montage = SwordDanceMontage(StickReferenceAxis.RIGHT)
                            self.assertTrue(montage.add_segment(second_direction))
                            self.assertTrue(montage.add_segment(third_direction))
                            self.assertTrue(montage.add_segment(fourth_direction))
                            self.start_sword_dance(montage, character=character)

                            self.assertIs(
                                self.tick(
                                    montage,
                                    melee.Action(349),
                                    character=character,
                                    action_frame=7,
                                ),
                                montage,
                            )
                            self.assertEqual(
                                self.controls.take_calls(),
                                self.sword_dance_input_calls(second_direction),
                            )
                            self.assertIs(
                                self.tick(
                                    montage,
                                    second_action,
                                    character=character,
                                ),
                                montage,
                            )
                            self.assertEqual(self.controls.take_calls(), [("release_all",)])

                            self.assertIs(
                                self.tick(
                                    montage,
                                    second_action,
                                    character=character,
                                    action_frame=16,
                                ),
                                montage,
                            )
                            self.assertEqual(
                                self.controls.take_calls(),
                                self.sword_dance_input_calls(third_direction),
                            )
                            self.assertIs(
                                self.tick(
                                    montage,
                                    third_action,
                                    character=character,
                                ),
                                montage,
                            )
                            self.assertEqual(self.controls.take_calls(), [("release_all",)])

                            self.assertIs(
                                self.tick(
                                    montage,
                                    third_action,
                                    character=character,
                                    action_frame=third_start,
                                ),
                                montage,
                            )
                            self.assertEqual(
                                self.controls.take_calls(),
                                self.sword_dance_input_calls(fourth_direction),
                            )
                            self.assertIs(
                                self.tick(
                                    montage,
                                    fourth_action,
                                    character=character,
                                ),
                                True,
                            )
                            self.assertEqual(self.controls.take_calls(), [("release_all",)])
                            self.assertFalse(montage.add_segment(StickReferenceAxis.UP))

    def test_sword_dance_accepts_ground_air_transitions(self):
        montage = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.assertTrue(montage.add_segment(StickReferenceAxis.UP))
        self.assertTrue(montage.add_segment(StickReferenceAxis.DOWN))
        self.assertTrue(montage.add_segment(StickReferenceAxis.RIGHT))
        self.start_sword_dance(montage)

        self.assertIs(
            self.tick(
                montage,
                melee.Action(349),
                character=melee.Character.MARTH,
                action_frame=7,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action(359),
                character=melee.Character.MARTH,
                on_ground=False,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action(359),
                character=melee.Character.MARTH,
                action_frame=16,
                on_ground=False,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action(354),
                character=melee.Character.MARTH,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action(354),
                character=melee.Character.MARTH,
                action_frame=18,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action(365),
                character=melee.Character.MARTH,
                on_ground=False,
            ),
            True,
        )

    def test_sword_dance_allows_reactive_segments_and_closes_at_deadline(self):
        montage = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.start_sword_dance(montage)
        self.assertIs(
            self.tick(
                montage,
                melee.Action(349),
                character=melee.Character.MARTH,
                action_frame=6,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertTrue(montage.add_segment(StickReferenceAxis.UP))
        self.assertIs(
            self.tick(
                montage,
                melee.Action(349),
                character=melee.Character.MARTH,
                action_frame=7,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            self.sword_dance_input_calls(StickReferenceAxis.UP),
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action(350),
                character=melee.Character.MARTH,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertTrue(montage.add_segment(StickReferenceAxis.DOWN))
        self.assertIs(
            self.tick(
                montage,
                melee.Action(350),
                character=melee.Character.MARTH,
                action_frame=16,
            ),
            montage,
        )

        self.setUp()
        closed = SwordDanceMontage(StickReferenceAxis.LEFT)
        self.start_sword_dance(
            closed,
            direction=StickReferenceAxis.LEFT,
            character=melee.Character.ROY,
        )
        self.assertIs(
            self.tick(
                closed,
                melee.Action(349),
                character=melee.Character.ROY,
                action_frame=26,
            ),
            True,
        )
        self.assertFalse(closed.add_segment(StickReferenceAxis.UP))

    def sword_dance_at_step(self, character, motion, air):
        montage = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.start_sword_dance(montage, character=character, on_ground=not air)
        route = {
            350: StickReferenceAxis.UP,
            351: StickReferenceAxis.RIGHT,
            352: StickReferenceAxis.UP,
            353: StickReferenceAxis.RIGHT,
            354: StickReferenceAxis.DOWN,
        }
        steps = [351] if motion >= 352 else []
        if motion != 349:
            steps.append(motion)
        current = 349
        for target in steps:
            self.assertTrue(montage.add_segment(route[target]))
            for action, frame in ((current, 20), (target, 1)):
                result = self.tick(
                    montage,
                    melee.Action(action + (9 if air else 0)),
                    character=character,
                    action_frame=frame,
                    on_ground=not air,
                )
                self.assertIs(result, montage)
            self.assertEqual(
                self.controls.take_calls(), [*self.sword_dance_input_calls(route[target]), ("release_all",)]
            )
            current = target
        return montage

    def test_sword_dance_request_boundaries(self):
        side = StickReferenceAxis.RIGHT
        neutral = [("release_all",)]
        for character in (melee.Character.MARTH, melee.Character.ROY):
            down = 18 if character is melee.Character.MARTH else 22
            windows = ((7, 25), (16, 31), (16, 32), (17, 37), (15, 36), (down, 34))
            for motion, (first, last) in enumerate(windows, 349):
                for air in (False, True):
                    action = melee.Action(motion + (9 if air else 0))
                    with self.subTest(character=character, action=action, boundary="queued"):
                        self.setUp()
                        montage = self.sword_dance_at_step(character, motion, air)
                        self.assertTrue(montage.add_segment(side))
                        for frame in (first - 1, first):
                            result = self.tick(
                                montage,
                                action,
                                character=character,
                                action_frame=frame,
                                on_ground=not air,
                            )
                            self.assertIs(result, montage)
                            expected = neutral if frame < first else self.sword_dance_input_calls(side)
                            self.assertEqual(self.controls.take_calls(), expected)
                    for frame in (last, last + 1):
                        with self.subTest(character=character, action=action, boundary="reactive", frame=frame):
                            self.setUp()
                            montage = self.sword_dance_at_step(character, motion, air)
                            observed = []
                            self.add_sword_dance_segment_on_pre_tick(montage, side, observed)
                            result = self.tick(
                                montage,
                                action,
                                character=character,
                                action_frame=frame,
                                on_ground=not air,
                            )
                            self.assertEqual(observed, [frame == last])
                            self.assertIs(result, montage if frame == last else True)
                            expected = self.sword_dance_input_calls(side) if frame == last else neutral
                            self.assertEqual(self.controls.take_calls(), expected)

    def test_sword_dance_delays_followup_during_hitlag(self):
        montage = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.assertTrue(montage.add_segment(StickReferenceAxis.UP))
        self.start_sword_dance(montage)
        self.assertIs(
            self.tick(
                montage,
                melee.Action(349),
                character=melee.Character.MARTH,
                action_frame=7,
                hitlag_left=2,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertIs(
            self.tick(
                montage,
                melee.Action(349),
                character=melee.Character.MARTH,
                action_frame=7,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            self.sword_dance_input_calls(StickReferenceAxis.UP),
        )

    def test_sword_dance_aborts_missed_or_wrong_transitions(self):
        interrupted = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.assertTrue(interrupted.add_segment(StickReferenceAxis.UP))
        self.start_sword_dance(interrupted)
        self.assertEqual(
            self.tick(
                interrupted,
                melee.Action.DAMAGE_HIGH_1,
                character=melee.Character.MARTH,
                hitstun_frames_left=8,
            ),
            Abort("player was interrupted"),
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertFalse(interrupted.add_segment(StickReferenceAxis.RIGHT))

        self.setUp()
        missed = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.assertTrue(missed.add_segment(StickReferenceAxis.UP))
        self.start_sword_dance(missed)
        self.assertEqual(
            self.tick(
                missed,
                melee.Action(349),
                character=melee.Character.MARTH,
                action_frame=26,
            ),
            Abort("queued Sword Dance segment missed its input window"),
        )

        self.setUp()
        wrong = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.assertTrue(wrong.add_segment(StickReferenceAxis.UP))
        self.start_sword_dance(wrong)
        self.assertIs(
            self.tick(
                wrong,
                melee.Action(349),
                character=melee.Character.MARTH,
                action_frame=7,
            ),
            wrong,
        )
        self.controls.take_calls()
        self.assertEqual(
            self.tick(
                wrong,
                melee.Action(351),
                character=melee.Character.MARTH,
            ),
            Abort("Sword Dance entered the wrong directional segment"),
        )

    def test_sword_dance_aborts_character_change_and_failed_startup(self):
        changed = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.start_sword_dance(changed)
        self.assertEqual(
            self.tick(
                changed,
                melee.Action(349),
                character=melee.Character.ROY,
            ),
            Abort("player character changed"),
        )

        self.setUp()
        failed = SwordDanceMontage(StickReferenceAxis.RIGHT)
        self.assertIs(
            self.tick(
                failed,
                melee.Action.STANDING,
                character=melee.Character.MARTH,
            ),
            failed,
        )
        self.controls.take_calls()
        for _ in range(3):
            self.assertIs(
                self.tick(
                    failed,
                    melee.Action.STANDING,
                    character=melee.Character.MARTH,
                ),
                failed,
            )
            self.controls.take_calls()
        self.assertEqual(
            self.tick(
                failed,
                melee.Action.STANDING,
                character=melee.Character.MARTH,
            ),
            Abort("Sword Dance did not start"),
        )

    def test_quick_attack_starts_pikachu_and_pichu_in_arbitrary_directions(self):
        direction = QuickAttackDirection(StickReferenceAxis.UP, -37.5)
        for character, action, on_ground in (
            (melee.Character.PIKACHU, melee.Action.STANDING, True),
            (melee.Character.PICHU, melee.Action.FALLING, False),
        ):
            with self.subTest(character=character):
                self.setUp()
                montage = QuickAttackMontage(direction)

                self.assertIs(
                    self.tick(
                        montage,
                        action,
                        character=character,
                        on_ground=on_ground,
                    ),
                    montage,
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Active)
                self.assertEqual(
                    self.controls.take_calls(),
                    [
                        ("release_all",),
                        (
                            "tilt_stick",
                            StickReferenceAxis.UP,
                            0.0,
                            1.0,
                            melee.Button.BUTTON_MAIN,
                        ),
                        ("press_button", melee.Button.BUTTON_B),
                    ],
                )

    def test_quick_attack_waits_for_supported_action_and_character(self):
        direction = QuickAttackDirection(StickReferenceAxis.UP)
        for character, action in (
            (melee.Character.FOX, melee.Action.STANDING),
            (melee.Character.PIKACHU, melee.Action.DAMAGE_HIGH_1),
        ):
            with self.subTest(character=character, action=action):
                montage = QuickAttackMontage(direction)
                self.assertIs(
                    self.tick(montage, action, character=character),
                    montage,
                )
                self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
                self.assertEqual(self.controls.take_calls(), [])

    def test_quick_attack_single_segment_closes_reactive_window(self):
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.RIGHT, 25.0))
        self.assertTrue(montage.can_add_segment())
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_START0,
            character=melee.Character.PIKACHU,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.RIGHT,
                    25.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_START1,
                character=melee.Character.PIKACHU,
            ),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertTrue(montage.can_add_segment())

        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=8,
            ),
            montage,
        )
        self.assertFalse(montage.can_add_segment())
        self.assertIs(
            montage.add_segment(QuickAttackDirection(StickReferenceAxis.LEFT)),
            montage,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=9,
            ),
            True,
        )

    def test_quick_attack_accepts_first_segment_hidden_by_terrain_collision(self):
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.DOWN))
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_START0,
            character=melee.Character.PIKACHU,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=1,
            ),
            montage,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=9,
            ),
            True,
        )

    def test_quick_attack_adds_second_segment_during_first_travel(self):
        second = QuickAttackDirection(StickReferenceAxis.LEFT, -22.0)
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.UP))
        self.tick(
            montage,
            melee.Action.FALLING,
            character=melee.Character.PICHU,
            on_ground=False,
        )
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PICHU_SPECIAL_AIR_HI_START0,
            character=melee.Character.PICHU,
            on_ground=False,
        )
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PICHU_SPECIAL_AIR_HI_START1,
            character=melee.Character.PICHU,
            on_ground=False,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

        self.assertIs(montage.add_segment(second), montage)
        self.assertFalse(montage.can_add_segment())
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PICHU_SPECIAL_AIR_HI_START1,
                character=melee.Character.PICHU,
                on_ground=False,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.LEFT,
                    -22.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )
        self.tick(
            montage,
            melee.Action.PICHU_SPECIAL_AIR_HI_END,
            character=melee.Character.PICHU,
            action_frame=8,
            on_ground=False,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PICHU_SPECIAL_AIR_HI_START1,
                character=melee.Character.PICHU,
                on_ground=False,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_quick_attack_accepts_second_segment_at_last_reliable_input_frame(self):
        second = QuickAttackDirection(StickReferenceAxis.DOWN, 45.0)
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.RIGHT))
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_START1,
            character=melee.Character.PIKACHU,
        )
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_END,
            character=melee.Character.PIKACHU,
            action_frame=6,
        )
        self.controls.take_calls()

        self.assertTrue(montage.can_add_segment())
        montage.add_segment(second)
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=7,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.DOWN,
                    45.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )
        self.assertFalse(montage.can_add_segment())
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_START1,
                character=melee.Character.PIKACHU,
            ),
            True,
        )

    def test_quick_attack_accepts_second_segment_hidden_by_terrain_collision(self):
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.UP)).add_segment(
            QuickAttackDirection(StickReferenceAxis.DOWN)
        )
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_END,
            character=melee.Character.PIKACHU,
            action_frame=1,
        )
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_END,
            character=melee.Character.PIKACHU,
            action_frame=7,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=0,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_quick_attack_keeps_last_input_frame_open_during_hitlag(self):
        second = QuickAttackDirection(StickReferenceAxis.LEFT)
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.UP))
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_START1,
            character=melee.Character.PIKACHU,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=7,
            ),
            montage,
        )
        self.assertFalse(montage.can_add_segment())
        self.controls.take_calls()

        observed_windows = []

        def add_second_during_hitlag(controls, player_state, opponent_state, state):
            del controls, player_state, opponent_state, state
            observed_windows.append(montage.can_add_segment())
            if montage.can_add_segment():
                montage.add_segment(second)
            return PreTickResult.CONTINUE

        montage.add_pre_tick_listener(add_second_during_hitlag)
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=8,
                hitlag_left=2,
            ),
            montage,
        )
        self.assertEqual(observed_windows, [True])
        self.assertFalse(montage.can_add_segment())
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=8,
                hitlag_left=1,
            ),
            montage,
        )
        self.assertFalse(montage.can_add_segment())
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_START1,
                character=melee.Character.PIKACHU,
            ),
            True,
        )

    def test_quick_attack_keeps_frame8_closed_without_hitlag(self):
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.UP))
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_START1,
            character=melee.Character.PIKACHU,
        )
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_END,
            character=melee.Character.PIKACHU,
            action_frame=7,
        )
        self.controls.take_calls()

        observed_windows = []

        def try_late_segment(controls, player_state, opponent_state, state):
            del controls, player_state, opponent_state, state
            observed_windows.append(montage.can_add_segment())
            if montage.can_add_segment():
                montage.add_segment(QuickAttackDirection(StickReferenceAxis.LEFT))
            return PreTickResult.CONTINUE

        montage.add_pre_tick_listener(try_late_segment)
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=8,
            ),
            montage,
        )
        self.assertEqual(observed_windows, [False])
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_HI_END,
                character=melee.Character.PIKACHU,
                action_frame=9,
            ),
            True,
        )

    def test_quick_attack_first_added_segment_wins(self):
        first = QuickAttackDirection(StickReferenceAxis.LEFT)
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.UP))
        self.assertIs(montage.add_segment(first), montage)
        self.assertIs(
            montage.add_segment(QuickAttackDirection(StickReferenceAxis.RIGHT)),
            montage,
        )
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_START1,
            character=melee.Character.PIKACHU,
        )
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.LEFT,
                0.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            self.controls.take_calls(),
        )

    def test_quick_attack_aborts_when_requested_second_segment_is_rejected(self):
        direction = QuickAttackDirection(StickReferenceAxis.UP)
        montage = QuickAttackMontage(direction).add_segment(direction)
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_START1,
            character=melee.Character.PIKACHU,
        )
        self.controls.take_calls()
        self.tick(
            montage,
            melee.Action.PIKACHU_SPECIAL_HI_END,
            character=melee.Character.PIKACHU,
            action_frame=8,
        )
        self.controls.take_calls()

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.DEAD_FALL,
                character=melee.Character.PIKACHU,
                on_ground=False,
            ),
            Abort("second Quick Attack segment did not start"),
        )

    def test_quick_attack_completes_on_ledge_and_ignores_attacker_hitlag(self):
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.UP)).add_segment(
            QuickAttackDirection(StickReferenceAxis.RIGHT)
        )
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.PIKACHU_SPECIAL_AIR_HI_START1,
                character=melee.Character.PIKACHU,
                hitlag_left=4,
                on_ground=False,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.EDGE_CATCHING,
                character=melee.Character.PIKACHU,
                on_ground=False,
            ),
            True,
        )

    def test_quick_attack_completes_when_startup_grabs_ledge(self):
        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.UP))
        self.tick(
            montage,
            melee.Action.FALLING,
            character=melee.Character.PIKACHU,
            on_ground=False,
        )
        self.controls.take_calls()

        self.assertIs(
            self.tick(
                montage,
                melee.Action.EDGE_CATCHING,
                character=melee.Character.PIKACHU,
                on_ground=False,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_quick_attack_rejects_nonfinite_direction_and_character_change(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            QuickAttackDirection(StickReferenceAxis.UP, math.nan)

        montage = QuickAttackMontage(QuickAttackDirection(StickReferenceAxis.UP))
        self.tick(montage, melee.Action.STANDING, character=melee.Character.PIKACHU)
        self.controls.take_calls()
        self.assertEqual(
            self.tick(
                montage,
                melee.Action.PICHU_SPECIAL_HI_START0,
                character=melee.Character.PICHU,
            ),
            Abort("player character changed"),
        )

    def test_sdi_alternates_diagonals_then_uses_c_stick_asdi(self):
        montage = SDIMontage(StickReferenceAxis.RIGHT)

        for hitlag_left, expected_angle in ((4, 45.0), (3, -45.0), (2, 45.0)):
            with self.subTest(hitlag_left=hitlag_left):
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.DAMAGE_HIGH_1,
                        hitlag_left=hitlag_left,
                        hitstun_frames_left=8,
                    ),
                    montage,
                )
                calls = self.controls.take_calls()
                self.assertEqual(
                    calls,
                    [
                        ("release_all",),
                        (
                            "tilt_stick",
                            StickReferenceAxis.RIGHT,
                            expected_angle,
                            1.0,
                            melee.Button.BUTTON_MAIN,
                        ),
                    ],
                )
                pulse_x, _ = self.requested_stick_coordinates(calls)
                self.assertGreater(pulse_x, 0.5)

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.DAMAGE_HIGH_1,
                hitlag_left=1,
                hitstun_frames_left=8,
            ),
            montage,
        )
        calls = self.controls.take_calls()
        self.assertEqual(
            calls,
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.RIGHT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_C,
                ),
            ],
        )
        self.assertEqual(
            self.requested_stick_coordinates(
                calls,
                stick=melee.Button.BUTTON_C,
            ),
            (1.0, 0.5),
        )
        self.assertEqual(
            self.tick(
                montage,
                melee.Action.DAMAGE_HIGH_1,
                hitstun_frames_left=7,
            ),
            True,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_sdi_pulses_toward_every_requested_cardinal(self):
        cases = (
            (StickReferenceAxis.UP, 1, 1.0),
            (StickReferenceAxis.RIGHT, 0, 1.0),
            (StickReferenceAxis.DOWN, 1, -1.0),
            (StickReferenceAxis.LEFT, 0, -1.0),
        )
        for direction, component_index, expected_sign in cases:
            with self.subTest(direction=direction):
                montage = SDIMontage(direction)
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.DAMAGE_HIGH_1,
                        hitlag_left=3,
                        hitstun_frames_left=5,
                    ),
                    montage,
                )
                coordinates = self.requested_stick_coordinates(self.controls.take_calls())
                requested_component = coordinates[component_index] - 0.5
                self.assertGreater(expected_sign * requested_component, 0.0)

    def test_sdi_waits_during_attacker_hitlag(self):
        montage = SDIMontage(StickReferenceAxis.LEFT)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.FSMASH_MID,
                hitlag_left=4,
                hitstun_frames_left=1,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

    def test_sdi_starts_for_non_flinching_defender_hitlag(self):
        montage = SDIMontage(StickReferenceAxis.RIGHT)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                hitlag_left=3,
                is_defender_in_hitlag=True,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Active)
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.RIGHT,
                45.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            self.controls.take_calls(),
        )

    def test_sdi_starts_for_horizontal_shield_stun_without_hitstun(self):
        montage = SDIMontage(StickReferenceAxis.RIGHT)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.SHIELD_STUN,
                hitlag_left=2,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Active)
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.RIGHT,
                0.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            self.controls.take_calls(),
        )

    def test_sdi_starts_for_powershield_hitlag(self):
        montage = SDIMontage(StickReferenceAxis.LEFT)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.SHIELD_REFLECT,
                hitlag_left=2,
                is_powershield=True,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Active)
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.LEFT,
                0.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            self.controls.take_calls(),
        )

    def test_sdi_shield_pulses_return_to_neutral(self):
        montage = SDIMontage(StickReferenceAxis.LEFT)

        expected_calls = (
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.LEFT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
            [("release_all",)],
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.LEFT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )
        for hitlag_left, calls in zip((4, 3, 2), expected_calls, strict=True):
            with self.subTest(hitlag_left=hitlag_left):
                self.assertIs(
                    self.tick(
                        montage,
                        melee.Action.SHIELD_STUN,
                        hitlag_left=hitlag_left,
                    ),
                    montage,
                )
                self.assertEqual(self.controls.take_calls(), calls)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.SHIELD_STUN,
                hitlag_left=1,
            ),
            montage,
        )
        self.assertEqual(
            self.controls.take_calls(),
            [
                ("release_all",),
                (
                    "tilt_stick",
                    StickReferenceAxis.LEFT,
                    0.0,
                    1.0,
                    melee.Button.BUTTON_MAIN,
                ),
            ],
        )

    def test_sdi_waits_for_vertical_shield_direction(self):
        montage = SDIMontage(StickReferenceAxis.UP)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.SHIELD_STUN,
                hitlag_left=3,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DAMAGE_HIGH_1,
                hitlag_left=2,
                hitstun_frames_left=4,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Active)

    def test_sdi_waits_during_grab_victim_hitlag(self):
        montage = SDIMontage(StickReferenceAxis.RIGHT)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.GRAB_PUMMELED,
                hitlag_left=3,
                is_defender_in_hitlag=True,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

    def test_sdi_can_start_on_final_hitlag_frame_for_asdi(self):
        montage = SDIMontage(StickReferenceAxis.DOWN)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.DAMAGE_HIGH_1,
                hitlag_left=1,
                hitstun_frames_left=4,
            ),
            montage,
        )
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.DOWN,
                0.0,
                1.0,
                melee.Button.BUTTON_C,
            ),
            self.controls.take_calls(),
        )

    def test_sdi_aborts_if_character_changes_during_hitlag(self):
        montage = SDIMontage(StickReferenceAxis.RIGHT)
        self.tick(
            montage,
            melee.Action.DAMAGE_HIGH_1,
            character=melee.Character.ZELDA,
            hitlag_left=3,
            hitstun_frames_left=5,
        )
        self.controls.take_calls()

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.DAMAGE_HIGH_1,
                character=melee.Character.SHEIK,
                hitlag_left=2,
                hitstun_frames_left=5,
            ),
            Abort("player character changed"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_sdi_aborts_if_stock_changes_during_hitlag(self):
        montage = SDIMontage(StickReferenceAxis.RIGHT)
        self.tick(
            montage,
            melee.Action.DAMAGE_HIGH_1,
            hitlag_left=3,
            hitstun_frames_left=5,
            stock=4,
        )
        self.controls.take_calls()

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.DAMAGE_HIGH_1,
                hitlag_left=2,
                hitstun_frames_left=5,
                stock=3,
            ),
            Abort("player stock changed"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_sdi_aborts_if_player_dies_during_hitlag(self):
        montage = SDIMontage(StickReferenceAxis.RIGHT)
        self.tick(
            montage,
            melee.Action.DAMAGE_HIGH_1,
            hitlag_left=3,
            hitstun_frames_left=5,
        )
        self.controls.take_calls()

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.DEAD_FLY,
                hitlag_left=2,
                hitstun_frames_left=5,
            ),
            Abort("player entered a death action"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_wavedash_airdodges_on_final_fox_jump_squat_frame(self):
        montage = WavedashMontage(WavedashDirection.Right, angle_degrees=45.0)

        self.assertIs(self.tick(montage, melee.Action.STANDING), montage)
        self.assertIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )
        for action_frame in (1, 2):
            self.assertIs(
                self.tick(
                    montage,
                    melee.Action.KNEE_BEND,
                    action_frame=action_frame,
                ),
                montage,
            )
            self.assertNotIn(
                ("press_button", melee.Button.BUTTON_L),
                self.controls.take_calls(),
            )

        self.assertIs(
            self.tick(montage, melee.Action.KNEE_BEND, action_frame=3),
            montage,
        )
        calls = self.controls.take_calls()
        self.assertIn(("press_button", melee.Button.BUTTON_L), calls)
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.RIGHT,
                -45.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            calls,
        )
        right_x, right_y = self.requested_stick_coordinates(calls)
        self.assertGreater(right_x, 0.5)
        self.assertLess(right_y, 0.5)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.AIRDODGE,
                on_ground=False,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(montage, melee.Action.LANDING_SPECIAL),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(self.tick(montage, melee.Action.STANDING), True)

    def test_wavedash_reaches_the_last_parsed_peach_and_zelda_squat_frame(self) -> None:
        stream = CounterStream()
        for character, duration in ((melee.Character.PEACH, 5), (melee.Character.ZELDA, 6)):
            with self.subTest(character=character):
                montage = WavedashMontage(WavedashDirection.Left, angle_degrees=45.0)
                self.assertIs(self.tick(montage, melee.Action.STANDING, character=character), montage)
                self.controls.take_calls()
                for raw in range(duration):
                    player = stream.step(character.value, melee.Action.KNEE_BEND.value, raw)
                    self.assertIs(
                        self.tick(montage, player.action, character=character, action_frame=player.action_frame),
                        montage,
                    )
                    self.assertEqual(
                        ("press_button", melee.Button.BUTTON_L) in self.controls.take_calls(),
                        raw == duration - 1,
                    )

    def test_wavedash_uses_falcos_fifth_jump_squat_frame(self):
        montage = WavedashMontage(WavedashDirection.Left, angle_degrees=45.0)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.STANDING,
                character=melee.Character.FALCO,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.KNEE_BEND,
                character=melee.Character.FALCO,
                action_frame=4,
            ),
            montage,
        )
        self.assertNotIn(
            ("press_button", melee.Button.BUTTON_L),
            self.controls.take_calls(),
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.KNEE_BEND,
                character=melee.Character.FALCO,
                action_frame=5,
            ),
            montage,
        )
        calls = self.controls.take_calls()
        self.assertIn(("press_button", melee.Button.BUTTON_L), calls)
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.LEFT,
                45.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            calls,
        )
        left_x, left_y = self.requested_stick_coordinates(calls)
        self.assertLess(left_x, 0.5)
        self.assertLess(left_y, 0.5)

    def test_wavedash_requires_special_landing(self):
        montage = WavedashMontage(WavedashDirection.Right, angle_degrees=45.0)
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()
        self.tick(montage, melee.Action.KNEE_BEND, action_frame=3)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(montage, melee.Action.LANDING),
            Abort("air dodge did not begin"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)

    def test_wavedash_waits_in_normal_landing_lag(self):
        montage = WavedashMontage(WavedashDirection.Right, angle_degrees=45.0)

        self.assertIs(self.tick(montage, melee.Action.LANDING), montage)
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

    def test_wavedash_aborts_after_missing_jump_squat(self):
        montage = WavedashMontage(WavedashDirection.Right, angle_degrees=45.0)
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.JUMPING_ARIAL_FORWARD,
                on_ground=False,
            ),
            Abort("jump squat did not begin"),
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Aborted)
        self.assertNotIn(
            ("press_button", melee.Button.BUTTON_Y),
            self.controls.take_calls(),
        )

    def test_wavedash_validates_angle_and_buttons(self):
        with self.assertRaises(TypeError):
            WavedashMontage(WavedashDirection.Right)
        for angle in (math.nan, 16.84, 90.1):
            with self.subTest(angle=angle), self.assertRaises(ValueError):
                WavedashMontage(
                    WavedashDirection.Right,
                    angle_degrees=angle,
                )
        with self.assertRaisesRegex(ValueError, "jump_button"):
            WavedashMontage(
                WavedashDirection.Right,
                angle_degrees=45.0,
                jump_button=melee.Button.BUTTON_A,
            )
        with self.assertRaisesRegex(ValueError, "dodge_button"):
            WavedashMontage(
                WavedashDirection.Right,
                angle_degrees=45.0,
                dodge_button=melee.Button.BUTTON_Z,
            )

    def test_wavedash_clamps_boundary_roundoff_inward(self):
        self.assertEqual(WAVEDASH_MIN_ANGLE_DEGREES, 17.1)
        minimum_safe = math.nextafter(
            WAVEDASH_MIN_ANGLE_DEGREES,
            WAVEDASH_MAX_ANGLE_DEGREES,
        )
        maximum_safe = math.nextafter(
            WAVEDASH_MAX_ANGLE_DEGREES,
            WAVEDASH_MIN_ANGLE_DEGREES,
        )
        minimum_roundoff = math.nextafter(
            WAVEDASH_MIN_ANGLE_DEGREES,
            -math.inf,
        )
        maximum_roundoff = math.nextafter(
            WAVEDASH_MAX_ANGLE_DEGREES,
            math.inf,
        )

        for requested in (minimum_roundoff, WAVEDASH_MIN_ANGLE_DEGREES):
            with self.subTest(requested=requested):
                self.assertEqual(clamp_wavedash_angle(requested), minimum_safe)
        for requested in (WAVEDASH_MAX_ANGLE_DEGREES, maximum_roundoff):
            with self.subTest(requested=requested):
                self.assertEqual(clamp_wavedash_angle(requested), maximum_safe)

        below_roundoff = math.nextafter(minimum_roundoff, -math.inf)
        above_roundoff = math.nextafter(maximum_roundoff, math.inf)
        for requested in (below_roundoff, above_roundoff):
            with (
                self.subTest(requested=requested),
                self.assertRaisesRegex(ValueError, "between 17.1 and 90"),
            ):
                clamp_wavedash_angle(requested)

    def test_wavedash_uses_clamped_minimum_angle(self):
        minimum_roundoff = math.nextafter(
            WAVEDASH_MIN_ANGLE_DEGREES,
            -math.inf,
        )
        expected = math.nextafter(
            WAVEDASH_MIN_ANGLE_DEGREES,
            WAVEDASH_MAX_ANGLE_DEGREES,
        )
        montage = WavedashMontage(
            WavedashDirection.Right,
            angle_degrees=minimum_roundoff,
        )
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertIs(
            self.tick(montage, melee.Action.KNEE_BEND, action_frame=3),
            montage,
        )
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.RIGHT,
                -expected,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            self.controls.take_calls(),
        )

    def test_wavedash_aborts_and_neutralizes_when_hit(self):
        montage = WavedashMontage(WavedashDirection.Right, angle_degrees=45.0)
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.DAMAGE_HIGH_1,
                on_ground=False,
                hitstun_frames_left=8,
            ),
            Abort("player was interrupted"),
        )
        self.assertEqual(
            self.controls.take_calls(),
            [("release_all",)],
        )

    def test_wavedash_aborts_during_hitlag(self):
        montage = WavedashMontage(WavedashDirection.Right, angle_degrees=45.0)
        self.tick(montage, melee.Action.STANDING)
        self.controls.take_calls()

        self.assertEqual(
            self.tick(
                montage,
                melee.Action.KNEE_BEND,
                hitlag_left=2,
            ),
            Abort("player was interrupted"),
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_ledgedash_releases_away_and_airdodges_inward_after_clearance(self):
        with self.assertRaises(TypeError):
            LedgedashMontage()
        montage = LedgedashMontage(angle_degrees=45.0)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.EDGE_CATCHING,
                on_ground=False,
                off_stage=True,
                jumps_left=1,
                position_x=70.0,
                facing=False,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(
            self.tick(
                montage,
                melee.Action.EDGE_HANGING,
                on_ground=False,
                off_stage=True,
                jumps_left=1,
                position_x=70.0,
                facing=False,
            ),
            montage,
        )
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.RIGHT,
                0.0,
                1.0,
                melee.Button.BUTTON_C,
            ),
            self.controls.take_calls(),
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FALLING,
                on_ground=False,
                off_stage=True,
                jumps_left=1,
                position_x=70.0,
                facing=False,
            ),
            montage,
        )
        calls = self.controls.take_calls()
        self.assertIn(("press_button", melee.Button.BUTTON_Y), calls)
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.LEFT,
                0.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            calls,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.JUMPING_ARIAL_FORWARD,
                on_ground=False,
                off_stage=True,
                jumps_left=0,
                position_x=69.0,
                position_y=0.1,
                ecb_bottom_y=0.0,
                facing=False,
            ),
            montage,
        )
        calls = self.controls.take_calls()
        self.assertIn(("release_all",), calls)
        self.assertNotIn(("press_button", melee.Button.BUTTON_Y), calls)
        self.assertNotIn(
            ("press_button", melee.Button.BUTTON_L),
            calls,
        )
        self.assertIs(
            self.tick(
                montage,
                melee.Action.FALLING,
                on_ground=False,
                off_stage=True,
                jumps_left=0,
                position_x=68.0,
                position_y=0.5,
                ecb_bottom_y=0.0,
                facing=False,
            ),
            montage,
        )
        calls = self.controls.take_calls()
        self.assertNotIn(("press_button", melee.Button.BUTTON_Y), calls)
        self.assertIn(("press_button", melee.Button.BUTTON_L), calls)
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.LEFT,
                45.0,
                1.0,
                melee.Button.BUTTON_MAIN,
            ),
            calls,
        )
        ledgedash_x, ledgedash_y = self.requested_stick_coordinates(calls)
        self.assertLess(ledgedash_x, 0.5)
        self.assertLess(ledgedash_y, 0.5)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.LANDING_SPECIAL,
                off_stage=False,
            ),
            montage,
        )
        self.controls.take_calls()
        self.assertIs(self.tick(montage, melee.Action.STANDING), True)

    def test_ledgedash_optional_jump_delay_requires_elapsed_frames_and_clearance(self):
        montage = LedgedashMontage(angle_degrees=45.0, minimum_jump_frames=3)
        ledge = dict(on_ground=False, off_stage=True, jumps_left=1, position_x=-70.0)
        self.tick(montage, melee.Action.EDGE_HANGING, **ledge)
        self.controls.take_calls()
        self.tick(montage, melee.Action.FALLING, **ledge)
        self.assertIn(("press_button", melee.Button.BUTTON_Y), self.controls.take_calls())
        airborne = dict(on_ground=False, off_stage=True, jumps_left=0,
                        position_x=-69.0, position_y=1.0)
        # Jump input at frame 1; clear ECB at frame 2 is too early.
        self.tick(montage, melee.Action.JUMPING_ARIAL_FORWARD, **airborne)
        calls = self.controls.take_calls()
        self.assertNotIn(("press_button", melee.Button.BUTTON_L), calls)
        self.assertNotIn(("press_button", melee.Button.BUTTON_Y), calls)
        # A repeated frame must not consume the requested game-frame delay.
        self.frame = 2
        self.tick(montage, melee.Action.JUMPING_ARIAL_FORWARD, **airborne)
        self.assertNotIn(("press_button", melee.Button.BUTTON_L), self.controls.take_calls())
        self.tick(montage, melee.Action.JUMPING_ARIAL_FORWARD, **airborne)
        self.assertNotIn(("press_button", melee.Button.BUTTON_L), self.controls.take_calls())
        # Frame 4 reaches the delay, but an uncleared ECB still blocks dodging.
        self.tick(montage, melee.Action.FALLING, **(airborne | {"position_y": 0.0}))
        self.assertNotIn(("press_button", melee.Button.BUTTON_L), self.controls.take_calls())
        self.tick(montage, melee.Action.FALLING, **airborne)
        self.assertIn(("press_button", melee.Button.BUTTON_L), self.controls.take_calls())

    def test_ledgedash_jump_delay_rejects_negative_values(self):
        with self.assertRaisesRegex(ValueError, "minimum_jump_frames"):
            LedgedashMontage(angle_degrees=45.0, minimum_jump_frames=-1)

    def test_ledgedash_jump_delay_keeps_active_timeout(self):
        montage = LedgedashMontage(angle_degrees=45.0, minimum_jump_frames=100, frame_limit=3)
        ledge = dict(on_ground=False, off_stage=True, jumps_left=1, position_x=-70.0)
        self.tick(montage, melee.Action.EDGE_HANGING, **ledge)
        self.tick(montage, melee.Action.FALLING, **ledge)
        self.tick(montage, melee.Action.JUMPING_ARIAL_FORWARD,
                  on_ground=False, jumps_left=0, position_y=1.0)
        self.controls.take_calls()
        self.assertFalse(self.tick(montage, melee.Action.JUMPING_ARIAL_FORWARD,
                                   on_ground=False, jumps_left=0, position_y=1.0))
        self.assertEqual(montage.get_montage_state(), MontageState.TimedOut)
        self.assertEqual(self.controls.take_calls(), [("release_all",)])

    def test_ledgedash_does_not_release_without_a_double_jump(self):
        montage = LedgedashMontage(angle_degrees=45.0)

        self.assertIs(
            self.tick(
                montage,
                melee.Action.EDGE_HANGING,
                on_ground=False,
                off_stage=True,
                jumps_left=0,
                position_x=-70.0,
            ),
            montage,
        )
        self.assertEqual(montage.get_montage_state(), MontageState.Waiting)
        self.assertEqual(self.controls.take_calls(), [])

    def test_ledgedash_retries_release_after_a_neutral_frame(self):
        montage = LedgedashMontage(angle_degrees=45.0)
        ledge_state = {
            "on_ground": False,
            "off_stage": True,
            "jumps_left": 1,
            "position_x": 70.0,
            "facing": False,
        }

        self.assertIs(
            self.tick(montage, melee.Action.EDGE_HANGING, **ledge_state),
            montage,
        )
        first_attempt = self.controls.take_calls()
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.RIGHT,
                0.0,
                1.0,
                melee.Button.BUTTON_C,
            ),
            first_attempt,
        )
        self.assertIs(
            self.tick(montage, melee.Action.EDGE_HANGING, **ledge_state),
            montage,
        )
        self.assertEqual(self.controls.take_calls(), [("release_all",)])
        self.assertIs(
            self.tick(montage, melee.Action.EDGE_HANGING, **ledge_state),
            montage,
        )
        retry = self.controls.take_calls()
        self.assertIn(
            (
                "tilt_stick",
                StickReferenceAxis.RIGHT,
                0.0,
                1.0,
                melee.Button.BUTTON_C,
            ),
            retry,
        )

    def test_ledgedash_aborts_nonviable_state_before_ecb_clearance(self):
        for action, on_ground in (
            (melee.Action.STANDING, True),
            (melee.Action.NAIR, False),
        ):
            with self.subTest(action=action):
                montage = LedgedashMontage(angle_degrees=45.0)
                ledge_state = {
                    "on_ground": False,
                    "off_stage": True,
                    "position_x": 70.0,
                    "facing": False,
                }

                self.tick(
                    montage,
                    melee.Action.EDGE_HANGING,
                    jumps_left=1,
                    **ledge_state,
                )
                self.controls.take_calls()
                self.tick(
                    montage,
                    melee.Action.FALLING,
                    jumps_left=1,
                    **ledge_state,
                )
                self.controls.take_calls()
                self.tick(
                    montage,
                    melee.Action.JUMPING_ARIAL_FORWARD,
                    jumps_left=0,
                    **ledge_state,
                )
                self.controls.take_calls()

                self.assertEqual(
                    self.tick(
                        montage,
                        action,
                        on_ground=on_ground,
                        off_stage=not on_ground,
                        jumps_left=0,
                        position_x=70.0,
                    ),
                    Abort("player left the viable rising state before clearance"),
                )
                self.assertEqual(
                    montage.get_montage_state(),
                    MontageState.Aborted,
                )
                self.assertEqual(self.controls.take_calls(), [("release_all",)])


if __name__ == "__main__":
    unittest.main()
