# AGENTS.md

The opt-in `Bot` container has exactly three roles, no fallback or logger
state. `BotLifecycle` supplies shared logging and listener behavior without
requiring character or stage hooks. Keep V1 `BaseBot` and `BotProtocol`
signatures unchanged. `melee.utils.listener` owns listener identity; the
old module reexports those objects. `MatchupHistory` has no host IDs.
Do not derive controller ports from tuple positions.

V2 policies receive `game_tick(controls, custom)`, not a raw controller.
Authors retain and tick `Attempt`s, choose release and cancellation timing,
and can compose actions in order. Reuse `MontageExecutor` for eligibility,
timeouts and same-frame deduplication per attempt. Do not add an implicit
action scheduler. Hosts call `finish_frame()` before committing idle frames.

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

## Bot Protocol And Base

- `BotProtocol` declares `ban_stage` / `choose_stage` with immutable
  `StageSelectionHistory` and a tuple of remaining `Stage`s. Return one stage
  or `None` for the embedding runtime's default. `BaseBot` provides nonabstract
  `None` defaults. History/rates/provenance are supplied by the embedding runtime;
  libmelee performs no persistence or controller input for these hooks.

- `BotProtocol[A].game_tick` receives `custom: A` as its final argument. The
  embedding application owns that payload's type and semantics; libmelee does
  not interpret it. `CrowdControl` is a deprecated compatibility alias.
- New bots should subclass `BaseBot[A]`, which explicitly implements
  `BotProtocol[A]`, and call `super().__init__()`. It owns
  logger injection, `_active_strategy`, `_active_montage`, and private listener
  collections exposed through `add_*_listener` / `get_*_listeners`. Setters notify
  cached ordered listeners with `(previous, current)` after identity changes.
  Its first strategy-change listener detaches from the previous strategy, subscribes
  to the current strategy's montage changes, and mirrors that montage immediately.
  Built-in lifecycle listeners log strategy changes and exit reasons plus montage
  name changes at DEBUG.
- `Strategy[A]` is a stateful abstract base. Implementations pass a name and
  description to `super().__init__()` and implement `tick(...) -> Continue | Exit`.
  Base `game_tick` notifies listeners registered through `add_exit_listener` with
  the returned `Exit`. Each strategy also owns `_active_montage` and the same
  montage getter, setter, and change-listener collection as `BaseBot`; strategy
  instances may be created multiple times during a match and keep independent state.

## Listeners

- `Listener[P, R]` is a callable with a stable string `identifier`.
  `Listener.create(identifier, callback)` returns a `SimpleListener`.
- `ListenerOrCallable[P, R]` is the shared registration type for either a named
  listener or a plain callable; listener-owning APIs must use this alias.
- `Listeners[P, R]` stores listeners by identifier and caches an immutable tuple
  in execution order. Lookup and `get_all()` are O(1); replacing an identifier
  retains its position. Plain callables receive generated UUID identifiers.

## Input Montages

- `MontageExecutor(montage, max_wait_frames=N)` optionally owns a chain.
  Mirror `executor.current` with `Strategy.set_active_montage` before the first
  tick and after each tick or cancel. Each node gets N missed starts before it
  must start; its own `frame_limit` still controls active ticks, including
  technique-specific hitlag allowances. The first tick or cancel wins per
  advancing `GameState.frame`; branches and fallbacks run on later frames.
  A live chain returns `None`; terminal calls retain `MontageEnd` or the
  original `Abort`. Use `cancel(..., follow_fallback=False)` instead of ticking
  when switching to recovery. Begin recovery input on the next advancing frame.
  Waiting never takes input ownership; successful holds remain latched.
- `melee.bot.InputMontage` instances are single-use, short-lived input sequences.
- Each montage accepts an optional name and otherwise uses its concrete class name.
  Shipped concrete montages provide concise human-readable names at construction.
  `AnonymousInputMontage` requires an explicit name; omission is deprecated and
  retains `Anonymous Montage` only for runtime compatibility.
- `Abort(reason)` is the reason-bearing failure result parallel to strategy
  `Exit(reason)`. Every transition to `MontageState.Aborted` returns that value and
  logs the montage name and reason at WARNING. `add_abort_listener()` registers
  identifier-aware callbacks that receive the same `Abort`; timeout and
  cancellation remain separate and do not notify them.
- Waiting does not consume `frame_limit`; each active `on_tick` call consumes one
  frame, and exactly `frame_limit` active calls are allowed.
- Returning another montage directly from `on_tick()` marks the current node
  `Finished` but does not tick that external handoff automatically.
- `add_branch()` appends possible continuations in priority order and returns `self`
  so branch declarations can be chained. When a segment succeeds, it becomes
  `Finished` and returns the first branch whose `can_start()` returns true. The
  selected branch starts on the caller's next tick. If branches are configured but
  none can start, the completed segment aborts instead.
