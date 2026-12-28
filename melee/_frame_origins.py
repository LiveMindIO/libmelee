"""Separate raw post-frame and packaged resource origins."""

from melee.enums import Action, Character

# DownWait advances once on entry. Falco's historical flag also shifts
# its loop wraps. See docs/hitbox-phases.md#missed-tech-and-getup-wait.
POST_FRAME_ONE_STARTS = ((Character.FALCO, Action.LYING_GROUND_UP),)

# Pulls reuse the grab animation, even when Yoshi seeks to a new time.
# Wait and pummel restart at zero. Only Samus's wait already has a True
# flag. See docs/hitbox-phases.md#grab-to-pull.
POST_FRAME_ZERO_STARTS = (
    (Character.DK, (35, 43, 71, 72, 74, 180, 181, 351, 356, 357, 358, 359)),
    # Capture waits, damage and releases start at zero even when the other
    # fighter triggers the transition before the first animation update.
    *((Character(fighter), (218, 224, 225, 227, 228, 229, 230)) for fighter in range(27)),
    (Character.MARTH, (72,)),
    (Character.PEACH, (212, 214, 360)),
    (Character.ZELDA, (212, 214)),
    (Character.CPTFALCON, (350,)),
    (Character.GANONDORF, (350,)),
    (Character.PIKACHU, (350,)),
    (Character.PICHU, (350,)),
    (Character.LUIGI, (351,)),
    (Character.FOX, (355,)),
    # PK Thunder 2 carries the same clock as the already flagged air launch.
    (Character.NESS, (361,)),
    # Shouldered victims use the carrier's animation data, not its clock.
    # No dispatch to 269 was found. See docs/hitbox-phases.md#shouldered-clocks.
    *((Character(fighter), (266, 267, 268, 270)) for fighter in range(27)),
    # Common GuardOff and GuardSetOff start at zero; DK is covered above.
    # See docs/hitbox-phases.md#shield-clocks.
    *((Character(fighter), (180,)) for fighter in (0, 2, 4, 7, 8, 9, 10, 11, 12, 16, 19, 20, 23, 24)),
    *((Character(fighter), (181,)) for fighter in (
        0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 16, 18, 19, 20, 21, 22, 23, 24, 26,
    )),
    # Both DownBound orientations start at zero, unlike DownWait.
    (Character.PEACH, (183, 191)),
    (Character.ZELDA, (183, 191)),
    (Character.SAMUS, (191,)),
    # Both DownStand orientations share the same entry. The other 47
    # fighter/orientation pairs already have True flags.
    (Character.FOX, (194,)),
    (Character.PEACH, (186,)),
    (Character.PIKACHU, (186, 194)),
    (Character.JIGGLYPUFF, (186,)),
    (Character.ZELDA, (186, 194)),
    # Giant Punch loop/cancel, Final Cutter and Stone. See
    # docs/hitbox-phases.md#charge-loops-and-cutter.
    (Character.DK, (370, 371, 375, 376)),
    (Character.KIRBY, (388, 390, 391, 392, 394, 397)),
    # Shadow Ball carries charge time into the full loop, including wraps.
    (Character.MEWTWO, (343, 348)),
    # Rollout freezes at zero until the end animation. Startup advances
    # on entry; the two charge loops (348/356) already have True flags.
    (Character.JIGGLYPUFF, (349, 350, 351, 352, 353, 357, 358, 359, 360, 361, 362)),
    (Character.JIGGLYPUFF, (35,)),
    # Common Pass starts at zero; only 7 and 25 have historical increments.
    *((Character(fighter), (244,)) for fighter in range(27) if fighter not in (7, 25)),
    # TurnRun may carry RunBrake time. Both use the same origin.
    *((Character(fighter), (19,)) for fighter in (
        0, 2, 3, 4, 5, 6, 8, 9, 10, 11, 13, 16, 17, 19, 21, 23, 24, 25,
    )),
    *((Character(fighter), (23, 40)) for fighter in (9, 19)),
    *((Character(fighter), (245,)) for fighter in (0, 3, 9, 13, 19, 24)),
    *((Character(fighter), (251,)) for fighter in range(27) if fighter != 25),
    # Sleep entry, wait, wake and grounded bind each restart independently.
    *((Character(fighter), (297, 298, 299, 300)) for fighter in range(27)),
    # Replay-backed pairs only. In particular 345 and 365 are fighter-specific.
    (Character.CPTFALCON, (6, 7, 203)),
    (Character.MEWTWO, (6, 7)),
    (Character.YLINK, (203, 247, 249)),
    (Character.DK, (238, 249)),
    (Character.SAMUS, (264,)),
    (Character.JIGGLYPUFF, (326, 345)),
    (Character.NANA, (365,)),
    # Descent and wait each restart Wait1 at zero. See docs/hitbox-phases.md#halo-clocks.
    (Character.PEACH, (12, 13)),
    (Character.ZELDA, (12,)),
    (Character.SHEIK, (13,)),
    (Character.LUIGI, (13,)),
    # Independent zero entries before and after rebirth, not a Wait1 inference.
    (Character.PEACH, (29,)),
    (Character.ZELDA, (14, 29, 42, 323)),
    # LandingFallSpecial restarts at zero even when EscapeAir advances
    # and lands on the same tick. See docs/hitbox-phases.md#special-landing.
    (Character.PEACH, (43,)),
    (Character.ZELDA, (43,)),
    # Common jump squat, ground jumps, aerial jumps and FallAerial.
    # Only dispatches with an animation and no True row. See docs/hitbox-phases.md#jump-clocks.
    (Character.PEACH, (24, 25, 26, 27, 28, 32)),
    (Character.ZELDA, (24, 25, 26, 27, 28, 32)),
    (Character.NESS, (26,)),
    (Character.POPO, (26,)),
    (Character.NANA, (26,)),
    (Character.MEWTWO, (28,)),
    *((Character(fighter), (32,)) for fighter in (0, 1, 4, 6, 12, 15, 20, 23, 24, 25, 26)),
    # Run, DamageFall and CliffWait. Keep carried time and same-action wraps.
    # See docs/hitbox-phases.md#running-and-ledge-timeouts.
    (Character.PEACH, (21, 38, 253)),
    (Character.ZELDA, (21, 38, 253)),
    *((Character(fighter), (213, 215, 216, 217)) for fighter in range(27) if fighter != Character.SAMUS.value),
    (Character.SAMUS, (213, 215, 217)),
    # LandingAir sets the rate after entry. Supply only the remaining
    # dispatches missing from the True rows and replay-backed pairs above.
    *((Character(fighter), (70, 71, 72, 73, 74)) for fighter in (
        0, 6, 7, 8, 9, 13, 14, 15, 16, 17, 19, 20, 21, 23,
    )),
    (Character.DK, (70, 73)),
    (Character.KIRBY, (70, 71, 72, 73)),
    (Character.BOWSER, (71, 73, 74)),
    (Character.POPO, (70, 71, 73)),
    (Character.NANA, (70, 71, 73)),
    (Character.GAMEANDWATCH, (71, 74, 350, 352)),
    (Character.ROY, (70, 71, 73, 74)),
)

