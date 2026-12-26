"""Pre-input estimates for the exact opening actions supported by a snapshot."""

from dataclasses import dataclass, replace

from melee.bot.attack_variants import resolve_attack_variants
from melee.bot.character_state import AttackType, CharacterState, StickReferenceAxis
from melee.bot.hitbox_phases import HitboxPhase, HitboxPhaseError, select_hitbox_phases
from melee.enums import Action, Character
from melee.framedata import ContactPrediction, TimingEvidence
from melee.gamestate import PlayerState


@dataclass(frozen=True, slots=True)
class PhasePreview:
    """One catalog phase. Reach is pose extent relative to the fighter, excluding travel."""

    hitbox_id: int
    phase: HitboxPhase
    forward_reach: float | None
    backward_reach: float | None
    contact: ContactPrediction


@dataclass(frozen=True, slots=True)
class AttackPreview:
    """Independent historical CSV and physical phase evidence for one possible opener."""

    character: Character
    action: Action
    facing_right: bool
    timing: TimingEvidence
    csv_contact: ContactPrediction
    phases: tuple[PhasePreview, ...]


def _phase_previews(
    state: CharacterState, opener: PlayerState, action: Action, target: PlayerState
) -> tuple[PhasePreview, ...]:
    try:
        groups = select_hitbox_phases(opener.character, action)
    except HitboxPhaseError:
        return ()
    data = state.frame_data
    previews = []
    for group in groups:
        for phase in group.phases:
            selector = dict(hitbox_id=group.hitbox_id, phase_id=phase.phase_id)
            complete = len(phase.frames) == phase.end_frame - phase.start_frame + 1
            previews.append(
                PhasePreview(
                    group.hitbox_id,
                    phase,
                    data.range_forward(opener.character, action, 0, **selector) if complete else None,
                    data.range_backward(opener.character, action, 0, **selector) if complete else None,
                    data.predict_contact(opener, target, state.game_state.stage, **selector),
                )
            )
    return tuple(previews)


def preview_attack(state: CharacterState, attack_type: AttackType, *, target_port: int) -> tuple[AttackPreview, ...]:
    """Estimate immediate startup from current motion against a stationary target.

    Absolute horizontal normals assume the requested facing. The predictor
    excludes input delay, charge time, target response and hitbox priority.
    Empty results mean no supported start or missing target. An empty phase
    tuple means no catalog evidence. CSV slots cannot identify a named phase.
    """
    if target_port == state.port or state.port not in range(1, 5) or target_port not in range(1, 5):
        raise ValueError("preview requires distinct ports from 1 through 4")
    player = state.player()
    target = state.game_state.players.get(target_port)
    if player is None or target is None:
        return ()
    variants = resolve_attack_variants(state, attack_type)
    facing_right = player.facing_right()
    if attack_type in {AttackType.LTILT, AttackType.RTILT, AttackType.LSMASH, AttackType.RSMASH}:
        facing_right = variants.horizontal_axis is StickReferenceAxis.RIGHT
    previews = []
    for action in sorted(variants.start_actions, key=lambda a: a.value):
        # DESNOTE(Jacob Barber, 2026-12-26): predict_contact starts strictly AFTER
        # the supplied frame. Zero on this copy includes public sample 1 and
        # makes a missing first movement sample visible. See libmelee #66.
        opener = replace(player, action=action, action_frame=0, facing=facing_right)
        previews.append(
            AttackPreview(
                variants.character,
                action,
                facing_right,
                state.frame_data.timing_evidence(variants.character, action),
                state.frame_data.predict_contact(opener, target, state.game_state.stage),
                _phase_previews(state, opener, action, target),
            )
        )
    return tuple(previews)
