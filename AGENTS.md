# AGENTS.md

Keep gameplay in botmelee. Core owns `melee.hitbox_phases` because `FrameData` uses physical phase geometry without bot move aliases.

## Commands

```bash
python -m pip install .
python test.py
uv python install 3.13
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python .
.venv/bin/python test.py
```

## Forgejo CI

- GitHub retains the upstream cross-platform and live-emulator workflows.
- Forgejo runs `.forgejo/workflows/test.yml` on Linux only for Python 3.11
  through 3.13. It intentionally excludes Windows, macOS, and the live Dolphin
  test that requires an external Melee ISO.
- Forgejo pins uv explicitly so `setup-uv` does not depend on the remote latest-
  version manifest during every matrix job.
- Forgejo is the `origin` remote. The LiveMindIO GitHub fork is `mirror`.

## Post-frame telemetry

- `last_hit_by_port` converts Slippi's zero-based `0x20` player index to a port;
  non-player values yield `None`. This field can be stale. `is_in_hitlag` reads
  bit `0x20` of byte `0x27` even on replays predating the 3.8 remaining counter.
  Defender bit `0x10` excludes shield hitlag. See the
  [post-frame spec](https://github.com/project-slippi/slippi-wiki/blob/master/SPEC.md#post-frame-update).
  This fork uses the extended packet tail for ECB, so do not assume stock 3.16
  instance ID offsets apply.

- Slippi post-frame offset `0x34` exposes the current hurtbox collision state:
  vulnerable, invulnerable, or intangible. `PlayerState.invulnerable` maps the
  latter two states to `True`.
- `PlayerState.invulnerability_left` remains only for historical API
  compatibility. Current Slippi telemetry has no remaining-frame countdown, so
  parsed states retain its default `0`. Do not restore action-based heuristic
  countdown tracking; callers must use `PlayerState.invulnerable`.
- Halo descent can report hurtbox collision state zero. The boolean preserves
  that packet, not overall targetability; tactical code may separately exclude
  halo/entry actions without inventing a post-respawn timer.
- [Halo descent and wait](docs/hitbox-phases.md#halo-clocks) each start at
  public 1. A wait animation wrap does not signify another respawn.

## Frame evidence

- Shared `FrameData` reads must not insert missing defaultdict keys.
  `predict_contact` reports unknown movement/geometry and mirrors recorded X
  by the action's starting facing. Live velocity stays in world coordinates.
  Legacy `in_range` adds recorded X unchanged, skips missing samples and has
  an ambiguous zero. See [prediction limits](docs/hitbox-phases.md#prediction-limitations).
  `ActionSummary.timing` distinguishes IASA flags from last-key estimates.
  Neither `frame_count` nor `total_frames` establishes animation duration.

- [Normal attack clocks](docs/sweetspot-roster-audit/normal-frame-origins.md)
  use native entry and ordered wait replay, not just matching resource keys.
  Samus forward air has correct activity but mismatched static geometry.
  Do not resample poses or reinterpret projectile markers as fighter slots.
- Reviewed hitbox labels live in `melee/hitbox_phase_labels.csv` (schema 1).
  Preserve exact signatures and current frame values; do not infer new labels
  or blindly shift catalog frames. Public action frames start at 1. Match
  annotations in catalog coordinates, then translate reviewed public phase/frame
  keys once without resampling geometry. See [the frame-origin contract](docs/hitbox-phases.md#frame-origins)
  and [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61) before changing
  timing, prediction, or catalog generation.
- Keep Console's reviewed `POST_FRAME_ZERO_STARTS` additions and
  `POST_FRAME_ONE_STARTS` removals separate from packaged offsets. Preserve
  the origin across DK 224/227 and [grab → pull](docs/hitbox-phases.md#grab-to-pull)
  (212→213, 214→215). Tether pulls retain grab time; Yoshi's standing
  pull can seek. Wait 216 and pummel 217 start fresh, including the
  return to wait. Samus 216 already has a `True` flag.
- Common platform drop 244 starts at raw zero. IDs 7 and 25 already
  increment via `actiondata.csv`; apply the supplement only to the rest.
- Capture waits, damage and releases use raw + 1 even when the first
  packet has advanced to public 2. Keep pulls 223/226 unshifted.
- TurnRun can carry RunBrake time; preserve walk-cycle zeros. Sleep
  and grounded bind use independent victim clocks. See
  [movement and status reactions](docs/hitbox-phases.md#movement-and-status-reactions)
  for the replay-backed exceptions, especially Nana 365 and Puff 345.
  Never infer a new start from a wrapped or truncated counter. Read sparse
  frame rows without inserting empty entries into shared `FrameData`.
  [Grabs and follow-up jabs](docs/sweetspot-roster-audit/branch-frame-origins.md#grabs-and-follow-up-jabs)
  use explicit pairs. Peach and Zelda 212/214 override the historical
  Console flags but already have adjusted package keys, as does Peach jab 2.
  Nana's CSV copies Popo's. Falcon `2:46` ends at public 12 in the
  CSV; never generate a row from the script clear at public 13.
  [Grounded side-B detection](docs/sweetspot-roster-audit/branch-frame-origins.md#grounded-side-b-activation)
  starts action 350 at raw zero for Falcon and Ganondorf. Map the counter
  and packaged keys separately. Preserve startup 349/351 and absent 352.
  [Aerial landings](docs/hitbox-phases.md#aerial-landings) start at raw
  zero before rate changes. Game & Watch uses 350/351/352 instead of
  70/72/73. Do not fill gaps in the four recorded landing attacks.
  Five absolute-wait rapid jabs use the counter within each loop.
  [Hand Slap and Luigi's taunt](docs/sweetspot-roster-audit/branch-frame-origins.md#hand-slap-and-luigis-taunt)
  already have zero-based Console flags. Only the packaged keys shift.
  Hand Slap uses a fresh loop counter and floor-dependent hitbox placement.
  `TimingEvidence.removed_console_zero_start` follows `POST_FRAME_ONE_STARTS`
  (Falco 184), independently of additional zero starts and packaged keys.
  `TimingEvidence.packaged_frame_offset` follows `CSV_FRAME_OFFSETS`,
  including six tether grabs and three aerials without catalog poses. Reserve
  `PACKAGED_FRAME_OFFSETS` for catalog projection. Keep projectile markers
  distinct from enabled fighter slots and
  script clears distinct from article-driven disables.
  Use `csv_public_frame` for recorded rows, not addition. [Thunder](docs/hitbox-phases.md#recorder-collisions)
  kept raw zero at key 1, lost raw 1 and wraps without reactivation.
  [Roy 352–357](docs/sweetspot-roster-audit/branch-frame-origins.md#grounded-movement-at-entry)
  also lack public 2. Only compare grounded displacement away from edges.
  [Running grabs](docs/sweetspot-roster-audit/branch-frame-origins.md#running-grabs-with-animation-driven-movement)
  retain public 1 for all 27 IDs. Only Peach and Zelda also retain 2.
  A missing row is not an observed clear. [Fox and Falco 356](docs/hitbox-phases.md#up-special-launches)
  have the same static pose keys but different movement coverage and travel limits.
  [Skull Bash and Green Missile](docs/hitbox-phases.md#carried-launches)
  carry release time into flight at public 5. Static release poses are
  not flight recordings or proof of same-action collision.
  [Zelda](docs/hitbox-phases.md#zelda) 342 subtracts one from catalog
  and CSV keys; 354 subtracts one from CSV only. Never shift Console
  or infer collision from the reappearance movement row.
  [Kirby 390, DK 375 and Ness 365](docs/hitbox-phases.md#charge-loops-and-cutter)
  lack public row 2. Only Cutter also shifts catalog keys. Its opening
  pose samples raw 1, not the first activation at raw 0. Do not shift
  every recording when correcting a Console clock.
  [Peach Bomber 360](docs/hitbox-phases.md#peach-bomber) has both
  opening CSV rows. Add one to Console and catalog keys only. Detection
  at 1–10 is not explosion damage.
  [Inhale 354/372](docs/hitbox-phases.md#inhale) wraps on an 18-frame
  clock. Preserve CSV 1, omit 2 and start poses at 2. Landing can keep
  the air slot instead of creating both grounded slots.
  [Shadow Ball](docs/hitbox-phases.md#shadow-ball) carries an eight-frame
  clock into full charge. CSV 1 fits raw 0 on 342/347 but raw 1 on
  343/348. Project full-charge CSV 1–7 to 2–8; key 2's ownership
  remains uncertain. Keep static poses; pulses drift across wraps.
  [Rollout](docs/hitbox-phases.md#rollout) freezes at public 1 from
  charge through release, turn and hit. Only the air release CSV key
  moves (2→1). Keep both static pose sets; lack of future movement
  does not establish a clear. Startup and end counters advance. Puff
  platform drop and helpless fall restart at 1 on their own clocks.

- [Jump clocks](docs/hitbox-phases.md#jump-clocks) restart independently.
  Use the final public squat frame for wavedash input. Peach's approximate
  double-jump height uses elapsed time, not a one-based counter.
- [Special landing](docs/hitbox-phases.md#special-landing) starts at raw 0;
  air dodge starts at raw 1 and can land before any dodge packet appears.
  Preserve the landing rate, including skipped and repeated public keys.
- [Run, CliffWait and DamageFall](docs/hitbox-phases.md#running-and-ledge-timeouts)
  can wrap to public 1 without a new action. A ledge wait wrap does not
  reset intangibility or the timeout.
- [Missed tech](docs/hitbox-phases.md#missed-tech-and-getup-wait) starts
  at raw 0. DownWait starts at 1 and can wrap to zero, including Falco 184.
  Its reported stun counter times automatic getup. Do not treat it as
  hitstun or extend the exemption to damage while down.
- [Common shield release and stun](docs/hitbox-phases.md#shield-clocks)
  start at raw 0. Preserve frozen and skipped keys, negative guard
  sentinels and raw-one ground dodges. Yoshi has separate shield actions.

## CSS Menu Helper

- `MenuHelper.choose_character()` uses the usual 1.5-unit horizontal tolerance
  toward the roster interior, but Pichu's left edge and Roy's right edge use a
  tighter 0.8-unit tolerance. Those outer slots have narrower safe cursor margins;
  widening either edge can make the helper press A outside the portrait.
- On offline CSS, the Extract Menu Info character is authoritative before the
  helper presses A. If that character disagrees while the token is inside the
  approximate target bounds, the helper moves toward the estimated portrait
  center instead; this escapes tolerance overlap with an adjacent card.