# DESNOTE(jbarber, 2026-11-16): Both packaged sources need the same correction
# for these independently checked transitions. Marth and Roy's openers (349/358) run
# an extra animation update on entry and are already one-based. Do not extend
# this mapping from actiondata.csv alone; it only describes the Console counter.
# See docs/sweetspot-roster-audit/timing-conflicts.md and branch-frame-origins.md.
_SHARED_FRAME_OFFSETS = {
    # Both recordings include an extra tick, unlike the ground action.
    (Character.ZELDA, Action.ZELDA_SPECIAL_AIR_N): -1,
    (Character.FOX, Action(356)): 1,
    (Character.KIRBY, Action.KIRBY_SPECIAL_N_LOOP): 1,
    (Character.KIRBY, Action.KIRBY_SPECIAL_AIR_N_LOOP): 1,
    (Character.KIRBY, Action.KIRBY_SPECIAL_AIR_HI2): 1,
    (Character.DK, Action.DK_SPECIAL_LW_LOOP): 1,
    (Character.LUIGI, Action.TAUNT_RIGHT): 1,
    (Character.CPTFALCON, Action.CPTFALCON_SPECIAL_S): 1,
    (Character.GANONDORF, Action.GANONDORF_SPECIAL_S): 1,
    **{
        (character, Action.LOOPING_ATTACK_MIDDLE): 1
        for character in (Character.FOX, Character.FALCO, Character.CPTFALCON, Character.KIRBY, Character.SHEIK)
    },
    **{
        (Character(fighter), Action.NEUTRAL_ATTACK_2): 1
        for fighter in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14, 15, 17, 18, 20, 22)
    },
    **{
        (Character(fighter), Action.NEUTRAL_ATTACK_3): 1
        for fighter in (0, 2, 6, 8, 17, 20)
    },
    **{
        (Character(fighter), action): 1
        for fighter in (0, 1, 2, 3, 4, 5, 7, 8, 10, 11, 12, 14, 15, 16, 17, 18, 21, 22, 23, 24, 25, 26)
        for action in (Action.GRAB, Action.GRAB_RUNNING)
    },
    **{
        (character, Action(state)): 1
        for character in (Character.MARTH, Character.ROY)
        for state in (*range(350, 358), *range(359, 367))
    },
}

