"""Reviewed projections from packaged resource keys to public action frames."""

from melee.enums import Action, Character

# DESNOTE(jbarber, 2026-11-16): Both packaged sources retain raw frame keys
# for these independently checked transitions. Roy's openers (349/358) run
# an extra animation update on entry and are already one-based. Do not extend
# this mapping from actiondata.csv alone; it only describes the Console counter.
# See docs/sweetspot-roster-audit/timing-conflicts.md and branch-frame-origins.md.
PACKAGED_FRAME_OFFSETS = {
    (Character.MARTH, Action.NEUTRAL_ATTACK_2): 1,
    **{(Character.ROY, Action(state)): 1 for state in (*range(350, 358), *range(359, 367))},
}
