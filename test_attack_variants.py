"""Openers, later recognition states and unresolved requests stay distinct."""

import unittest
from dataclasses import replace

from melee import Action, Character, FrameData, GameState, PlayerState
from melee.bot import AttackType, CharacterState, StickReferenceAxis, resolve_attack_variants


class AttackVariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = FrameData()

    def resolve(self, character, move, *, air=False, facing=True, action=None):
        player = PlayerState(
            character=character,
            action=action or (Action.FALLING if air else Action.STANDING),
            on_ground=not air,
            facing=facing,
        )
        state = CharacterState(GameState(players={1: player}), 1, frame_data=self.data)
        return resolve_attack_variants(state, move)

    def test_up_b_starts_do_not_flatten_colliding_raw_ids(self):
        for char, ground, air in (
            (Character.LINK, 356, 357),
            (Character.YLINK, 356, 357),
            (Character.FOX, 353, 354),
            (Character.MARTH, 367, 368),
        ):
            for airborne, raw_id in ((False, ground), (True, air)):
                with self.subTest(char=char, air=airborne):
                    result = self.resolve(char, AttackType.UP_B, air=airborne)
                    self.assertTrue(result.eligible)
                    self.assertEqual(result.start_actions, {Action(raw_id)})
                    self.assertTrue(result.start_actions < result.family_actions)
        fox = self.resolve(Character.FOX, AttackType.UP_B)
        self.assertIn(Action(356), fox.family_actions - fox.start_actions)

    def test_kirby_dash_opens_on_ground_and_can_continue_in_air(self):
        move = AttackType.DASH_ATTACK
        for action in (Action.DASHING, Action.RUNNING, Action.RUN_DIRECT):
            with self.subTest(action=action):
                dash = self.resolve(Character.KIRBY, move, action=action)
                self.assertTrue(dash.eligible)
                self.assertEqual(dash.start_actions, {Action(351)})
                self.assertEqual(dash.family_actions, {Action(351), Action(352)})
                self.assertFalse(self.resolve(Character.KIRBY, move, air=True, action=action).start_actions)
                self.assertEqual(self.resolve(Character.FOX, move, action=action).start_actions, {Action.DASH_ATTACK})

    def test_horizontal_input_intent_and_normal_start_identity(self):
        left, right = StickReferenceAxis.LEFT, StickReferenceAxis.RIGHT
        for facing, forward, back in ((False, left, right), (True, right, left)):
            for move, axis, start in (
                (AttackType.FTILT, forward, Action.FTILT_MID),
                (AttackType.LTILT, left, Action.FTILT_MID),
                (AttackType.RTILT, right, Action.FTILT_MID),
                (AttackType.FSMASH, forward, Action.FSMASH_MID),
                (AttackType.LSMASH, left, Action.FSMASH_MID),
                (AttackType.RSMASH, right, Action.FSMASH_MID),
                (AttackType.FAIR, forward, Action.FAIR),
                (AttackType.BAIR, back, Action.BAIR),
            ):
                with self.subTest(facing=facing, move=move):
                    result = self.resolve(Character.LINK, move, air=start in {Action.FAIR, Action.BAIR}, facing=facing)
                    self.assertIs(result.horizontal_axis, axis)
                    self.assertEqual(result.start_actions, {start})

    def test_character_normals_exclude_landing_charge_and_chain_states(self):
        for char, attack, action, expected in (
            (Character.LINK, AttackType.FSMASH, Action.STANDING, {Action.FSMASH_MID}),
            (Character.MARTH, AttackType.JAB, Action.STANDING, {Action.NEUTRAL_ATTACK_1}),
            (Character.GAMEANDWATCH, AttackType.JAB, Action.STANDING, {Action(341)}),
            (Character.GAMEANDWATCH, AttackType.NAIR, Action.FALLING, {Action(347)}),
            (Character.GAMEANDWATCH, AttackType.FAIR, Action.FALLING, {Action.FAIR}),
            (Character.GAMEANDWATCH, AttackType.DAIR, Action.FALLING, {Action.DAIR}),
            (Character.NESS, AttackType.USMASH, Action.STANDING, {Action(342)}),
            (Character.PEACH, AttackType.FSMASH, Action.STANDING, {Action(349), Action(350), Action(351)}),
            (Character.PEACH, AttackType.FAIR, Action(341), {Action(345)}),
            (Character.PEACH, AttackType.FAIR, Action.FALLING, {Action.FAIR}),
        ):
            with self.subTest(char=char, move=attack, action=action):
                result = self.resolve(char, attack, air=action is not Action.STANDING, action=action)
                self.assertEqual(result.start_actions, expected)

    def test_locked_missing_and_unreviewed_contexts(self):
        for move, action in ((AttackType.FAIR, Action.KNEE_BEND), (AttackType.JAB, Action.LANDING)):
            result = self.resolve(Character.LINK, move, action=action)
            self.assertFalse(result.eligible)
            self.assertFalse(result.start_actions)
            self.assertTrue(result.family_actions)
        missing = resolve_attack_variants(CharacterState(GameState(), 1, frame_data=self.data), AttackType.UP_B)
        self.assertFalse(missing.eligible or missing.family_actions or missing.start_actions)
        unresolved = self.resolve(Character.KIRBY, AttackType.NEUTRAL_B)
        self.assertTrue(unresolved.eligible)
        self.assertFalse(unresolved.start_actions)

    def test_missing_rows_cannot_replace_identity_or_populate_shared_data(self):
        data = FrameData()
        data.framedata.clear()
        player = PlayerState(character=Character.LINK, action=Action.STANDING)
        before = replace(player)
        state = CharacterState(GameState(players={1: player}), 1, frame_data=data)
        self.assertEqual(resolve_attack_variants(state, AttackType.UP_B).start_actions, {Action(356)})
        self.assertEqual(player, before)
        self.assertEqual(data.framedata, {})
