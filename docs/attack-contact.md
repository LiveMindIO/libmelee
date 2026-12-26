# Choosing and observing one attack

`resolve_attack_variants`, `preview_attack`, `ContactTracker` and `ContactOutcome` are exported
from `melee.bot`. They read snapshots. They never apply input, change montage
success or select tactics.

## Before input

Use the current `CharacterState` with shared `FrameData`. After checking
targetability and recovery safety, a grounded bot could prefer a reviewed
down-tilt tipper and fall back to a separately supported jab:

```python
for move in (AttackType.DTILT, AttackType.JAB):
    starts = preview_attack(attacker, move, target_port=target.port)
    if len(starts) == 1 and any(
        p.contact.outcome == "estimated_contact"
        and (move is AttackType.JAB or p.phase.spot == "sweet")
        for p in starts[0].phases
    ):
        break
else:
    return reset_spacing()
tracker = ContactTracker(attacker, move, match_id=match_number,
                         target_port=target.port, max_ticks=attempt_budget)
if tracker.result.finished:
    return reset_spacing()
# Retain the tracker alongside the one owner of this attack request.
```

`resolve_attack_variants` supplies the candidate identities. `eligible` uses move-specific start gating and vetoes
observed hitlag. It cannot see every engine input gate. `horizontal_axis`
describes absolute input intent for horizontal moves, not the resulting facing.
`family_actions` includes recognition states such as landings, later jabs and
charge phases. Never select the first family member or CSV row as a start.

Direct normal starts and Link, Young Link, Fox, Falco, Marth and Roy Up-B
entries are supported. For Link, 356 is the grounded opener and 357 the aerial
one; Fox uses 353/354 to start, with 356/357 appearing later. Kirby dash attack
starts only on grounded 351. Action 352 continues it off a ledge and belongs
only to the family. Neither 352 nor the legacy `SimpleControls` action 50
confirms startup. Unsupported starts and ineligible inputs yield empty
`start_actions`. A known identity supplies no timing, reach or interruptibility
guarantee. See [frame and pose limits](hitbox-phases.md#frame-origins).

`preview_attack` returns one `AttackPreview` per supported start in action-ID
order. Supply another port from 1–4. A missing target or no starts returns `()`.
Each preview keeps its exact action even when all data is absent.

- `timing` reports sample bounds, gaps and IASA provenance. Only a recorded
  flag supplies `recorded_iasa_frame`. Neither it nor the last sample proves
  recovery time. `csv_contact` uses the historical slots without target flags.
- `phases` holds one `PhasePreview` per physical phase. Its `phase` contains
  inclusive public frames, optional `spot` and `label`, poses and combat flags.
  Compare `phase.spot` with `"sweet"` or `"sour"` only for reviewed variants.
  An empty tuple means no catalog evidence. A missing label leaves the phase
  usable. Never transfer a CSV prediction to a specific hitbox.
- `forward_reach` and `backward_reach` measure static pose extents in the
  assumed facing, excluding travel and defender size. Incomplete poses leave
  reach unknown. Each `contact` uses `FrameData.predict_contact` with the
  exact hitbox and phase. Missing movement, including public frame 1, can
  leave contact unknown even with recorded poses. Missing samples stay absent.
- The projection starts immediately from current motion, sampling from
  public frame 1 on a private copy. `facing_right` assumes the requested
  direction for absolute horizontal normals and current facing otherwise.
  It uses unit animation speed and a stationary defender. Input delay, charge,
  blending, hitlag, competing hitboxes and future movement can change the result.
  A returned frame is an animation key. Use live state for elapsed ticks and
  actionability. See [prediction limits](hitbox-phases.md#prediction-limitations).

## After input

On every subsequent game tick, pass the current match and selected target,
even when they differ from the request. Example decision inside a bot:

```python
result = tracker.observe(attacker, match_id=match_number, target_port=target.port)
if recovery_required():
    return recover()
if result.outcome is ContactOutcome.PROBABLE_SHIELD:
    return disengage()
if result.outcome in (ContactOutcome.PENDING, ContactOutcome.PROBABLE_HIT) and not result.finished:
    return keep_observing()
if result.outcome is ContactOutcome.PROBABLE_HIT and follow_up_safe_now(attacker, target):
    return consider_follow_up()
return reset_spacing()
```

The route functions are illustrative decisions. Recheck eligibility, target,
movement and safety before committing input, including on a branch's next tick.
Retire the tracker on completion, cancellation, recovery or a new request.

* Identity comprises match, ports, characters, requested attack and game tick.
  Only the previous tick and latest result are retained. `max_ticks` bounds
  elapsed game ticks, including frozen animation. Exceeding it is ambiguous.
  Evidence has the event's game tick and the attacker's observed one-based
  action frame on that tick, which can be an interruption animation.
* A probable direct hit needs the actual opener, both fighters entering hitlag,
  positive target damage, defender status, matching last-hitter port and no
  conflicting shield, vulnerability or source evidence. The last hitter can
  persist between attacks. Shield stun or a powershield in guard with paired
  hitlag and no damage or defender flag supports probable shield contact.
  The two signals are separate: a powershield flag alone can occur without
  contact. In `test_game_2.slp`, DK holds guard at −1 on tick 1098. Shield
  stun starts at [raw 0, public 1](hitbox-phases.md#replay-counter-witnesses)
  on tick 1099 and stays at 1 through tick 1103. The contact evidence records
  Marth's attack frame 4 once, independently of DK's counter.
  Additional ports, followers or items on either adjacent snapshot prevent
  direct attribution, even if unrelated. Hidden sources may still be missed.
* `outcome` tracks the latest evidence. `hit_count` counts distinct probable
  hit edges, never repeated frozen frames. A later shield, interruption,
  possible trade or ambiguity can supersede a hit. Never branch on count alone.
  A probable miss requires a recognized opener returning to common ground
  movement or neutral fall without observed contact. Other transitions, including
  untracked later phases, are ambiguous. Zero-damage and no-hitlag moves are
  not reliably detectable.
* Identical observations are idempotent. Conflicting duplicates, gaps, rewinds
  and animation restarts end attribution. Missing hitlag flags, missing fighters,
  inactive states and match, stock, character or port changes invalidate it.
  `finished` ends observation; it does not mean success or actionable input.
  A later tick cannot reuse a finished result.