# The release script creates a slot, then transfers it to flight before
# collision. Its static tail and the flight recording share launch time,
# not an action ID. See docs/hitbox-phases.md#carried-launches.
PACKAGED_FRAME_OFFSETS = {
    **_SHARED_FRAME_OFFSETS,
    # Bomber's later recording includes the entry pose; the extractor starts at animation time 1.
    (Character.PEACH, Action.PEACH_SPECIAL_AIR_S_JUMP): 1,
    (Character.FALCO, Action(356)): 1,
    **{(Character.PICHU, Action(motion)): 1 for motion in (347, 352)},
    **{(Character.LUIGI, Action(motion)): 1 for motion in (347, 348, 353, 354)},
}

# DESNOTE(jbarber, 2026-12-26): At these starts the recorder retained raw
# zero at key 1 and dropped raw 1. For later captures require independent
# evidence, not just a zeroindex flag. See docs/hitbox-phases.md#recorder-collisions.
_THUNDER = frozenset(
    (character, Action(motion))
    for character in (Character.PIKACHU, Character.PICHU)
    for motion in (361, 365)
)

CSV_PROMOTED_STARTS = _THUNDER | frozenset(
    (Character(fighter), Action(motion))
    for fighter, motions in (
        (1, (45, 48, 212, 214, 356)),
        (2, (45, 46, 48, 212, 214, 350)),
        (3, (214, 375)),
        (4, (48, 214, 354, 372, 390)),
        (7, (45, 48, 212, 214)),
        (8, (214, 365)),
        (12, (212, 214)),
        (13, (45, 212, 214, 357)),
        (15, (45, 212, 214)),
        (16, (214, 342, 347)),
        (18, (45, 212, 214, *range(350, 358), *range(359, 367))),
        (22, (45, 48, 212, 214)),
        (25, (214, 350)),
        (26, (214, *range(352, 358))),
        *((fighter, (214,)) for fighter in (0, 5, 6, 10, 11, 14, 17, 20, 21, 23, 24)),
    )
    for motion in motions
)

CSV_FRAME_OFFSETS = {
    **_SHARED_FRAME_OFFSETS,
    # The first movement delta belongs to counter 1. The static pose already uses 1.
    (Character.ZELDA, Action.ZELDA_SPECIAL_AIR_HI): -1,
    # The lone air release row is keyed 2 on a clock frozen at public 1.
    (Character.JIGGLYPUFF, Action.JIGGLYPUFF_SPECIAL_AIR_N_CHARGE_RELEASE): -1,
    (Character.DK, Action.DK_SPECIAL_AIR_N_LOOP): 1,
    (Character.NESS, Action.NESS_SPECIAL_AIR_HI): 1,
    (Character.MEWTWO, Action.MEWTWO_SPECIAL_N_LOOP): 1,
    (Character.MEWTWO, Action.MEWTWO_SPECIAL_AIR_N_LOOP): 1,
    # Full charge starts mid-cycle. Key 1 fits raw 1, not a promoted zero.
    (Character.MEWTWO, Action.MEWTWO_SPECIAL_N_LOOP_FULL): 1,
    (Character.MEWTWO, Action.MEWTWO_SPECIAL_AIR_N_LOOP_FULL): 1,
    **dict.fromkeys(_THUNDER, 1),
    (Character.PIKACHU, Action(350)): 1,
    (Character.PICHU, Action(350)): 1,
    (Character.LUIGI, Action(351)): 1,
    # Tethers have historical fighter slots but no catalog poses.
    **{
        (character, action): 1
        for character in (Character.LINK, Character.YLINK, Character.SAMUS)
        for action in (Action.GRAB, Action.GRAB_RUNNING)
    },
    (Character.LINK, Action(360)): 1,
    (Character.YLINK, Action(360)): 1,
    (Character.SAMUS, Action(357)): 1,
}


def csv_public_frame(character: Character, action: Action, source_frame: int) -> int:
    """Translate one recorded key, without filling an unrecorded frame."""
    pair = character, action
    if source_frame == 1 and pair in CSV_PROMOTED_STARTS:
        return 1
    return source_frame + CSV_FRAME_OFFSETS.get(pair, 0)
