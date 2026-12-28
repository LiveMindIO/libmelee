import unittest
from copy import copy

from melee import Action, Character, FrameData, PlayerState, Stage
from melee.bot.framedata_query import FramedataQueryError, get_framedata, get_raw_framedata_csv, get_timing_evidence
from melee.bot.hitbox_phases import HitboxPhaseError, get_hitbox_phases
from melee.framedata import ContactPrediction
from melee.gamestate import UnknownAnimation


class SparseFrameDataTests(unittest.TestCase):
    stage = Stage.FINAL_DESTINATION

    @classmethod
    def setUpClass(cls):
        cls.data = FrameData()

    def setUp(self):
        self.defender = PlayerState(character=Character.FOX, on_ground=True)

    def keys(self):
        return {c: {a: tuple(rows) for a, rows in actions.items()} for c, actions in self.data.framedata.items()}

    def test_sparse_selected_and_unselected_reads_do_not_create_samples(self):
        before = self.keys()
        for char_id, action_id, current, count in ((23, 347, 3, 3), (10, 343, 11, 89)):
            char, action = Character(char_id), Action(action_id)
            attacker = PlayerState(character=char, action=action, action_frame=current, on_ground=True)
            args = attacker, self.defender, self.stage
            for _ in range(2):
                self.assertEqual(self.data.in_range(*args, hitbox_id=0), 0)
                self.assertEqual(self.data.in_range(*args), 0)
                self.assertEqual(self.data.predict_contact(*args, hitbox_id=0),
                                 ContactPrediction("unknown", reason="missing_movement", missing_frame=current + 1))
                self.assertEqual(self.data.predict_contact(*args),
                                 ContactPrediction("unknown", reason="missing_geometry"))
                self.assertEqual(self.data.frame_count(char, action), count)
                self.assertEqual(self.data.iasa(char, action), -1)
        self.assertEqual(self.keys(), before)

    def test_unknown_character_action_and_roll_reads_are_pure(self):
        before = self.keys()
        for char, action in (
            (Character.MARTH, UnknownAnimation(9000)), (Character.UNKNOWN_CHARACTER, Action.ROLL_FORWARD)
        ):
            attacker = PlayerState(character=char, action=action, action_frame=1)
            for _ in range(2):
                self.assertEqual(self.data.frame_count(char, action), -1)
                self.assertEqual(self.data.iasa(char, action), -1)
                self.assertEqual(self.data.hitbox_count(char, action), 0)
                self.assertEqual(self.data.first_hitbox_frame(char, action), -1)
                self.assertEqual(self.data.last_roll_frame(char, action), -1)
                self.assertEqual(self.data.roll_end_position(attacker, self.stage), attacker.position.x)
                self.assertEqual(self.data.range_forward(char, action, 1), 0)
                self.assertEqual(self.data.range_backward(char, action, 1), 0)
                self.assertEqual(self.data.predict_contact(attacker, self.defender, self.stage).outcome, "unknown")
                with self.assertRaises(HitboxPhaseError):
                    self.data.predict_contact(attacker, self.defender, self.stage, phase_id="absent")
        self.assertEqual(self.keys(), before)

    def place_at_pose(self, attacker, pose):
        self.defender.position.x = pose.x if attacker.facing_right() else -pose.x
        self.defender.position.y = pose.y - self.data.characterdata[self.defender.character]["size"]

    def test_contact_and_miss_on_projected_and_one_based_boundaries(self):
        for char_id, action_id, first, last in ((18, 45, 5, 9), (14, 65, 3, 6)):
            phase = get_hitbox_phases(char_id, action_id)[0].phases[0]
            for facing in (True, False):
                attacker = PlayerState(character=Character(char_id), action=Action(action_id),
                                       on_ground=True, facing=facing)
                args = attacker, self.defender, self.stage
                for frame, pose in ((first, phase.frames[0]), (last, phase.frames[-1])):
                    attacker.action_frame = frame - 1
                    self.place_at_pose(attacker, pose)
                    self.assertEqual(self.data.predict_contact(*args, phase_id=phase.phase_id),
                                     ContactPrediction("estimated_contact", frame))
                    self.assertEqual(self.data.in_range(*args, phase_id=phase.phase_id), frame)
                attacker.action_frame = last
                self.assertEqual(self.data.predict_contact(*args, phase_id=phase.phase_id),
                                 ContactPrediction("estimated_miss", reason="window_elapsed"))
                attacker.action_frame = first - 1
                self.defender.position.x = 1000
                self.assertEqual(self.data.predict_contact(*args, phase_id=phase.phase_id),
                                 ContactPrediction("estimated_miss"))
                self.assertEqual(self.data.predict_contact(*args), ContactPrediction("estimated_miss"))

    def test_dash_attack_mirrors_recorded_travel_only_in_predict_contact(self):
        defender = PlayerState(character=Character.MARIO, on_ground=True)
        for facing, direction in ((True, 1), (False, -1)):
            attacker = PlayerState(character=Character.FOX, action=Action.DASH_ATTACK, action_frame=1,
                                   on_ground=True, facing=facing)
            args = attacker, defender, self.stage
            for selection in ({}, {"hitbox_id": 0}, {"phase_id": "0:7:1"}, {"spot": "sweet"}):
                with self.subTest(facing=facing, selection=selection):
                    defender.position.x = direction * 25
                    self.assertEqual(self.data.predict_contact(*args, **selection),
                                     ContactPrediction("estimated_contact", 4))
                    self.assertEqual(self.data.in_range(*args, **selection), 4 if facing else 0)
                    defender.position.x = direction * 60
                    self.assertEqual(self.data.predict_contact(*args, **selection), ContactPrediction("estimated_miss"))

    def test_recorded_travel_uses_starting_facing_and_live_speed_uses_world_x(self):
        char, action = Character.FOX, Action.DASH_ATTACK
        data = copy(self.data)
        source = self.data.framedata[char][action]
        defender = PlayerState(character=Character.MARIO, on_ground=True)
        for facing, direction in ((True, 1), (False, -1)):
            attacker = PlayerState(character=char, action=action, action_frame=1, on_ground=True,
                                   facing=facing, speed_ground_x_self=direction * 2.5)
            defender.position.x = direction * 25
            for turned, delta in ((False, 2), (True, -2), (False, 0)):
                with self.subTest(facing=facing, turned=turned, delta=delta):
                    rows = {i: dict(row, facing_changed=turned or i > 1, locomotion_x=delta)
                            for i, row in source.items()}
                    data.framedata = {char: {action: rows}}
                    self.assertEqual(data.predict_contact(attacker, defender, self.stage, hitbox_id=0),
                                     ContactPrediction("estimated_contact", 4))

    def test_recorded_travel_uses_starting_facing_even_after_a_turn(self):
        data = copy(self.data)
        char, action = Character.FOX, Action.DASH_ATTACK
        rows = {i: dict(row, facing_changed=i >= 2, locomotion_x=10 if i == 3 else 0)
                for i, row in data.framedata[char][action].items()}
        data.framedata = {char: {action: rows}}
        phase = get_hitbox_phases(char.value, action.value)[0].phases[0]
        for current in (1, 2):
            with self.subTest(current=current):
                attacker = PlayerState(character=char, action=action, action_frame=current,
                                       on_ground=True, facing=current == 2)
                self.place_at_pose(attacker, phase.frames[0])
                self.defender.position.x -= 10
                self.assertEqual(data.predict_contact(attacker, self.defender, self.stage, phase_id=phase.phase_id),
                                 ContactPrediction("estimated_contact", 4))

    def test_live_momentum_is_already_in_world_coordinates(self):
        attacker = PlayerState(character=Character.MARTH, action=Action.DOWNTILT, action_frame=6,
                               on_ground=True, facing=False, speed_ground_x_self=10)
        phase = get_hitbox_phases(attacker.character.value, attacker.action.value)[0].phases[0]
        self.place_at_pose(attacker, phase.frames[0])
        self.defender.position.x += 10 - self.data.characterdata[Character.MARTH]["Friction"]
        self.assertEqual(self.data.predict_contact(attacker, self.defender, self.stage, phase_id=phase.phase_id),
                         ContactPrediction("estimated_contact", 7))

    def test_target_filters_are_separate_from_missing_movement(self):
        attacker = PlayerState(character=Character.FOX, action=Action(56), action_frame=4, on_ground=True)
        for hitbox_id, grounded in ((0, True), (1, False)):
            phase = get_hitbox_phases(1, 56, hitbox_id=hitbox_id)[0].phases[0]
            self.place_at_pose(attacker, phase.frames[0])
            self.defender.on_ground = grounded
            args = attacker, self.defender, self.stage
            self.assertEqual(self.data.predict_contact(*args, hitbox_id=hitbox_id),
                             ContactPrediction("estimated_contact", 5))
            self.defender.on_ground = not grounded
            self.assertEqual(self.data.predict_contact(*args, hitbox_id=hitbox_id),
                             ContactPrediction("estimated_miss", reason="target_ineligible"))
            self.assertEqual(self.data.in_range(*args, hitbox_id=hitbox_id), 0)

    def test_internal_gap_invalidates_later_positions_but_not_legacy_estimate(self):
        char, action = Character.MARTH, Action.NEUTRAL_ATTACK_2
        data = copy(self.data)
        rows = dict(data.framedata[char][action])
        del rows[4]
        data.framedata = {char: {action: rows}}
        attacker = PlayerState(character=char, action=action, action_frame=2, on_ground=True, facing=True)
        self.place_at_pose(attacker, get_hitbox_phases(18, 45)[0].phases[0].frames[0])
        args = attacker, self.defender, self.stage
        for selection in ({}, {"hitbox_id": 0}):
            self.assertEqual(data.predict_contact(*args, **selection),
                             ContactPrediction("unknown", reason="missing_movement", missing_frame=4))
            self.assertEqual(data.in_range(*args, **selection), 5)
            self.assertEqual(self.data.predict_contact(*args, **selection), ContactPrediction("estimated_contact", 5))
        self.assertNotIn(4, rows)

    def test_same_last_key_distinguishes_a_real_flag_from_fallback(self):
        for char, source, recorded in ((Character.FOX, "recorded_flag", 23),
                                       (Character.PICHU, "last_sample_fallback", None)):
            action = Action.UPTILT
            summary, = get_framedata(char.value, action.value).resolved_actions
            self.assertEqual(self.data.iasa(char, action), 23)
            self.assertEqual((summary.iasa_frame, summary.total_frames), (23, 23))
            self.assertEqual(summary.timing, self.data.timing_evidence(char, action))
            self.assertEqual(summary.timing.iasa_source, source)
            self.assertEqual(summary.timing.recorded_iasa_frame, recorded)
            self.assertIsNone(summary.timing.duration_frames)

    def test_console_supplements_do_not_create_packaged_samples(self):
        before = self.keys()
        for char, action_id in ((Character.DK, 224), (Character.DK, 227), (Character.MARTH, 72),
                                (Character.PEACH, 71), (Character.GAMEANDWATCH, 350),
                                (Character.SAMUS, 213), (Character.YOSHI, 213),
                                (Character.LINK, 215), (Character.YLINK, 216), (Character.PEACH, 217)):
            timing = get_timing_evidence(char, Action(action_id))
            self.assertTrue(timing.supplemental_console_zero_start)
            self.assertEqual((timing.packaged_frame_offset, timing.sample_count), (0, 0))
            self.assertEqual(timing.iasa_source, "unavailable")
        for motion in (227, 266):
            self.assertTrue(get_timing_evidence(Character.MARTH, Action(motion)).supplemental_console_zero_start)
        self.assertFalse(get_timing_evidence(Character.MARTH, Action(269)).supplemental_console_zero_start)
        for fighter in range(27):
            timing = get_timing_evidence(Character(fighter), Action(184))
            self.assertEqual(timing.removed_console_zero_start, Character(fighter) == Character.FALCO)
        self.assertFalse(self.data.timing_evidence(Character.SAMUS, Action(216)).supplemental_console_zero_start)
        self.assertEqual(self.keys(), before)

    def test_reviewed_projections_keep_missing_frame_one_and_iasa_evidence(self):
        from melee._frame_origins import CSV_FRAME_OFFSETS, CSV_PROMOTED_STARTS, PACKAGED_FRAME_OFFSETS

        self.assertEqual(len(PACKAGED_FRAME_OFFSETS), 122)
        self.assertEqual(len(CSV_FRAME_OFFSETS), 138)
        self.assertEqual(len(CSV_PROMOTED_STARTS), 83)
        csv_only = CSV_FRAME_OFFSETS.keys() - PACKAGED_FRAME_OFFSETS.keys()
        self.assertEqual(len(csv_only), 24)
        self.assertTrue(csv_only >= {
            (char, action)
            for char in (Character.LINK, Character.YLINK, Character.SAMUS)
            for action in (Action.GRAB, Action.GRAB_RUNNING, Action(357 if char == Character.SAMUS else 360))
        })
        before = self.keys()
        for char, action in CSV_FRAME_OFFSETS:
            with self.subTest(character=char, action=action):
                attacker = PlayerState(character=char, action=action, action_frame=0, on_ground=True)
                args = attacker, self.defender, self.stage
                result = get_framedata(char.value, action.value)
                summary, = result.resolved_actions
                timing = summary.timing
                offset = CSV_FRAME_OFFSETS[char, action]
                self.assertEqual(timing.packaged_frame_offset, offset)
                raw = get_raw_framedata_csv(char.value, action.value)
                keys = {int(row["frame"]) for row in raw.rows}
                expected = {1 if k == 1 and (char, action) in CSV_PROMOTED_STARTS else k + offset for k in keys}
                self.assertEqual({i for s in result.segments for i in range(s.start_frame, s.end_frame + 1)}, expected)
                self.assertEqual(timing.first_sample_frame, min(expected))
                self.assertEqual(timing.supplemental_console_zero_start,
                                 (char.value, action.value) in ((2, 350), (25, 350), (4, 390), (15, 358),
                                                               (3, 375), (16, 343), (16, 348), (12, 350),
                                                               (23, 350), (17, 351)))
                self.assertEqual(timing.sample_count, sum(segment.frame_count for segment in result.segments))
                flag = next((s.start_frame for s in result.segments if s.iasa), None)
                self.assertEqual(timing.recorded_iasa_frame, flag)
                attack = summary.last_hitbox_frame > 0
                fallback = "last_sample_fallback" if attack else "no_recorded_attack"
                self.assertEqual(timing.iasa_source, "recorded_flag" if flag else fallback)
                self.assertEqual(summary.iasa_frame, (flag or timing.last_sample_frame) if attack else -1)
                selections = [({}, summary.last_hitbox_frame)]
                if result.phase_hitboxes:
                    phase = result.phase_hitboxes[0].phases[0]
                    self.defender.on_ground = phase.combat.hits_grounded
                    selections.append(({"phase_id": phase.phase_id}, phase.end_frame))
                else:
                    self.assertIn((char, action), csv_only)
                    with self.assertRaises(HitboxPhaseError):
                        self.data.predict_contact(*args, hitbox_id=0)
                for selection, last_active in selections:
                    gap = 1 if 1 not in expected else 2
                    attacker.action_frame = gap - 1
                    if gap not in expected and last_active >= gap:
                        self.assertEqual(self.data.predict_contact(*args, **selection),
                                         ContactPrediction("unknown", reason="missing_movement", missing_frame=gap))
                    self.data.in_range(*args, **selection)
                self.assertEqual(self.data.timing_evidence(char, action), timing)
        self.assertEqual(self.keys(), before)

    def test_hand_slap_and_taunt_predictions_use_public_keys_without_filling_frame_one(self):
        before = self.keys()
        for char, action, contacts, last in (
            (Character.DK, Action.DK_SPECIAL_LW_LOOP, ((1, 6), (5, 6), (6, 7), (7, 17), (16, 17), (17, 18)), 27),
            (Character.LUIGI, Action.TAUNT_RIGHT, ((1, 46), (45, 46)), 70),
        ):
            attacker = PlayerState(character=char, action=action, on_ground=True, facing=True)
            args = attacker, self.defender, self.stage
            timing = self.data.timing_evidence(char, action)
            self.assertEqual((timing.sample_count, timing.last_sample_frame), (last - 1, last))
            self.assertEqual(timing.iasa_source, "last_sample_fallback")
            self.assertIsNone(timing.recorded_iasa_frame)
            self.assertIsNone(timing.duration_frames)
            for selection in ({}, {"hitbox_id": 0}):
                with self.subTest(character=char, selection=selection):
                    attacker.action_frame = 0
                    self.assertEqual(self.data.predict_contact(*args, **selection),
                                     ContactPrediction("unknown", reason="missing_movement", missing_frame=1))
                    for current, expected in contacts:
                        attacker.action_frame = current
                        self.assertEqual(self.data.predict_contact(*args, **selection),
                                         ContactPrediction("estimated_contact", expected))
                    attacker.action_frame = contacts[-1][1]
                    self.assertEqual(self.data.predict_contact(*args, **selection),
                                     ContactPrediction("estimated_miss", reason="window_elapsed"))
                    self.assertEqual(self.data.iasa(char, action), last)
                    self.assertEqual(self.data.timing_evidence(char, action), timing)
        self.assertEqual(self.keys(), before)

    def test_future_tether_marker_has_no_geometry_and_is_not_a_fighter_slot(self):
        before = self.keys()
        self.defender.position.x = 1000
        for char, action, marker, first, last in (
            (Character.LINK, 360, 6, 11, 18), (Character.YLINK, 360, 6, 11, 15),
            (Character.LINK, 212, 8, 11, 17), (Character.LINK, 214, 8, 12, 17),
            (Character.YLINK, 212, 8, 11, 14), (Character.YLINK, 214, 8, 14, 17),
            (Character.SAMUS, 212, 8, 18, 37), (Character.SAMUS, 214, 8, 18, 33),
        ):
            with self.subTest(character=char, action=action):
                attacker = PlayerState(character=char, action=Action(action), action_frame=marker - 1,
                                       on_ground=action != 360)
                if not attacker.on_ground:
                    attacker.position.y = 30
                args = attacker, self.defender, self.stage
                summary, = get_framedata(char.value, action).resolved_actions
                self.assertEqual(summary.first_hitbox_frame, marker)
                slots = {i for r in summary.hitbox_active_ranges for i in range(r.start_frame, r.end_frame + 1)}
                expected = set(range(first, last + 1))
                if (char, action) == (Character.SAMUS, 214):
                    expected.remove(29)
                self.assertEqual(slots, expected)
                if action == 360:
                    self.assertEqual({(r.start_frame, r.end_frame) for r in summary.hitbox_active_ranges},
                                     {(first, last)})
                self.assertEqual(self.data.predict_contact(*args),
                                 ContactPrediction("unknown", reason="missing_geometry", missing_frame=marker))
                self.assertEqual(self.data.in_range(*args), 0)
                attacker.action_frame = marker
                self.assertEqual(self.data.predict_contact(*args), ContactPrediction("estimated_miss"))
        self.assertEqual(self.keys(), before)

    def test_landing_pose_does_not_fill_kirbys_missing_second_sample(self):
        before = self.keys()
        char, action = Character.KIRBY, Action(74)
        attacker = PlayerState(character=char, action=action, action_frame=1, on_ground=True)
        args = attacker, self.defender, self.stage
        result = get_framedata(char.value, action.value)
        summary, = result.resolved_actions
        self.assertEqual((summary.last_hitbox_frame, summary.iasa_frame, summary.timing.sample_count), (1, 28, 19))
        self.assertTrue(summary.timing.has_internal_gaps)
        self.assertEqual(summary.timing.iasa_source, "last_sample_fallback")
        self.assertIsNone(summary.timing.duration_frames)
        self.assertFalse(any(s.start_frame <= 2 <= s.end_frame for s in result.segments))
        self.assertEqual(result.phase_hitboxes[0].phases[0].end_frame, 2)
        for _ in range(2):
            self.assertEqual(self.data.predict_contact(*args, hitbox_id=0),
                             ContactPrediction("unknown", reason="missing_movement", missing_frame=2))
            self.assertEqual(self.data.in_range(*args, hitbox_id=0), 0)
            self.assertEqual(self.data.timing_evidence(char, action), summary.timing)
        self.assertEqual(self.keys(), before)

    def test_shifted_and_unshifted_sample_keys_and_flags(self):
        for char_id, action_id, count, offset, flag in ((18, 45, 27, 1, 22), (14, 65, 47, 0, 45)):
            raw = get_raw_framedata_csv(char_id, action_id)
            self.assertEqual([int(row["frame"]) for row in raw.rows], list(range(1, count + 1)))
            result = get_framedata(char_id, action_id)
            summary, = result.resolved_actions
            timing = summary.timing
            self.assertEqual(timing.packaged_frame_offset, offset)
            self.assertEqual(timing.sample_count, count)
            self.assertEqual(timing.first_sample_frame, 1)
            self.assertEqual(timing.last_sample_frame, count + offset)
            self.assertEqual(result.segments[0].start_frame, 1)
            self.assertEqual(timing.recorded_iasa_frame, flag)
            self.assertEqual(summary.iasa_frame, flag)
            self.assertEqual(timing.has_internal_gaps, char_id == 18)

    def test_gapped_nonattack_and_untimed_actions(self):
        result = get_framedata(13, 355)
        summary, = result.resolved_actions
        self.assertEqual((summary.total_frames, summary.iasa_frame), (53, -1))
        self.assertEqual(summary.timing.iasa_source, "no_recorded_attack")
        self.assertTrue(summary.timing.has_internal_gaps)
        self.assertEqual(summary.timing.sample_count, 19)
        self.assertEqual(sum(s.frame_count for s in result.segments), 19)
        for c, a, sentinels in ((14, 342, (-1,)), (9, 217, ())):
            timing = get_timing_evidence(Character(c), Action(a))
            self.assertEqual(timing.iasa_source, "unavailable")
            self.assertEqual(timing.sample_count, 0)
            self.assertEqual(timing.sentinel_frames, sentinels)
            self.assertIsNone(timing.first_sample_frame)
            self.assertIsNone(timing.last_sample_frame)
            self.assertIsNone(timing.recorded_iasa_frame)
        self.assertEqual(get_framedata(14, 342).segments, ())
        self.assertEqual(get_raw_framedata_csv(14, 342).rows[0]["frame"], "-1")
        with self.assertRaises(FramedataQueryError):
            get_framedata(9, 217)
