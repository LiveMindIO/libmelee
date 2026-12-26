"""Separate raw post-frame and packaged resource origins."""

from melee.enums import Action, Character

# Ordinary pulls inherit grab time. Yoshi can remap standing pull, and the
# tether callbacks depend on items. Peach and Zelda's grab entries override
# historical False flags. See docs/hitbox-phases.md#grab-to-pull.
POST_FRAME_ZERO_STARTS = (
    (Character.DK, (35, 43, 71, 72, 74, 180, 181, 213, 215, 216, 224, 227, 351, 356, 358)),
    (Character.MARTH, (72, 213, 215, 216)),
    (Character.PEACH, (212, 213, 214, 215)),
    (Character.ZELDA, (212, 213, 214, 215)),
    (Character.YOSHI, (215,)),
    (Character.CPTFALCON, (213, 215, 350)),
    (Character.GANONDORF, (213, 215, 350)),
    *((Character(fighter), (213, 215)) for fighter in (
        0, 1, 4, 5, 7, 8, 10, 11, 12, 15, 16, 17, 21, 22, 23, 24, 26,
    )),
)

# DESNOTE(jbarber, 2026-11-16): Both packaged sources retain raw frame keys
# for these independently checked transitions. Marth and Roy's openers (349/358) run
# an extra animation update on entry and are already one-based. Do not extend
# this mapping from actiondata.csv alone; it only describes the Console counter.
# See docs/sweetspot-roster-audit/timing-conflicts.md and branch-frame-origins.md.
PACKAGED_FRAME_OFFSETS = {
    (Character.CPTFALCON, Action.CPTFALCON_SPECIAL_S): 1,
    (Character.GANONDORF, Action.GANONDORF_SPECIAL_S): 1,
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
