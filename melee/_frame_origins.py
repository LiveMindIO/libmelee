"""Separate raw post-frame and packaged resource origins."""

from melee.enums import Action, Character

# Pulls reuse the grab animation, even when Yoshi seeks to a new time.
# Wait and pummel restart at zero. Only Samus's wait already has a True
# flag. See docs/hitbox-phases.md#grab-to-pull.
POST_FRAME_ZERO_STARTS = (
    (Character.DK, (35, 43, 71, 72, 74, 180, 181, 224, 227, 351, 356, 358)),
    (Character.MARTH, (72,)),
    (Character.PEACH, (212, 214)),
    (Character.ZELDA, (212, 214)),
    (Character.CPTFALCON, (350,)),
    (Character.GANONDORF, (350,)),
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

# DESNOTE(jbarber, 2026-11-16): Both packaged sources retain raw frame keys
# for these independently checked transitions. Marth and Roy's openers (349/358) run
# an extra animation update on entry and are already one-based. Do not extend
# this mapping from actiondata.csv alone; it only describes the Console counter.
# See docs/sweetspot-roster-audit/timing-conflicts.md and branch-frame-origins.md.
PACKAGED_FRAME_OFFSETS = {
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

# Tether attacks have historical fighter slots but no catalog poses.
# Do not assume the origin of any future article-aware extraction.
CSV_FRAME_OFFSETS = {
    **PACKAGED_FRAME_OFFSETS,
    **{
        (character, action): 1
        for character in (Character.LINK, Character.YLINK, Character.SAMUS)
        for action in (Action.GRAB, Action.GRAB_RUNNING)
    },
    (Character.LINK, Action(360)): 1,
    (Character.YLINK, Action(360)): 1,
    (Character.SAMUS, Action(357)): 1,
}
