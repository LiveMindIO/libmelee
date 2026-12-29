"""Pre-input estimates retain source identities, uncertainty and public coordinates."""

import unittest
from copy import deepcopy
from dataclasses import replace
from unittest.mock import patch

from melee import Action, Character, FrameData, GameState, PlayerState, Stage
from melee.bot import AttackPreview, AttackType, CharacterState, PhasePreview, preview_attack
from melee.bot.hitbox_phases import select_hitbox_phases
from melee.gamestate import Position


class AttackPreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = FrameData()

    def setUp(self):
        self.actor = PlayerState(character=Character.MARTH, on_ground=True, action=Action.STANDING, action_frame=37)
        self.target = PlayerState(character=Character.FOX, position=Position(x=24), on_ground=True)
        self.game = GameState(stage=Stage.BATTLEFIELD, players={1: self.actor, 2: self.target})
        self.state = CharacterState(self.game, 1, frame_data=self.data)

    def preview(self, move):
        return preview_attack(self.state, move, target_port=2)

    def test_kirby_dash_previews_only_the_grounded_opener(self):
        self.actor.character = Character.KIRBY
        self.actor.action = Action.RUNNING
        (dash,) = self.preview(AttackType.DASH_ATTACK)
        self.assertEqual((dash.character, dash.action), (Character.KIRBY, Action(351)))
        self.assertEqual((dash.timing.first_sample_frame, dash.timing.last_sample_frame, dash.timing.sample_count),
                         (1, 63, 63))
        self.assertEqual(dash.timing.iasa_source, "last_sample_fallback")
        self.assertEqual([(p.phase.spot, p.phase.start_frame, p.phase.end_frame) for p in dash.phases],
                         [("sweet", 9, 15), ("sour", 16, 43)])
        self.assertEqual((self.actor.action, self.actor.action_frame), (Action.RUNNING, 37))
        self.actor.on_ground = False
        self.assertEqual(self.preview(AttackType.DASH_ATTACK), ())

    def test_fox_dash_attack_mirrors_recorded_travel_for_every_phase(self):
        self.actor.character = Character.FOX
        self.actor.action = Action.RUNNING
        self.target.character = Character.MARIO
        for distance in (25, 100):
            with self.subTest(distance=distance):
                self.actor.facing = True
                self.target.position = Position(x=distance)
                (right,) = self.preview(AttackType.DASH_ATTACK)
                self.actor.facing = False
                self.target.position = Position(x=-distance)
                (left,) = self.preview(AttackType.DASH_ATTACK)
                self.assertEqual(left, replace(right, facing_right=False))
                self.assertEqual(right.csv_contact.frame, 4 if distance == 25 else None)
                self.assertEqual([p.contact.frame for p in right.phases],
                                 [4, 8, 4, 8] if distance == 25 else [None] * 4)

    def test_link_up_b_keeps_ground_air_and_colliding_ids_separate(self):
        for character, ground, air in ((Character.LINK, 356, 357), (Character.FOX, 353, 354)):
            for on_ground, expected in ((True, ground), (False, air)):
                with self.subTest(character=character, on_ground=on_ground):
                    self.actor.character = character
                    self.actor.on_ground = on_ground
                    self.actor.action = Action.STANDING if on_ground else Action.FALLING
                    (candidate,) = self.preview(AttackType.UP_B)
                    self.assertIsInstance(candidate, AttackPreview)
                    self.assertEqual((candidate.character, candidate.action.value), (character, expected))
                    self.assertEqual(candidate.timing, self.data.timing_evidence(character, Action(expected)))
                    self.assertTrue(candidate.phases)
                    self.assertTrue(all(p.phase.start_frame >= 1 for p in candidate.phases))

    def test_reviewed_selectors_match_existing_action_after_stationary_start(self):
        (candidate,) = self.preview(AttackType.DTILT)
        self.assertEqual(candidate.timing.recorded_iasa_frame, 20)
        started = replace(self.actor, action=Action.DOWNTILT, action_frame=1)
        self.assertEqual(candidate.csv_contact, self.data.predict_contact(started, self.target, self.game.stage))
        for spot in ("sweet", "sour"):
            selected = [p for p in candidate.phases if p.phase.spot == spot]
            self.assertEqual(
                [p.phase for p in selected],
                [p for g in select_hitbox_phases(self.actor.character, started.action, spot=spot) for p in g.phases],
            )
            estimate = self.data.predict_contact(started, self.target, self.game.stage, spot=spot)
            self.assertEqual(min(p.contact.frame for p in selected if p.contact.frame is not None), estimate.frame)
            self.assertEqual(estimate.frame, 7)
            for p in selected:
                self.assertIsInstance(p, PhasePreview)
                self.assertEqual((p.phase.start_frame, p.phase.end_frame), (7, 9))
                self.assertEqual(p.forward_reach, max(f.x + f.radius for f in p.phase.frames))
                self.assertEqual(p.backward_reach, 0)
                self.assertEqual(
                    p.contact,
                    self.data.predict_contact(started, self.target, self.game.stage, phase_id=p.phase.phase_id),
                )

    def test_absolute_normals_assume_requested_facing_and_keep_unlabelled_phases(self):
        self.actor.character = Character.MARIO
        for right in (True, False):
            self.actor.facing = right
            before = deepcopy(self.game.players)
            for move, predicted in ((AttackType.FTILT, right), (AttackType.LTILT, False), (AttackType.RTILT, True)):
                (candidate,) = self.preview(move)
                self.assertIs(candidate.facing_right, predicted)
                self.assertTrue(candidate.phases)
                self.assertTrue(all(p.phase.spot is None for p in candidate.phases))
                self.assertEqual(any(p.contact.frame == 5 for p in candidate.phases), predicted)
                self.assertEqual(candidate.timing.iasa_source, "last_sample_fallback")
                self.assertIsNone(candidate.timing.recorded_iasa_frame)
                self.assertEqual(self.game.players, before)
        self.actor.on_ground = False
        self.actor.action = Action.FALLING
        self.assertFalse(self.preview(AttackType.BAIR)[0].facing_right)

    def test_variants_never_borrow_a_label_or_fill_missing_actions(self):
        self.actor.character = Character.PEACH
        candidates = self.preview(AttackType.FSMASH)
        self.assertEqual([c.action.value for c in candidates], [349, 350, 351])
        self.assertEqual([any(p.phase.spot == "sweet" for p in c.phases) for c in candidates], [True, True, False])
        self.actor.character = Character.ROY
        self.actor.on_ground = False
        self.actor.action = Action.FALLING
        (missing,) = self.preview(AttackType.DAIR)
        self.assertIs(missing.action, Action.DAIR)
        self.assertEqual(missing.timing.iasa_source, "unavailable")
        self.assertEqual(missing.phases, ())
        self.assertEqual(missing.csv_contact.reason, "missing_geometry")
        self.assertNotIn(Action.DAIR, self.data.framedata[Character.ROY])

    def test_missing_first_or_internal_sample_keeps_phase_but_prevents_projection(self):
        data = FrameData()
        self.state = CharacterState(self.game, 1, frame_data=data)
        rows = data.framedata[Character.MARTH][Action.DOWNTILT]
        for gap in (1, 5):
            saved = rows.pop(gap)
            before = deepcopy(rows)
            (candidate,) = self.preview(AttackType.DTILT)
            self.assertEqual(candidate.timing.has_internal_gaps, gap == 5)
            self.assertEqual(candidate.timing.first_sample_frame, 2 if gap == 1 else 1)
            self.assertTrue(candidate.phases)
            for estimate in (candidate.csv_contact, *(p.contact for p in candidate.phases)):
                self.assertEqual(
                    (estimate.outcome, estimate.reason, estimate.missing_frame), ("unknown", "missing_movement", gap)
                )
                self.assertIsNone(estimate.frame)
            self.assertEqual(rows, before)
            rows[gap] = saved

    def test_no_guessed_start_or_target(self):
        for port in (0, 1, 5):
            with self.assertRaises(ValueError):
                preview_attack(self.state, AttackType.JAB, target_port=port)
        self.assertEqual(preview_attack(self.state, AttackType.JAB, target_port=3), ())
        self.assertEqual(self.preview(AttackType.NEUTRAL_B), ())
        self.actor.action = Action.LANDING
        self.assertEqual(self.preview(AttackType.JAB), ())

    def test_repeated_previews_reuse_resources_but_recompute_contact(self):
        (near,) = self.preview(AttackType.DTILT)
        self.target.position = Position(x=100)
        with patch("builtins.open", side_effect=AssertionError("reopened CSV")), patch(
            "pathlib.Path.open", side_effect=AssertionError("reopened catalog")
        ):
            (far,) = self.preview(AttackType.DTILT)
        self.assertEqual(near.csv_contact.outcome, "estimated_contact")
        self.assertEqual(far.csv_contact.outcome, "estimated_miss")
        self.assertTrue(all(p.contact.outcome == "estimated_miss" for p in far.phases))
        self.assertEqual(near.timing, far.timing)
        self.assertIs(near.phases[0].phase, far.phases[0].phase)