- `add_pre_tick_listener()` accepts named listeners or plain callbacks with the
  same arguments as `on_tick`. A repeated identifier replaces the existing listener
  without changing its position. `get_pre_tick_listeners()` returns the collection.
  They all run in insertion order after the timeout and `should_abort()` checks but
  before `on_tick`. Listeners return `PreTickResult.Aborted(reason)`; the first
  abort reason wins while every listener still runs. Abort takes precedence over
  `EARLY_COMPLETION`, which takes precedence over `CONTINUE`. Deprecated
  `PreTickResult.ABORTED` remains compatible, emits `DeprecationWarning`, and
  receives a framework-generated reason.
- `StatefulInputMontage[StateT]` stores constructor-supplied initial state and adapts
  `stateful_on_tick`, `stateful_should_abort`, and `stateful_cancel` to the base
  lifecycle. Every callback receives the current state; only `stateful_on_tick`
  replaces it by returning `(next_state, result)`. `AnonymousInputMontage[StateT]`
  supplies those methods and `can_start` through constructor callables and still
  requires an explicit `frame_limit`.
- `add_stateful_pre_tick_listener()` adapts a listener with the current typed state
  as its fifth argument into the base collection. Base and stateful listeners share
  one insertion order and the same aggregate precedence; named identifiers survive
  the adapter so replacement works across stateful registrations.
- `on_tick()` returns `Abort(reason)` for failure and `should_abort()` returns an
  `Abort` or `None`. Deprecated `on_tick() -> False` and boolean `should_abort()`
  results remain compatible, emit `DeprecationWarning`, and receive
  framework-generated reasons where applicable. `on_tick() -> True` remains the
  normal success result. Exhausting the safety limit uses `TimedOut`; cancelling
  an active montage uses `Cancelled` and may return a configured fallback montage.
  Timeout, abort, malformed return, and active cancellation neutralize pending input.
- Base `on_tick()` results dispatch through an exhaustive structural match. Keep
  mutating callbacks such as `can_start()` and `SimpleControls.attack()` out of
  match guards; pure state predicates such as Wavedash jump eligibility may use
  guards with an explicit fallback case.
- Terminal montage instances cannot restart. Instantiate a new montage for every
  attempt.
- Public montage parameters rely on strict annotations and stubs for type safety;
  do not duplicate those types with runtime `isinstance` or enum-membership
  checks. Runtime validation remains appropriate for semantic ranges and subsets
  such as positive frame limits, charge bounds, and allowed jump/dodge buttons.
