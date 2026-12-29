"""Check animation, hitlag and getup clocks against independent launch recordings."""

import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

import melee
from frame_witness import CounterStream
from melee.bot.character_state import CharacterStatus, get_state, in_hitstun

FIXTURE = Path(__file__).with_name("test_artifacts") / "knockdown_clocks.jsonl"
# (target, Fox release) -> (first bounce frame, bounce motion)
BOUNCES = {
    (9, 324): (398, 183),
    (19, 324): (402, 183),
    (9, 289): (365, 191),
    (19, 289): (369, 191),
    (13, 314): (397, 191),
    (22, 314): (362, 183),
}


def samples(spans: list[list[int]]):
    for start, motion, raw, old, timer, lag, flags, air, hurt, length in spans:
        for i in range(length):
            step = 0 if lag else i
            remaining = timer - step if motion in (90, 184, 192) else timer
            yield start + i, motion, raw + step, old + step, max(0, remaining), max(0, lag - i), flags, air, hurt


class KnockdownClockTests(unittest.TestCase):
    def test_launch_bounce_wait_and_automatic_stand(self) -> None:
        data = FIXTURE.read_bytes()
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), "71cd3cdc3f5cc57e4b253bec87c55ede1416e9180c028b58a12512a662749d58"
        )
        trials = list(map(json.loads, data.splitlines()))
        self.assertCountEqual(
            [(r["fighter"], r["release"], r["port"]) for r in trials],
            [(*key, port) for key in BOUNCES for port in (1, 2)],
        )
        frames = melee.FrameData()
        for run in trials:
            fighter, release = run["fighter"], run["release"]
            with self.subTest(fighter=fighter, release=release, port=run["port"]):
                impact, freeze = (294, 10) if release == 289 else (316, 11)
                bound, bounce = BOUNCES[fighter, release]
                wait = bound + 26
                stand = wait + 220
                stream = CounterStream()
                rows = list(samples(run["spans"]))
                self.assertEqual([row[0] for row in rows], list(range(impact, stand + 30)))
                for t, motion, raw, old, timer, lag, flags, air, hurt in rows:
                    player = stream.step(
                        fighter, motion, raw, air=bool(air), hurt=hurt, counter=timer, hitlag=lag, flags=flags
                    )
                    self.assertEqual(player.hitstun_frames_left, timer)
                    self.assertEqual(player.hitlag_left, max(0, impact + freeze - t))
                    self.assertEqual(player.is_defender_in_hitlag, bool(lag))
                    self.assertEqual(player.invulnerable, bool(hurt))
                    self.assertEqual(in_hitstun(player, frames), bool(flags & 0x200))
                    if t < bound:
                        elapsed = max(0, t - impact - freeze + 1)
                        if elapsed < 59:
                            self.assertEqual((motion, raw), (90, elapsed + 1))
                            status = (
                                CharacterStatus.HitLag
                                if lag
                                else (CharacterStatus.Hitstun if timer else CharacterStatus.InAir)
                            )
                        else:
                            self.assertEqual((motion, raw), (38, elapsed - 59))
                            status = CharacterStatus.Tumbling
                    elif t < wait:
                        self.assertEqual((motion, raw, timer), (bounce, t - bound, 6 if fighter == 22 else 0))
                        status = CharacterStatus.Downed
                    elif t < stand:
                        key = (t - wait + 1) % (100 if fighter == 13 else 70)
                        self.assertEqual((motion, raw, timer), (bounce + 1, key, stand - t))
                        status = CharacterStatus.Downed
                    else:
                        self.assertEqual((motion, raw, timer), (bounce + 3, t - stand, 0))
                        status = CharacterStatus.Downed
                    self.assertIs(get_state(player, frames), status)
                    expected = raw + int(motion not in (90, 184, 192))
                    self.assertEqual(player.action_frame, expected)
                    correction = int(motion == bounce and fighter != 22) - int(motion == 184 and fighter == 22)
                    self.assertEqual(player.action_frame - old, correction)

    def test_bounce_rows_do_not_prove_duration(self) -> None:
        data = melee.FrameData()
        lengths: Counter[int] = Counter()
        for fighter in range(27):
            character = melee.Character(fighter)
            for bounce, wait in ((183, 184), (191, 192)):
                action = melee.Action(bounce)
                last = 26 if fighter in (9, 19) else 25
                lengths[last] += 1
                self.assertEqual(data.last_roll_frame(character, action), last)
                self.assertEqual(set(data.framedata[character][action]), set(range(1, last + 1)))
                self.assertFalse(data.is_attack(character, action))
                self.assertNotIn(melee.Action(wait), data.framedata[character])
        self.assertEqual(lengths, {25: 50, 26: 4})
