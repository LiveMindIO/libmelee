#!/usr/bin/python3
import copy
import dataclasses
import math
import pickle
import unittest
import warnings
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

import numpy as np

import melee
from frame_witness import CounterStream
from melee.enums import NanaMode
from melee.ice_climbers import (
    NANA_BELAY_RADIUS,
    NANA_FOLLOW_DISTANCE,
    NANA_FOLLOW_MAX_RELATIVE_SPEED,
    NANA_SQUALL_HAMMER_RADIUS,
    derive_ice_climbers_state,
)
from melee.slippstream import EventType
from melee.utils.listener import Listener, Listeners, SimpleListener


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

    @staticmethod
    def _segment(line_id, start, end, kind):
        return melee.StageSegment(
            line_id=line_id,
            start=melee.StagePoint(*start),
            end=melee.StagePoint(*end),
            kind=kind,
        )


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


class ControllerPacketIntentTests(unittest.TestCase):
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


class RecordingMenuController:
    def __init__(self) -> None:
        self.port = 1
        self.prev = melee.ControllerState()
        self.buttons = set()
        self.main_stick = (0.5, 0.5)

    def tilt_analog(self, button, x, y) -> None:
        if button is melee.Button.BUTTON_MAIN:
            self.main_stick = (x, y)

    def press_button(self, button) -> None:
        self.buttons.add(button)

    def release_button(self, button) -> None:
        self.buttons.discard(button)

    def release_all(self) -> None:
        self.buttons.clear()
        self.main_stick = (0.5, 0.5)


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
    def setUp(self) -> None:
        self.frame_data = melee.FrameData()

    def test_peach_double_jump_estimate_uses_elapsed_time_not_the_public_key(self) -> None:
        stream = CounterStream()
        for raw in (0, 1, 30, 59):
            with self.subTest(raw=raw):
                player = stream.step(9, 27, raw, air=True)
                self.assertEqual(player.action_frame, raw + 1)
                self.assertAlmostEqual(self.frame_data.dj_height(player), 33.218964577 * (1 - raw / 60))


def load_tests(loader, tests, pattern):
    if pattern is None:
        for path in sorted(Path(__file__).parent.glob("test_*.py")):
            if path.name != "test_live.py":
                tests.addTests(loader.loadTestsFromName(path.stem))
    return tests


if __name__ == "__main__":
    unittest.main()