- Concrete montages live in separate files under `melee/bot/techskill/`, with
  reused state and helpers in `melee/bot/techskill/common.py`.
  The shipped movement, defense, attack-chain, chargeable-special, storable
  chargeable-special, and smash montages model mutable phases as typed
  `StatefulInputMontage` values and dispatch phase transitions with structural
  pattern matching.
  `InitiateDashMontage` requests a neutral reset frame only when already moving
  in the requested direction; stationary or opposite-direction movement goes
  directly to one maximum absolute left/right frame. Success leaves that
  direction held, so the caller or an `add_branch()` continuation must reset the
  stick once the desired location is reached.
  `MultishineMontage` supports Fox and Falco and performs a configurable
  `shine_count` of at least two consecutive shines. It uses each fighter's
  three- or five-frame jump squat. Its baseline frame limit allows the normal
  cycle plus transition slack per shine. A rise in observed shine attacker
  hitlag adds only the newly observed frames to the active budget;
  decreasing `hitlag_left` packets do not repeatedly extend the limit.
  Fresh Reflector hit and release frames also extend the budget one-for-one;
  repeated or out-of-order copies do not. The extension is capped at one full
  38-frame hit-plus-release sequence per requested shine so the safety limit
  remains finite under a stuck game state.
  Later shines begin as `Action.DOWN_B_AIR_START` after the jump-cancel, then
  become a grounded shine on landing. Projectile reflections enter separate
  ground/air hit and release states with no jump-cancel IASA. It holds B through
  non-final hit states so they return to the jump-cancelable Reflector loop;
  release and final states remain neutral until they resolve.
  `QuickAttackMontage(initial_direction)` supports Pikachu's Quick Attack and
  Pichu's Agility with continuous full-circle `QuickAttackDirection` values.
  It initiates with cardinal up+B, then holds the initial movement vector through
  startup so horizontal and downward routes cannot select another special.
  Melee permits exactly two movement segments. `add_segment(direction)` queues
  the optional second segment before activation or reactively through observed
  end-state frame 7; frame 8 remains usable only during hitlag. `can_add_segment()`
  reports whether the slot and window are still open. The first request is sticky. Pikachu requires more than 38 degrees
  between segments and Pichu more than 5; a requested segment rejected by the
  game aborts the montage unless the move safely reaches the ledge first. Terrain
  can hide a travel packet; an initial end state confirms segment one, while a
  post-deadline end-frame reset confirms segment two launched into a collision.
  `SwordDanceMontage(initial_direction)` starts Marth or Roy side-B with an
  absolute horizontal input and accepts up to three follow-ups. `add_segment()`
  returns a boolean rather than the montage. Every hit accepts every cardinal
  axis; down selects the side branch on hit two because it has no low branch,
  and both horizontal axes always select side. Routes can be prequeued or
  extended reactively until the current character- and branch-specific request
  window closes. Each continuation is a fresh B edge, ground/air variants are
  one logical segment, and hitlag delays rather than consumes a queued input.
  [Request windows](docs/sweetspot-roster-audit/branch-frame-origins.md#dance-input-windows)
  use the previous public frame. Only the opener advances on entry.
  Never press at public 6 to follow up: the premature edge blocks retries.
  `WavedashMontage` uses the
  character-specific final jump-squat frame and aborts if that state is missed.
  Before squat, only a previously committed press of the configured jump
  button needs a release packet. The other button does not block the edge.
  [Reflector starts](docs/hitbox-phases.md#reflector-jumps) require
  grounded Fox or Falco at startup 3 or in the loop, including 1 and 2.
  Preserve a held B during resets and retries. Do not widen this gate
  to every `SHINE_ACTIONS` alias or change Multishine's separate policy.
  `SuperWavedashMontage(direction)` supports Samus's standard grounded bomb
  route. Observed bomb frames 40 and 41 schedule opposite and desired horizontal
  input for engine frames 41 and 42; frame 42 schedules neutral. Standing and
  crouched starts share that underlying animation window. The standard route has
  landed in grounded bomb state 355 by observed frame 40; airborne bomb state 356
  at that frame misses the ground-slide window. Keyword-only `swd_type` selects
  `SWDType.Grounded` (default), `PlatformLaunch`, or `Aerial`. Grounded requires
  ground; Aerial waits for a height predicting first landing on observed frame
  40 using stock bomb physics and matching live collision geometry, including
  slopes and connected junctions on stable transformed Stadium. Floor contacts
  sweep only the ECB bottom point, not the diamond's sides. Neutral bomb
  input brakes horizontal velocity, rather than retaining pre-bomb drift.
  Missing geometry or unsuitable height leaves it waiting without input.
  Landing does not reset animation time. `SWDType.PlatformLaunch` approaches a flat semisolid endpoint using
  collision geometry and reverses into an airborne burst during morph physics.
  It rejects changed/missing geometry and missed reversal frames. The platform
  route is model-tested, not live-emulator validated; callers own recovery.
  `DoubleJumpCancelMontage(attack_type, attack_delay_frames=0)` supports Yoshi,
  Ness, Peach, and Mewtwo standard aerials from grounded or airborne starts. It
  resets airborne jump input for one committed frame before requesting the double
  jump, then retains the `SimpleControls` attack hold until the aerial is observed.
  Zero is an instant cancel; callers delay based on hitbox startup and target height.
  `frame_limit` must be at least `attack_delay_frames + 9`, which budgets the
  slowest supported grounded route through aerial confirmation.
  `PerfectPivotMontage` requires an onstage grounded `DASHING` state, requests the
  opposite direction based on current facing, and delegates its `AttackType` only
  on the resulting one-frame `TURNING` state; a missed turn frame aborts. Use
  explicit `LSMASH` / `RSMASH` for horizontal pivot smashes, not facing-relative
  `FSMASH`, because facing has already reversed on that turn frame.
  `SmashTurnJumpMontage` uses the same one-frame smash-turn pivot but jumps instead
  of attacking, retaining dash momentum while reversing facing for aerial setups.
  A smash turn jump and perfect pivot jump are the same technique.
  It finishes after confirming `KNEE_BEND` and deliberately leaves X/Y held; the
  caller or an `add_branch()` continuation owns short-hop/full-hop release timing.
  `LedgedashMontage` uses C-stick-away release and world-space ECB-bottom clearance
  before its down-inward air dodge. It presses jump for exactly one input frame and
  leaves X/Y neutral throughout the rise; confirmed jumps remain confirmed through
  apex, but landing or leaving neutral aerial movement before clearance aborts the route.
  `AttackMontage(attack_type, frame_limit=12)` requests one jab opener,
  tilt, dash attack, standard aerial, or Mario neutral/side/up special.
  Kirby dash starts on grounded 351. Common 50 and continuation 352 cannot confirm it.
  The montage alternates fresh edges and release packets on advancing frames. Success
  requires a later matching startup on the same port leader, not contact.
  V1 action families also contain landing and continuation states; keep their
  broader recognition separate from startup. Gate ownership with `can_start()`.
  `SmashAttackMontage(axis, max_charge_frames=60)` bounds the engine charge
  counter at zero (minimum charge) or 2 through Melee's 60-frame maximum without
  counting startup animation; one tick cannot be requested because Melee
  increments before consuming released A. It recognizes Ness, Peach, and Game &
  Watch's character-owned normal-smash states. `release_charge()`
  idempotently queues an earlier release for the next active tick; cancellation
  abandons the attack instead. `current_power()` returns the locally observed
  and final-release-projected `1.0` through `1.3671` damage multiplier. Ground
  loss aborts and neutralizes rather than reinterpreting the hold as an aerial.
  The montage confirms startup before succeeding.
  `LinkBowMontage` supports Link and Young Link on the ground or in air.
  `release()` queues the shot; `can_release()` and normalized `current_power()`
  become available on the first safe release frame and return unavailable after
  release. Power includes the final counter increment applied when the queued
  release reaches the bow IASA callback.
  `YoshiEggThrowMontage(aim)` supports Yoshi's grounded and aerial Up-B as one
  stateful action across raw states 364/365. It commits a B-release packet before
  cardinal up+B and before each retry so a previously held B cannot suppress the
  required edge. Running starts keep full forward stick during those release
  packets because normal Dash-to-Run has no neutral-stick grace. The aim callback
  receives the current player, opponent, and game states
  and returns raw normalized main-stick `(x, y)` coordinates on every active tick,
  including after sticky `release_charge()` stops private charge accumulation.
  The animation script owns egg launch, so the montage retains aim and exposes no
  estimated power.
  `JigglypuffRolloutMontage` uses the same caller-release queries and keeps full
  Rollout held through a one-minute safety window. `LuigiGreenMissileMontage`
  and `SkullBashMontage` accept an absolute horizontal direction. Their default
  `use_smash_bonus=True` commits neutral then horizontal+B for the 20-count bonus;
  `False` pre-holds the direction through the tap window before pressing B.
  `ShieldBreakerMontage` and
  `FlareBladeMontage` cover Marth and Roy. Green Missile, both Skull Bashes,
  Shield Breaker, and Flare Blade complete when their game-enforced full charge
  auto-launches; callers cannot hold those moves past full power.
  `DonkeyKongGiantPunchMontage`, `SamusChargeShotMontage`,
  `SheikNeedleStormMontage`, and `MewtwoShadowBallMontage` read exact persisted
  charge from `PlayerState.neutral_b_charge`. `fire()` and
  `store(ChargeStoreInput)` queue character-specific transitions; requests may
  change until a controller edge commits, then the in-flight intent is fixed. Callers gate
  them with `can_fire()` and `can_store()`. Mewtwo cannot grab-store, Sheik cannot
  roll-store, rolls require ground, and Samus can only begin or continue charging
  on the ground. Legacy payloads leave telemetry `None`, so these montages cannot
  start. Retainable charge states use the one-minute safety window. DK storage
  latches shoulder input and may wait through a full arm-swing loop before its
  cancel action, so its transition-confirmation allowance is 120 frames.
  `LinkForwardSmashMontage(direction, max_charge_frames=0)` supports Link and
  Young Link and inherits charge release.
  Chained `.followup()` requests the first valid second slash. Delayed callers use
  a pre-tick listener to gate `.followup()` with `can_followup(player_state)`, true
  without hitlag on Link frames 18-48 or Young Link frames 19-48. Those inputs
  commit during their script/decomp-backed windows at frames 19-49 and 20-49;
  shared action 341 confirms success.
  First-slash hitlag extends the safety budget one-for-one so late timing remains valid.
  `SimpleControls.platform_drop()` is the one-input non-fast-fall path and is
  gated by `CharacterState.can_platform_drop()` plus current semisolid geometry.
  `PlatformDropFastFallMontage` observes the drop, commits neutral to reset the
  down-tap timer, presses down again, and confirms character-specific fast-fall speed.
  `SDIMontage` excludes attacker and grab hitlag, alternates diagonal main-stick
  pulses during damage hitlag, ignores vertical shield windows, uses target-neutral
  pulses for horizontal shield SDI, queues cardinal C-stick ASDI as damage hitlag
  exits, and uses the main stick for shield hitlag's final displacement.
- Wavedash and ledgedash callers must choose the angle explicitly. The accepted
  shallow boundary is 17.1 degrees; boundary values and one ULP of
  roundoff clamp one representable float inward. Ledgedash's default ECB-bottom
  world-Y threshold is 0.25 for standard main-stage ledges and is intentionally
  configurable.
  Optional `minimum_jump_frames=0` requires at least that many advancing game
  frames between jump and air-dodge input requests, in addition to ECB clearance.
  Zero preserves the existing route; the active frame limit still bounds delays.

## Simple Controls

- [`ContactTracker`](docs/attack-contact.md) observes one direct opener against
  one target. Seed before input and pass consecutive game ticks, match identity
  and the actual selected target port. A probable hit requires a fresh paired
  hitlag edge, defender evidence, new damage and matching port attribution.
  Startup, a completed montage and restored actionability do not imply contact.

- `resolve_attack_variants(state, attack_type)` returns input eligibility,
  horizontal intent, candidate `start_actions` and broader `family_actions`.
  Empty starts mean ineligible or unresolved. Family membership includes later
  states; neither set promises CSV rows, timing, reach or input success.
  Reviewed starts cover direct normals and selected Up-B pairs. Kirby dash
  previews share the montage's grounded 351 opener. Contact tracking also
  requires grounded 351. Airborne 352 continues it off a ledge. Keep the
  legacy `SimpleControls` mapping to common 50 separate.
  Never use a legacy hold's representative action as a preview.

- `preview_attack` projects only those starts, from current motion through
  public frame 1 onward. Keep CSV estimates separate from each catalog phase.
  Missing movement can leave contact unknown even with static reach. See
  [pre-input limits](docs/attack-contact.md#before-input).

- Shared `FrameData` reads must not insert missing defaultdict keys.
  `predict_contact` reports unknown movement/geometry and mirrors recorded X
  by the action's starting facing. Live velocity stays in world coordinates.
  Legacy `in_range` adds recorded X unchanged, skips missing samples and has
  an ambiguous zero. See [prediction limits](docs/hitbox-phases.md#prediction-limitations).
  `ActionSummary.timing` distinguishes IASA flags from last-key estimates.
  Neither `frame_count` nor `total_frames` establishes animation duration.

- `PYTHONPATH="$PWD" python scripts/audit-prediction-coverage.py`
  recounts phase-selected next-key lookups. Report frozen counters
  separately. [Five whiff traces](docs/sweetspot-roster-audit/special-witnesses.md)
  exercise ordered callbacks, not Slippi packet timing or accepted damage.
  Keep the test imports in `test.py` and the probe list in sync.
- Run `python -m unittest test_loop_witnesses test_inhale_clocks test_sheik_clocks`
  for [Inhale and Chain](docs/sweetspot-roster-audit/loop-witnesses.md).
  An animation wrap need not recreate slots. At a repeated counter the
  slots can move or clear. Never count an entry-only pose as a prediction.
- Run `python -m unittest test_charge_witnesses test_relative_witnesses`
  for [Shadow Ball](docs/sweetspot-roster-audit/mewtwo-clocks.md#native-whiffs)
  and [relative jabs](docs/sweetspot-roster-audit/rapid-loop-timers.md#native-whiffs).
  An animation wrap need not resume a script. Compare elapsed ticks and
  timer state before attributing activity to a public counter.
- Run `python -m unittest test_respawn_witnesses test_jump_witnesses`
  for halo restarts and jump inputs. Distinguish the archived parser,
  current public counter and the next tick that consumes pending input.
  [Peach's ledge timeout](docs/sweetspot-roster-audit/public-frame-verification.md#peach-ledge-timeout)
  uses a separate countdown. CliffCatch starts at raw 1, wait and tumble
  at raw 0. Never infer a new grab or fresh intangibility from a wrap.
- Run `python -m unittest test_wavedash_clocks` for [mirrored Y/L trials](docs/sweetspot-roster-audit/public-frame-verification.md#wavedash-recordings).
  Compare the last POST before L with the following PRE and POST: on
  time, squat → jump → special landing can show no POST_FRAME dodge.
- Run `python -m unittest test_reflector_inputs test_wavedash_inputs test_guard_clocks`
  for [jump edges](docs/sweetspot-roster-audit/public-frame-verification.md#reflector-recordings)
  and [shield clocks](docs/sweetspot-roster-audit/public-frame-verification.md#shield-recordings).
  Yoshi's 344 lacks an animation tree. Preserve the observed counter:
  4, 6 or 100 through hitlag depending on the sampled entry.
- Run `python -m unittest test_knockdown_clocks` for [launch, bounce,
  wait and getup](docs/sweetspot-roster-audit/public-frame-verification.md#knockdown-recordings).
  `console_supplements` lists additions only. Check `console_removed_increments`
  separately; neither list changes the packaged recordings.
- Run `python -m unittest test_dance_witnesses test_recorder_origins` for
  [grounded entries](docs/sweetspot-roster-audit/public-frame-verification.md#grounded-dance-recordings)
  and [running grabs](docs/sweetspot-roster-audit/public-frame-verification.md#running-grab-recordings).
  Use position changes from the preceding frame, not self-speed on clipped terrain.
  [Dance input trials](docs/sweetspot-roster-audit/public-frame-verification.md#dance-input-windows)
  use the POST_FRAME immediately before the B edge, not the pre-tick
  read that submitted it. Distinguish hitlag from a latched early edge.
- Run `python -m unittest test_rollout_witnesses test_puff_clocks`
  for [Rollout](docs/sweetspot-roster-audit/puff-clocks.md).
  Compare collision passes with separate recordings. On accepted contact
  the recorded motion can already be the hit reaction.
- Run `python -m unittest test_launch_witnesses` for Skull Bash, Thunder
  and Green Missile. Identical inputs can produce different misfire outcomes.
  Compare the actual release IDs before pairing recordings with traces.
- Run `python -m unittest test_recorder_origins test_pikachu_witnesses
  test_space_animal_clocks test_zelda_clocks` for recorder collisions,
  frozen travel, launch and reappearance evidence. The [verification inventory](docs/sweetspot-roster-audit/public-frame-verification.md)
  separates positive offline lookups from live collision evidence.
- `python -m unittest test_hand_slap_witnesses` checks [both DK loops and
  floor placement](docs/sweetspot-roster-audit/hand-slap-witnesses.md).
  For identity clocks, run `python -m unittest test_game_watch_clocks
  test_plumber_clocks test_sword_special_clocks`. Identical counters can
  have different slot histories after a rewind or a ground/air transition.
- `python -m unittest test_grab_witnesses` checks [grab scans and pull
  clocks](docs/sweetspot-roster-audit/grab-witnesses.md). Accepted contact
  can replace the grab before the later fighter collision pass. Synthetic
  Console packets test parsing, not the live sampling point.
- Run `python -m unittest test_collision_witnesses` for the [collision,
  loop, landing and tether captures](docs/sweetspot-roster-audit/collision-witnesses.md).
  Distinguish a static pose from an active capsule, intersection and accepted
  damage. The fixture is offline; it does not cover carried Zelda re-entry.
- [Normal attack clocks](docs/sweetspot-roster-audit/normal-frame-origins.md)
  use native entry and ordered wait replay, not just matching resource keys.
  Samus forward air has correct activity but mismatched static geometry.
  Do not resample poses or reinterpret projectile markers as fighter slots.
- Hold-based bot workflows are deprecated. New bots use shipped montages for
  multi-frame ownership and charged attacks. V1 Hold behavior remains supported
  for historical bots and montage internals; do not add new Hold-loop tutorials
  or runtime deprecation errors in this patch-safe cleanup.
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

- `SimpleControls.tilt_analog(stick, x, y)` validates raw normalized coordinates
  for the main stick or C-stick and forwards them without resetting other pending
  inputs or flushing the controller.
- `CharacterState.get_nana()` returns a follower-state view for Ice Climbers and
  `None` when Nana is absent. The view retains Popo's port, frame snapshot, stage
  geometry, and shared `FrameData`, but every property and classification query
  reads the nested `PlayerState.nana`. The Popo view's `get_nana_mode()`,
  `can_partner_belay()`, and `can_partner_squall_hammer()` are derived once each
  accepted frame from normal Slippi state because Extract Menu Info does not run
  reliably during gameplay. The derivation applies the 25-unit follower
  thresholds using grounded state, Up-B action, and relative movement while
  approximating omitted follower and CPU-state gates. Partner checks preserve the NTSC
  1.02 DAT radii, Belay's observable hitlag gate, and Squall's truncated
  squared-distance comparison. Hidden follower/CPU flags, the hit-source nibble,
  and runtime scale remain documented approximations; current motion state is not
  used as a substitute for the hidden nibble. Relative movement reconstructs Melee's
  `pos_delta` from consecutive Slippi positions rather than summing the incomplete
  exported velocity fields. An incomplete follower frame returns
  `None`; Sopo, non-Popo, and nested Nana views return no mode and false
  recruitment checks.
  `IceClimbersControls` is instead a persistent,
  bot-owned input facade constructed from the raw controller and shared `FrameData`.
  Its `update(game_state, game_state.frame)` must run before every frame's inputs.
  Every request is written immediately. On each contiguous `update`, its integrated
  `NanaActionQueue` snapshots the one immutable whole packet in `Controller.prev`
  that was flushed before that game state. It compares that packet with the prior
  frame's packet, evaluates the delta against Nana's execution-time pre-state six
  frames later, and verifies both her received PRE_FRAME processed input delta
  and observed post action without sending or replaying input. Physical pad
  buttons are not evidence of Nana's CPU/follower input. The first update only
  seeds a baseline, and same-frame calls naturally
  coalesce into the next physically flushed packet. Queue readers require the
  current frame. SimpleControls and Popo raw button and stick methods return
  `None` without packet inference. Popo defense, platform-drop, ledge, and taunt
  helpers retain input-application booleans; only the delayed Nana predictor
  infers `ActionFrameData` from final committed inputs. Its one-frame `attack()` returns
  `None` when Popo cannot execute the move, but writes the buttons anyway so Nana's
  delayed input is not lost. It never owns or returns a `Hold`; use a montage for
  chargeable or otherwise multi-frame attacks.
- `ControllerPacket` is the immutable processed-coordinate packet boundary used by
  `calculate_packet_intent(character_state, previous_packet, current_packet,
  frame_data)`. Construct packets from `Controller.current`/`prev` with
  `from_command_state` (passing the controller's analog correction setting) and
  from `PlayerState.controller_state` with `from_processed_state`; command
  conversion includes Dolphin quantization and the optional trigger correction
  (which `Controller.current` does not store) and must not be applied to
  already-processed Slippi values. Intent is deliberately
  conservative: it requires fresh buttons or threshold crossings and returns
  `None` where hidden Melee timers or transition state prevent a supported result.
  Unsupported diagonals are distinct from neutral input and return `None`
  rather than falling back to jab, neutral aerial, or neutral special.
  Console parsing reuses the same nested follower `PlayerState` for PRE_FRAME and
  POST_FRAME packets so pre-frame controller input and player metadata survive
  post-frame field updates.
  Console frame-index normalization must process the nested follower alongside each
  top-level port leader so both views expose the same one-indexed action-frame contract.
- `FTILT`, `FSMASH`, and `SIDE_B` remain relative to character facing.
  `LTILT`/`RTILT`, `LSMASH`/`RSMASH`, and `LSPECIAL`/`RSPECIAL` request an absolute
  screen direction. Aerials remain facing-relative because fair/back-air behavior
  is character-relative; there are no left/right aerial helpers.
- Ground tilts use a `0.35` centered cardinal magnitude (`0.325`/`0.675`
  request coordinates), not full deflection. NTSC 1.02 checks smashes before
  tilts and independently uses `+0.6625` for up-smash and `-0.6625` for
  down-smash, in addition to `+/-0.8` horizontal smash and `+/-0.25` tilt
  thresholds. The chosen magnitude stays strictly inside the tilt-only range
  after Dolphin quantization with analog correction enabled or disabled.
- `LEFT_B`/`RIGHT_B` are deprecated aliases for `LSPECIAL`/`RSPECIAL`; new bots
  must use the canonical special names.
- Directional aerials use the C-stick without also pressing `A` and horizontal
  aerials retain matching main-stick drift. `NAIR` necessarily uses `A` because
  Melee has no neutral C-stick aerial input.
- Aerial attacks may start only from actionable air states. Grounded states,
  including `KNEE_BEND` jump startup, reject aerial requests instead of converting
  their inputs into grounded moves. The decomp's KneeBend IASA checks up-special,
  grab, and up-smash; aerial input handling starts in Jump IASA after jump squat
  ends.
- `CharacterState.can_attack(attack_type)` is the canonical move-specific
  eligibility query and matches `SimpleControls.attack()` start gating. During
  `KNEE_BEND`, only `UP_B`, `USMASH`, and `GRAB` are accepted. No-argument
  `can_attack()`, `can_air_attack()`, and `can_grab()` are deprecated compatibility
  queries; pass the intended `AttackType` instead.
- Every public `can_*` query uses a capability-specific direct-transition set;
  the broad false-hitstun locomotion bucket is not an eligibility oracle.
  Turn-run and run brake can jump but cannot attack, special, grab, shield, dodge,
  or taunt. Late normal landing permits jumps, not attacks. Turning excludes neutral-B, dash permits
  horizontal smash and side-B, running permits dash attack and specials, and
  `CROUCHING` / `CROUCH_END` permit normals plus up/down-special but not grab.
  Throws start only from
  `GRAB_WAIT`, not `GRAB_PUMMEL`. Character-owned states remain conservative.
- Runtime overloads carry PEP 702 deprecation metadata. The parent workspace's
  strict stubs intentionally retain undecorated legacy signatures because
  historical Database-owned bot sources are still validated with deprecations as
  errors; new code follows the move-specific API documented here.
- `Hold` is externally immutable and hash-compatible; successful `release()` sets
  framework-owned `released` and `release_frame` lifecycle fields so the token
  cannot be reused. Continuation ownership includes the originating character
  view as well as its controller port and attack type, so Popo and Nana cannot
  consume one another's holds. Its returned metadata may still
  name the expected action before a later `PlayerState` confirms startup.
- JAB commit retries alternate A press and neutral packets until the requested
  jab is observed. The framework-owned edge phase is excluded from `Hold`
  equality and hashing; this is retry behavior for one requested jab, not an
  automatic jab-chain API.
- `CharacterState.can_jump()` and the module-level `can_jump()` allow actionable
  ground jumps, late common `LANDING` frames after each character's NTSC 1.02
  `NormalLandingLag`, and remaining aerial jumps. [Normal landing](docs/hitbox-phases.md#entry-and-movement)
  starts at raw 0 throughout the roster. Compare public `action_frame` to
  `NormalLandingLag + 1` even for Peach and Zelda. `LANDING_SPECIAL` and
  aerial landing lag remain blocked. Actionable shield phases are jumpable for the
  roster; Yoshi can jump only from its character-owned GuardOn_1 powershield
  state. Shield stun is not jumpable.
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
- `CharacterState.can_shield()` uses direct Guard-transition actions rather than
  the broader ground bucket. It rejects `KNEE_BEND`, turn-run, run brake, and
  landing states; an airborne shoulder input is an air dodge, not a shield.
- `SimpleControls.shield(strength)` uses analog L while clearing digital L/R and
  analog R so the requested pressure is authoritative. Zero always releases;
  positive values clamp to exported `MIN_SHIELD` (`43/140`) through `1.0`, and act
  only when Guard can start or is already active (including stun). It preserves
  Melee-observed strength whether controller analog correction is enabled or
  disabled. Full depression
  additionally presses digital L to represent the trigger click.
- `can_dodge()` models direct ground Escape paths from standing, early dash, and
  eligible shield phases. Shield stun and `KNEE_BEND` are false; dash and shield
  release remain action-level answers because their hidden engine windows are not
  represented by `PlayerState`. Yoshi's raw 341-345 guard states are handled
  character-aware; GuardOff accepts only `DOWN` for its spot-dodge path.
- `can_airdodge()` is true in the normal `_ACTIONABLE_AIR` jump/fall actions,
  `PLATFORM_DROP`, and Jigglypuff's character-owned aerial jumps. It rejects
  tumble, active air dodge, attacks, and helpless post-Up-B `DEAD_FALL` /
  `SPECIAL_FALL_*` states. A final-frame `KNEE_BEND` input used by
  Wavedash schedules next-frame air dodge but is not itself eligible.
- `HorizontalStickReferenceAxis` is the strict `LEFT | RIGHT` subset returned by
  `CharacterState.forward_axis()` / `backward_axis()`. `GroundDodgeStickReferenceAxis`
  additionally accepts `DOWN` for spot dodging while rejecting `UP`.
- `SimpleControls.dodge(GroundDodgeStickReferenceAxis)` sets absolute roll or spot-dodge input for the next committed frame;
  `air_dodge(axis, angle_degrees=0, magnitude=1)` uses the shared absolute angular
  convention for arbitrary air-dodge vectors. Both default to digital L, accept
  digital R, clear pending inputs only after their corresponding state query
  succeeds, return whether input was applied, and never flush. The stick and
  shoulder remain latched until the caller replaces or clears them later. During
  early dash, `dodge()` accepts only the absolute forward direction because Melee
  forces a forward roll; during shield release, it accepts only down for spot dodge.
- Character-relative recognition covers Peach float aerials, Game & Watch
  normals, Samus/Link/Young Link tether-grab states, and Dr. Mario/Young
  Link/Fox/Falco character-owned taunts. Active grab and Z-air holds are
  recognized before start-only eligibility is reapplied.
- DK raw actions 351-360 are character-scoped Kong Karry states; 351-358 accept
  cargo releases while landing/wait recovery 359-360 do not. Cargo releases use
  the existing throw types, commit immediately when A is released, insert one
  neutral packet when a fresh A edge is required, and recognize ground/air throw
  actions 361-368. Facing-relative direction is resolved from the commit packet
  so a cargo-turn flip cannot invert the requested throw. Grounded Hand Slap
  remains supported as `DOWN_B`; only its nonexistent aerial form is rejected.
- `can_jump()` accepts direct common ground jump paths and a remaining aerial
  jump from normal air, tumble, platform drop, and helpless FallSpecial states.
  It accepts common `LANDING` once character-specific normal landing lag expires,
  but rejects `KNEE_BEND`, `LANDING_SPECIAL`, aerial landing lag, shield stun,
  and hitlag.
- DK grounded cargo wait/walk/turn (raw 351–355) also allow jumping. Cargo knee
  bend, airborne cargo, landing/recovery and other fighters' colliding IDs do not.
  [Cargo 356–359](docs/hitbox-phases.md#cargo-clocks) freeze at public 1.
  Jump can land directly without fall. Track landing time separately and
  preserve ground/air throw transfers. [Victim 266–268 and 270](docs/hitbox-phases.md#shouldered-clocks)
  use raw + 1 independently. Wait can first appear at public 2 and
  repeated requests retain time. Keep unobserved 269 unchanged.
- `Action.TUMBLING` is post-hitstun DamageFall and ignores stale positive
  hitstun counters; hitlag still blocks input. DamageFall permits aerial attacks, specials, tether Z-air, and
  aerial jump, but not air dodge or ground grab.
- Short hops require releasing X/Y before `Action.KNEE_BEND` jump squat ends. For
  `N` jump-squat frames, hold jump for at most `N - 1` committed game frames;
  holding through the final frame produces a full hop. Controller input persists
  until explicitly changed.
- `CharacterState.forward_axis()` / `backward_axis()` map the bound player's
  facing to an absolute `StickReferenceAxis`; use them instead of duplicating
  left/right conditionals in bot inputs.
- `SimpleControls.tilt_turn()` requests a half-strength backward input and reverses
  facing on character-dependent turn frames 5-9. `smash_turn()` requests full
  backward input and reverses facing on turn frame 1; holding it can start a dash.
- `SimpleControls.down_left()` / `down_right()` / `up_left()` / `up_right()` /
  `left_up()` / `left_down()` / `right_up()` / `right_down()` tilt from the first
  named cardinal toward the second. Their angle is inclusive from 0 through 90
  degrees, their magnitude is inclusive from 0 through 1, and they support either
  the main stick or C-stick.
- Framedata special-slot queries use every playable fighter's authoritative
  doldecomp `MotionState` table `FtMoveId_SpecialN/S/Hi/Lw` assignments, then
  filter to rows available in `framedata.csv`. Do not restore formatted-label
  grouping: slot blocks vary in order and range, and include exceptions such as
  Kirby copy powers, Popo/Nana partner states, and Samus default-tagged states.
- `Action` explicitly covers Kirby's contiguous 398-543 Stone-end and copied
  neutral-special range. Values outside the declared enum remain
  `UnknownAnimation`; do not replace that boundary with an open-ended fallback.
- Every special-action row in the pinned doldecomp MotionState audit also has a
  duplicate-value `Action` alias prefixed by the actual `Character` enum name.
  The suffix comes directly from the decomp identifier after stripping its
  `ft..._MS_` prefix and converting CamelCase to uppercase snake case. Keep these
  aliases after existing declarations: Python preserves the first member as the
  identity and canonical `.name` returned by `Action(raw)`.
- `SimpleControls` recognition and `CharacterState` classification use the same
  character-aware special-slot table. Shared `Action` names are character-relative,
  so do not flatten those IDs into the character-agnostic `_ALL_ATTACK_ACTIONS`.
- `UnknownAnimation` is an immutable, hashable value object so parser-preserved
  unknown IDs are safe in state-classification set membership. `FrameData.is_bmove`
  returns `False` for these values rather than relying on a nonexistent enum member.

## CSS Menu Helper

- `MenuHelper.choose_character()` uses the usual 1.5-unit horizontal tolerance
  toward the roster interior, but Pichu's left edge and Roy's right edge use a
  tighter 0.8-unit tolerance. Those outer slots have narrower safe cursor margins;
  widening either edge can make the helper press A outside the portrait.
- On offline CSS, the Extract Menu Info character is authoritative before the
  helper presses A. If that character disagrees while the token is inside the
  approximate target bounds, the helper moves toward the estimated portrait
  center instead; this escapes tolerance overlap with an adjacent card.
