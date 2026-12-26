import unittest
from copy import copy

from melee import Action, Character, FrameData, PlayerState, Stage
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
                self.assertEqual(self.data.predict_contact(*args), ContactPrediction("unknown", reason="missing_geometry"))
                self.assertEqual(self.data.frame_count(char, action), count)
                self.assertEqual(self.data.iasa(char, action), -1)
        self.assertEqual(self.keys(), before)

    def test_unknown_character_action_and_roll_reads_are_pure(self):
        before = self.keys()
        for char, action in ((Character.MARTH, UnknownAnimation(9000)), (Character.UNKNOWN_CHARACTER, Action.ROLL_FORWARD)):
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

    def test_target_filters_are_separate_from_missing_movement(self):
        attacker = PlayerState(character=Character.FOX, action=Action(56), action_frame=4, on_ground=True)
        for hitbox_id, grounded in ((0, True), (1, False)):
            phase = get_hitbox_phases(1, 56, hitbox_id=hitbox_id)[0].phases[0]
            self.place_at_pose(attacker, phase.frames[0])
            self.defender.on_ground = grounded
            args = attacker, self.defender, self.stage
            self.assertEqual(self.data.predict_contact(*args, hitbox_id=hitbox_id), ContactPrediction("estimated_contact", 5))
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
