"""Separate raw post-frame and packaged resource origins."""

from melee.enums import Action, Character

# Missing from actiondata.csv. Pulls 213/215 inherit the grab's zero origin
# even though they enter mid-animation. See docs/hitbox-phases.md#grab-to-pull.
POST_FRAME_ZERO_STARTS = (
    (Character.DK, (35, 43, 71, 72, 74, 180, 181, 213, 215, 216, 224, 227, 351, 356, 358)),
    (Character.MARTH, (72, 213, 215, 216)),
)

# DESNOTE(jbarber, 2026-11-16): Both packaged sources retain raw frame keys
# for these independently checked transitions. Marth and Roy's openers (349/358) run
# an extra animation update on entry and are already one-based. Do not extend
# this mapping from actiondata.csv alone; it only describes the Console counter.
# See docs/sweetspot-roster-audit/timing-conflicts.md and branch-frame-origins.md.
PACKAGED_FRAME_OFFSETS = {
    **{
        (character, Action.NEUTRAL_ATTACK_2): 1
        for character in (Character.MARTH, Character.FOX, Character.FALCO, Character.CPTFALCON)
    },
    (Character.CPTFALCON, Action.NEUTRAL_ATTACK_3): 1,
    **{
        (character, action): 1
        for character in (Character.MARTH, Character.DK)
        for action in (Action.GRAB, Action.GRAB_RUNNING)
    },
    **{
        (character, Action(state)): 1
        for character in (Character.MARTH, Character.ROY)
        for state in (*range(350, 358), *range(359, 367))
    },
}
