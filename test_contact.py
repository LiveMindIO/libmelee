"""Synthetic evidence edges, plus intact Slippi observations with and without an item."""

import unittest
from dataclasses import replace
from pathlib import Path

from melee import Action, Character, Console, FrameData, GameState, Menu, PlayerState
from melee.bot import AttackType, CharacterState, ContactOutcome, ContactTracker
from melee.gamestate import Projectile, UnknownAnimation


class ContactTrackerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = FrameData()

    def setUp(self):
        self.idle = PlayerState(
            character=Character.LINK, stock=4, action=Action.STANDING, action_frame=1, is_in_hitlag=False
        )
        self.target = replace(self.idle, character=Character.FOX, percent=11.5, last_hit_by_port=1)
        self.opener = replace(self.idle, action=Action.LINK_SPECIAL_HI)
        self.strike = replace(self.opener, action_frame=2, is_in_hitlag=True)
        self.victim = replace(
            self.target, percent=15.75, action=Action.DAMAGE_NEUTRAL_2, is_in_hitlag=True, is_defender_in_hitlag=True
        )

    def view(self, frame, actor, target, **changes):
        game = GameState(frame=frame, players={1: actor, 2: target}, **changes)
        return CharacterState(game, 1, frame_data=self.data)

    def request(self, *, max_ticks=20, target_port=2, target=None, move=AttackType.UP_B):
        return ContactTracker(
            self.view(100, self.idle, target or self.target),
            move,
            match_id="round",
            target_port=target_port,
            max_ticks=max_ticks,
        )

    def observe(self, tracker, frame, actor, target, **changes):
        return tracker.observe(self.view(frame, actor, target, **changes), match_id="round", target_port=2)

    def started(self, **changes):
        tracker = self.request()
        result = self.observe(tracker, 101, self.opener, self.target, **changes)
        self.assertEqual(result.outcome, ContactOutcome.PENDING)
        self.assertIs(result.action, Action.LINK_SPECIAL_HI)
        return tracker

    def test_kirby_dash_startup_needs_separate_contact_evidence(self):
        self.idle = replace(self.idle, character=Character.KIRBY, action=Action.RUNNING, on_ground=True)
        opener = replace(self.idle, action=Action(351))
        tracker = self.request(move=AttackType.DASH_ATTACK)
        start = self.observe(tracker, 101, opener, self.target)
        self.assertIs(start.action, Action(351))
        self.assertIs(start.outcome, ContactOutcome.PENDING)
        self.assertEqual(start.hit_count, 0)
        for frame in range(2, 9):
            self.observe(tracker, 100 + frame, replace(opener, action_frame=frame), self.target)
        hit = replace(opener, action_frame=9, is_in_hitlag=True)
        result = self.observe(tracker, 109, hit, self.victim)
        self.assertIs(result.outcome, ContactOutcome.PROBABLE_HIT)
        self.assertEqual(result.hit_count, 1)
        self.assertFalse(result.finished)

    def test_dash_contact_cannot_confirm_a_mismatched_start_even_with_paired_hitlag(self):
        for character, action, grounded in (
            (Character.KIRBY, Action.DASH_ATTACK, True),
            (Character.KIRBY, Action(351), False),
            (Character.KIRBY, Action(352), False),
            (Character.FOX, Action(351), True),
        ):
            with self.subTest(character=character, action=action, grounded=grounded):
                self.idle = replace(self.idle, character=character, action=Action.RUNNING, on_ground=True)
                tracker = self.request(move=AttackType.DASH_ATTACK)
                actor = replace(self.idle, action=action, on_ground=grounded, is_in_hitlag=True)
                result = self.observe(tracker, 101, actor, self.victim)
                self.assertIsNone(result.action)
                self.assertIs(result.outcome, ContactOutcome.AMBIGUOUS)
                self.assertTrue(result.finished)
                self.assertEqual(result.hit_count, 0)

    def test_replay_paired_hitlag_does_not_require_a_remaining_counter(self):
        path = Path(__file__).parent / "test_artifacts/test_game_1.slp"
        console = Console(is_dolphin=False, path=str(path))
        self.assertTrue(console.connect())
        tracker = None
        observed = {}
        while (game := console.step()) is not None:
            if game.frame in {539, 659}:
                tracker = ContactTracker(
                    CharacterState(game, 2, frame_data=self.data),
                    AttackType.USMASH,
                    match_id=1,
                    target_port=1,
                    max_ticks=60,
                )
            if tracker is None or tracker.result.finished:
                continue
            result = tracker.observe(CharacterState(game, 2, frame_data=self.data), match_id=1, target_port=1)
            if game.frame in {546, 665, 666, 670, 707}:
                observed[int(game.frame)] = result
            if game.frame == 707:
                break
        self.assertIs(observed[546].outcome, ContactOutcome.AMBIGUOUS)
        self.assertTrue(observed[546].evidence.competing_source)
        self.assertIs(observed[665].outcome, ContactOutcome.PENDING)
        event = observed[666].evidence
        self.assertEqual((event.game_frame, event.action_frame, event.target_hit_by_port), (666, 7, 2))
        self.assertTrue(event.paired_hitlag_onset and event.target_defender)
        self.assertAlmostEqual(event.target_damage, 14.94, places=4)
        for tick in (666, 670, 707):
            self.assertEqual(observed[tick].evidence, event)
            self.assertIs(observed[tick].outcome, ContactOutcome.PROBABLE_HIT)
            self.assertEqual(observed[tick].hit_count, 1)
        self.assertTrue(observed[707].finished)

    def test_replay_guard_counters_do_not_mask_shield_contact(self):
        path = Path(__file__).parent / "test_artifacts/test_game_2.slp"
        console = Console(is_dolphin=False, allow_old_version=True, path=str(path))
        self.assertTrue(console.connect())
        observed = {}
        tracker = None
        while (game := console.step()) is not None:
            if game.frame == 1094:
                tracker = ContactTracker(
                    CharacterState(game, 3, frame_data=self.data),
                    AttackType.FAIR,
                    match_id=2,
                    target_port=2,
                    max_ticks=30,
                )
            if tracker is None:
                continue
            state = CharacterState(game, 3, frame_data=self.data)
            result = tracker.observe(state, match_id=2, target_port=2)
            observed[int(game.frame)] = (game.players[2].action_frame, result)
            if game.frame == 1104:
                break
        self.assertEqual(observed[1098][0], -1)
        self.assertIs(observed[1098][1].outcome, ContactOutcome.PENDING)
        shield = observed[1099][1]
        self.assertIs(shield.outcome, ContactOutcome.PROBABLE_SHIELD)
        self.assertEqual((shield.evidence.game_frame, shield.evidence.action_frame), (1099, 4))
        self.assertTrue(shield.evidence.shield_stun and shield.evidence.paired_hitlag_onset)
        self.assertFalse(shield.evidence.target_defender or shield.evidence.powershield)
        self.assertEqual(shield.hit_count, 0)
        for tick in range(1099, 1105):
            counter, result = observed[tick]
            self.assertEqual(counter, 1 if tick < 1104 else 4, tick)
            self.assertIs(result, shield, tick)

    def test_attempt_identity_frozen_hitlag_and_distinct_multihit_edges(self):
        tracker = self.started()
        hit = self.observe(tracker, 102, self.strike, self.victim)
        self.assertEqual((hit.match_id, hit.request_frame, hit.attack_type), ("round", 100, AttackType.UP_B))
        self.assertEqual((hit.attacker_port, hit.attacker_character), (1, Character.LINK))
        self.assertEqual((hit.target_port, hit.target_character), (2, Character.FOX))
        self.assertIs(hit.outcome, ContactOutcome.PROBABLE_HIT)
        self.assertEqual(hit.evidence.target_damage, 4.25)
        for tick in (102, 103, 104, 104):
            self.assertIs(self.observe(tracker, tick, self.strike, self.victim), hit)
        released = replace(self.victim, is_in_hitlag=False, is_defender_in_hitlag=False)
        self.observe(tracker, 105, replace(self.opener, action_frame=3), released)
        second = self.observe(tracker, 106, replace(self.strike, action_frame=4), replace(self.victim, percent=18))
        self.assertEqual((hit.hit_count, second.hit_count), (1, 2))
        self.assertEqual((second.evidence.game_frame, second.evidence.action_frame), (106, 4))
        self.assertEqual(second.evidence.target_damage, 2.25)

    def test_hitlag_without_a_new_edge_does_not_confirm_another_hit(self):
        tracker = self.started()
        self.observe(tracker, 102, self.strike, self.victim)
        changed = self.observe(tracker, 103, self.strike, replace(self.victim, percent=19))
        self.assertIs(changed.outcome, ContactOutcome.AMBIGUOUS)
        self.assertEqual(changed.hit_count, 1)
        self.assertFalse(changed.evidence.paired_hitlag_onset)

    def test_shield_power_shield_and_character_specific_stun(self):
        for char, action, power, expected in (
            (Character.FOX, Action.SHIELD_STUN, False, ContactOutcome.PROBABLE_SHIELD),
            (Character.FOX, Action.SHIELD_REFLECT, True, ContactOutcome.PROBABLE_SHIELD),
            (Character.YOSHI, Action(344), False, ContactOutcome.PROBABLE_SHIELD),
            (Character.FOX, Action(344), False, ContactOutcome.AMBIGUOUS),
            (Character.FOX, Action.SHIELD, False, ContactOutcome.AMBIGUOUS),
        ):
            with self.subTest(char=char, action=action):
                target = replace(self.target, character=char)
                tracker = self.request(target=target)
                self.observe(tracker, 101, self.opener, target)
                shield = replace(target, action=action, is_in_hitlag=True, is_powershield=power)
                result = self.observe(tracker, 102, self.strike, shield)
                self.assertIs(result.outcome, expected)
                self.assertEqual(result.hit_count, 0)
                self.assertEqual(result.evidence.powershield, power)
                if power:
                    self.assertFalse(result.evidence.shield_stun)

    def test_whiff_requires_recognized_opener_and_contiguous_return_to_neutral(self):
        tracker = self.started()
        quiet = self.observe(tracker, 102, self.opener, self.target)
        self.assertIs(quiet.outcome, ContactOutcome.PENDING)
        self.assertFalse(quiet.finished)
        end = self.observe(tracker, 103, self.idle, self.target)
        self.assertIs(end.outcome, ContactOutcome.PROBABLE_MISS)
        self.assertIsNone(end.evidence)
        self.assertTrue(end.finished)
        self.assertIs(self.observe(tracker, 103, self.idle, self.target), end)
        self.assertIs(self.observe(tracker, 104, self.strike, self.victim).outcome, ContactOutcome.INVALIDATED)
        for actor in (
            replace(self.opener, action=Action.LINK_SPECIAL_AIR_HI),
            replace(self.opener, action=Action.LANDING),
        ):
            self.assertIs(self.observe(self.started(), 102, actor, self.target).outcome, ContactOutcome.AMBIGUOUS)

    def test_grab_damage_trade_and_interruption_after_hit_preempt_a_chain(self):
        for action in (Action.GRABBED, Action.DAMAGE_FLY_TOP, Action.DAMAGE_GROUND):
            result = self.observe(self.started(), 102, replace(self.idle, action=action), self.target)
            self.assertIs(result.outcome, ContactOutcome.INTERRUPTED)
            self.assertTrue(result.finished)
        struck = replace(
            self.idle,
            action=Action.DAMAGE_HIGH_1,
            last_hit_by_port=2,
            percent=3,
            is_defender_in_hitlag=True,
            is_in_hitlag=True,
        )
        trade = self.observe(self.started(), 102, struck, self.victim)
        self.assertIs(trade.outcome, ContactOutcome.POSSIBLE_TRADE)
        self.assertEqual(trade.evidence.attacker_damage, 3)
        self.assertTrue(trade.finished)
        tracker = self.started()
        self.observe(tracker, 102, self.strike, self.victim)
        self.assertIs(self.observe(tracker, 103, struck, self.victim).outcome, ContactOutcome.INTERRUPTED)

    def test_unpaired_unattributed_contradictory_and_pre_start_events(self):
        for actor, target in (
            (self.idle, self.victim),
            (self.opener, self.victim),
            (self.strike, self.target),
            (self.opener, replace(self.target, percent=20)),
            (self.opener, replace(self.target, last_hit_by_port=3)),
            (replace(self.strike, last_hit_by_port=2), self.victim),
            (self.strike, replace(self.target, action=Action.SHIELD_STUN, is_in_hitlag=True, last_hit_by_port=3)),
            (self.opener, replace(self.target, percent=10)),
            (self.opener, replace(self.target, action=Action.DAMAGE_FLY_TOP)),
            (self.strike, replace(self.victim, last_hit_by_port=3)),
            (self.strike, replace(self.victim, last_hit_by_port=None)),
            (self.strike, replace(self.victim, invulnerable=True)),
            (self.strike, replace(self.victim, action=Action.SHIELD)),
            (self.strike, replace(self.victim, is_defender_in_hitlag=False)),
            (self.strike, replace(self.victim, percent=self.target.percent)),
            (replace(self.strike, percent=5), self.victim),
            (replace(self.strike, action=Action.UPSMASH), self.victim),
        ):
            with self.subTest(actor=actor.action, target=target.action, percent=target.percent):
                result = self.observe(self.request(), 101, actor, target)
                self.assertIs(result.outcome, ContactOutcome.AMBIGUOUS)
                self.assertTrue(result.finished)
                self.assertEqual(result.hit_count, 0)

    def test_extra_port_follower_and_disappearing_item_prevent_direct_attribution(self):
        for source in ("extra", "nana", "item", "departed item"):
            with self.subTest(source=source):
                tracker = self.started(projectiles=[Projectile(owner=1)] if source == "departed item" else [])
                view = self.view(102, self.strike, self.victim)
                if source == "extra":
                    view.game_state.players[3] = self.opener
                elif source == "nana":
                    view.game_state.players[2] = replace(self.victim, nana=self.idle)
                elif source == "item":
                    view.game_state.projectiles.append(Projectile(owner=2))
                result = tracker.observe(view, match_id="round", target_port=2)
                self.assertIs(result.outcome, ContactOutcome.AMBIGUOUS)
                self.assertTrue(result.evidence.competing_source)

    def test_rewound_conflicting_skipped_and_missing_ticks_never_complete_a_route(self):
        for tick in (100, 101, 103):
            for actor, target in ((self.strike, self.victim), (self.idle, self.target)):
                result = self.observe(self.started(), tick, actor, target)
                self.assertIs(result.outcome, ContactOutcome.AMBIGUOUS)
                self.assertTrue(result.finished)
        tracker = self.started()
        self.observe(tracker, 102, self.strike, self.victim)
        self.assertIs(self.observe(tracker, 104, self.idle, self.victim).outcome, ContactOutcome.AMBIGUOUS)

    def test_changed_context_discards_even_a_previous_hit(self):
        for change in ("stock", "attacker stock", "target", "attacker", "match", "fighter", "missing", "menu", "end"):
            with self.subTest(change=change):
                tracker = self.started()
                self.observe(tracker, 102, self.strike, self.victim)
                view = self.view(103, self.strike, self.victim)
                game = view.game_state
                if change == "stock":
                    game.players[2] = replace(self.victim, stock=3)
                elif change == "attacker stock":
                    game.players[1] = replace(self.strike, stock=3)
                elif change == "attacker":
                    view = CharacterState(game, 2, frame_data=self.data)
                elif change == "fighter":
                    game.players[2] = replace(self.victim, character=Character.FALCO)
                elif change == "missing":
                    del game.players[1]
                elif change == "menu":
                    game.menu_state = Menu.CHARACTER_SELECT
                elif change == "end":
                    game.match_pause.match_end_pending = True
                result = tracker.observe(
                    view, match_id="next" if change == "match" else "round", target_port=3 if change == "target" else 2
                )
                self.assertIs(result.outcome, ContactOutcome.INVALIDATED)
                self.assertTrue(result.finished)
                self.assertIsNone(result.evidence)
                self.assertEqual(result.hit_count, 0)

    def test_incomplete_baseline_or_observation(self):
        for change in (
            dict(action=Action.ON_HALO_DESCENT),
            dict(action=Action.ENTRY),
            dict(stock=0),
            dict(action=UnknownAnimation(999)),
            dict(action_frame=0),
            dict(percent=float("nan")),
            dict(is_in_hitlag=None),
            dict(hitlag_left=2),
            dict(is_defender_in_hitlag=True),
        ):
            with self.subTest(change=change):
                target = replace(self.target, **change)
                self.assertIs(self.request(target=target).result.outcome, ContactOutcome.INVALIDATED)
                self.assertIs(self.observe(self.started(), 102, self.idle, target).outcome, ContactOutcome.INVALIDATED)

    def test_budget_never_turns_failed_start_or_frozen_animation_into_miss(self):
        for actor in (self.idle, self.opener):
            tracker = self.request(max_ticks=2)
            for tick in (101, 102):
                self.assertFalse(self.observe(tracker, tick, actor, self.target).finished)
            expired = self.observe(tracker, 103, self.strike, self.victim)
            self.assertIs(expired.outcome, ContactOutcome.AMBIGUOUS)
            self.assertTrue(expired.finished)
        for port in (0, 1, 5):
            with self.assertRaises(ValueError):
                self.request(target_port=port)
        with self.assertRaises(ValueError):
            self.request(max_ticks=0)
        for move in (AttackType.FAIR, AttackType.NEUTRAL_B):
            self.assertIs(self.request(move=move).result.outcome, ContactOutcome.AMBIGUOUS)

    def test_reused_snapshot_and_new_attempt_do_not_replay_contact(self):
        tracker = self.started()
        view = self.view(102, self.strike, self.victim)
        hit = tracker.observe(view, match_id="round", target_port=2)
        self.assertIs(hit.outcome, ContactOutcome.PROBABLE_HIT)
        view.game_state.frame = 103
        self.strike.action_frame = 1
        self.assertIs(tracker.observe(view, match_id="round", target_port=2).outcome, ContactOutcome.AMBIGUOUS)
        fresh = ContactTracker(
            self.view(104, self.idle, self.victim), AttackType.UP_B, match_id="round", target_port=2, max_ticks=20
        )
        result = self.observe(fresh, 105, self.opener, self.victim)
        self.assertIs(result.outcome, ContactOutcome.PENDING)
        self.assertEqual(result.hit_count, 0)
        self.assertIsNone(result.evidence)
