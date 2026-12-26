# Hitbox combat phases

The main CSV API remains available without an ISO. `hitbox_catalog.json` is a
separate numerical NTSC-U 1.02 artifact generated from a legally supplied disc
with the unmodified extractor at
`d255abefd162cfb63aabe875fb99aec4b62726ef` on the pending
`feat/iso-framedata-runtime-mapping` branch. This feature does not merge that
branch or its uncommitted ISO/runtime migration.

```python
from melee.bot.framedata_query import get_hitbox_phases, get_sweetspots

knee = get_hitbox_phases("captain_falcon", "FAIR")
sweet = get_sweetspots("captain_falcon", "FAIR")
selected = get_hitbox_phases("captain_falcon", "FAIR", phase_id="0:7:1")
```

Each physical hitbox is keyed by action ID, engine hitbox ID, and bone ID. Its
phases split on gaps, recreation, or any change in script hitbox properties.
Phase IDs are scoped to the character/action. Inclusive first/last frames and
per-frame static geometry accompany damage, angle, knockback growth, set/base
knockback, element, shield damage, hit group, and grounded/aerial target flags.
Raw angle `361` retains the engine's context-dependent Sakurai-angle sentinel.

Reviewed sweet/sour signatures include sword tip/hilt variants, lightning kicks,
meteor/spike variants, spatial foot/arm/weapon zones, and clean/late attacks.
The coverage tables in [sweetspot-labels.md](sweetspot-labels.md) list the
reviewed actions; other attacks are not automatically classified. Exact frame,
hitbox, bone, damage, angle, and element signatures must match the catalog;
unknown variants remain unlabeled. Lower damage never automatically means sour.
Reviewed signatures live in packaged `melee/hitbox_phase_labels.csv`, not Python
source. Schema version 1 has these ordered columns:

```text
schema_version,character,action,hitbox_id,bone_id,start_frame,end_frame,damage,angle,element,spot,label
```

Character/action values are numeric libmelee enum IDs; hitbox/bone IDs retain
their engine identities. Signature frames are inclusive **source catalog**
keys, not necessarily the frames exposed by the public query.

Every row must have version `1`, a valid exact signature, `sweet` or `sour`, and
a nonempty label. Duplicate signatures (including identical duplicates) are
errors. The loader caches validated rows once per process. A signature mismatch
leaves the phase unlabeled, never guesses a replacement.

Add labels only after reviewing the intended variant and its exact script
signature and adding a regression test. The initial CSV migration preserved
19 labels; source-backed additions bring coverage to 620 labeled phases across
144 character/action pairs. Source resources, geometry and original labels
are unchanged. This is not complete roster sweetspot coverage. See
[sweetspot-labels.md](sweetspot-labels.md) for added signatures and sources.

The meteor/spike `sweet` labels select those specific edgeguard variants;
their `sour` counterparts remain useful attacks, not universally worse choices.
Both early and late Young Link fire meteors are sweet; the late hit is stronger.
Luigi's meteor and Falcon's nipple spike deal the same damage as their other
hitboxes. Neither maximum damage nor early timing is a general labeling rule.
Dr. Mario's late neutral air is sweet, while Sheik's foot back air remains
sweet in both its clean and late phases. Labels compare named variants within
an action, not across different moves or successive hits of a multihit attack.

`get_framedata` includes these groups in `phase_hitboxes`. Its optional
`hitbox_id`, `phase_id`, and `spot="sweet"|"sour"` selectors filter that field
only; historical `segments` remain complete. Segment `action_id` identifies the
owner even when queries match multiple sub-actions. Explicit unavailable
selection raises `HitboxPhaseError`; unfiltered queries retain historical data
and report unavailable phase extraction in `phase_data_error`.

## Frame origins

Public `PlayerState.action_frame` targets **1** on fresh animation entry. Console uses a
character/action-specific raw counter mapping for both leaders and Nana.
This mapping is not an offset table for the catalog or historical CSV: the
extractor's script timing, pose sampling and compatibility adjustments are
separate from the raw post-frame counter.

Phase queries, parsed `FrameData`, structured timing and range prediction
add one to the packaged keys for **109 reviewed CSV/catalog pairs** (483 phases,
1,327 poses). Nine more pairs shift CSV keys only: three [tether aerials](#tether-aerials)
and six [grounded tether grabs](#grounded-tether-grabs).

- [Normal follow-up jabs and grabs](sweetspot-roster-audit/branch-frame-origins.md#grabs-and-follow-up-jabs)
  account for 18 second jabs, six third jabs and 44 standing/running grabs.
  Marth jab 2 moves from 4–8 to 5–9. Falcon jab 3 ends at public 12 in the CSV.
- [Marth and Roy dance follow-ups](sweetspot-roster-audit/branch-frame-origins.md)
  account for sixteen pairs per fighter. All four openers stay at 6–8.
- [Grounded Raptor Boost and Gerudo Dragon](sweetspot-roster-audit/branch-frame-origins.md#grounded-side-b-activation)
  restart at detection. Action 350 moves from 3–7 to 4–8 on that new clock.
  Startup 349/351 stays unchanged; aerial hit 352 has no packaged data.
- [Five rapid jabs](#rapid-jab-loops) use the counter within a loop.
  The startup and finish are separate actions.
- [Hand Slap and Luigi's taunt](sweetspot-roster-audit/branch-frame-origins.md#hand-slap-and-luigis-taunt)
  use public 6–7 and 17–18 within each DK loop, and 46 for Luigi.
  Hand Slap placement depends on the floor, not just the sampled bone.

Labels match source keys before projection. The extractor already adds
one to Peach jab 2 and to standing and running grabs for Peach and Zelda.
Yoshi nair's 3–6/7–33 boundaries stay unchanged.

Raw CSV rows and raw frame range filters retain source keys. The raw
`attack_state` filter classifies the returned row at its mapped frame.
Parsed queries do not fill missing rows, resample poses or assert that
historical movement or IASA flags are exact runtime evidence. Unreviewed
actions retain their existing keys pending the audit; do not infer Console
agreement from positive keys or apply a correction to a parsed result.

[Issue #61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61) tracks the
remaining per-action audit and consistent public timing merge gate. Inventory
closure and passing tests do not close that gate. For each correction retain
script time, original pose key, CSV provenance and public boundaries, test the
adjacent inactive frames where recorded and already-normalized controls, and
translate exactly once. Do not infer a correction from CSV activity or `zeroindex` alone.

### Rapid jab loops

The [common rapid-jab callback][attack100] advances startup 47 immediately
but enters loop 48 at raw 0 without a second advance. On these five paths
the first wait is **absolute**. DAT 50, the CSV and the extractor all use
the raw counter for the following two-frame pulses. Console already adds
one. A wrap resets the public clock to 1; never accumulate the loop length.

| Fighter | Raw pulse starts | Public pulse starts | Loop length |
| --- | --- | --- | ---: |
| Fox, Falco | 2, 9, 16, 23, 30 | 3, 10, 17, 24, 31 | 36 |
| Captain Falcon | 4, 12, 20, 28, 35 | 5, 13, 21, 29, 36 | 40 |
| Kirby | 1, 5, 9, 13, 17 | 2, 6, 10, 14, 18 | 20 |
| Sheik | 2, 8, 14, 20, 26, 32 | 3, 9, 15, 21, 27, 33 | 36 |

Native NTSC-U 1.02 collision passes matched the ID and damage of each
active slot over 600 uninterrupted samples (Fox 155, Falcon 142, Kirby 155,
Sheik 148), including wraps and the last partial traversal before exit.
Falco's own script, [historical zero-based capture][early-csv] and recorded
poses agree; he was not in these runs. Kirby has a live and catalog pulse
at public 2, but the CSV observation there is inactive. Its first
**recorded** active sample is 3. Never replace that row from the catalog.
Do not extrapolate to the initial relative waits in Mewtwo 48 or Game &
Watch 343. Their pose and loop-resumption evidence is incomplete.

### Tether aerials

[AirCatch][aircatch] enters at raw 0. Console already adds one. Apply
`CSV_FRAME_OFFSETS` only to the recorded rows. All three catalog extractions
failed on bone 139. There is no supported pose or selector for these moves.

| Fighter:action | CSV fighter slots → public | Public projectile marker | Observed enabled passes (public) |
| --- | --- | --- | --- |
| Link `6:360` | 10–17 → 11–18 | 6 | 11–18 |
| Young Link `20:360` | 10–14 → 11–15 | 6 | Not captured |
| Samus `13:357` | 9–27 → 10–28 | None | 10–26 |

`first_hitbox_frame` includes projectile markers; it reports 6 for both
Links, not 11. The [two Link captures][links-csv] share recorder provenance
and DAT 312 creates both slots at raw 10 for each. Do not extend Young
Link's recording to the script clear at 18. [Samus's capture][samus-csv]
predates [her ID remap][remap]. On Link's eight and Samus's seventeen
overlapping raw counters, slot 0 XY and slot 1 X match historical keys
within 0.00003 after subtracting the fighter's position **without** a
facing flip. Article-relative Y can differ. Samus faced left; her recorded
X is already negative. Legacy `in_range` mirrors it again for a left-facing
attacker. At public 10 the first center is X=30.93, not the estimate
X=49.07. This [direction discrepancy](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/63)
does not justify another timing offset or editing the source samples.

The [hookshot][hook] and [grapple][grapple] can disable fighter
slots independently of the script. Samus's grapple did so at raw 26,
two ticks before the clear at 28. Keep both recorded tail samples;
they do not guarantee live contact.

[attack100]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Attack100.c#L119-L239
[aircatch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_AirCatch.c#L85-L255
[hook]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/it/items/itlinkhookshot.c#L2117-L2152
[grapple]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/it/items/itsamusgrapple.c#L1627-L1658
[early-csv]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/70691aaf9f72db9ed59ddb29358b9af0adaa05d5/melee/framedata.csv#L6677
[links-csv]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/c981b48022796b058cb1ca495f057aa20f33c7f6
[samus-csv]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/9353d7cb62d830728891f7f8e293c7669cc09a83
[remap]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/41a9a7096ff396a90e399907c3667090ddf6231c

### Grounded tether grabs

All six recordings mark a projectile at raw 7, public **8**. This sets
`first_hitbox_frame`, not the start of fighter-slot activity. The table
uses inclusive public counters. No verified bone-139 catalog poses exist.

| Fighter | Standing 212 | Running 214 |
| --- | --- | --- |
| Link | 11–17 | 12–17 |
| Young Link | 11–14 | 14–17 |
| Samus | 18–37 | 18–28, 30–33 |

The [recordings and scripts](sweetspot-roster-audit/branch-frame-origins.md#grounded-tether-recordings)
establish a key conversion, not universal windows. In one NTSC-U 1.02
whiff, Link's enabled slots matched both ranges. Samus's ended at 36
standing and covered 18–27, 30–33 running. Keep the historical tails
and the inactive sample at 29. No live Young Link result is implied.

### Replay counter witnesses

`test_artifacts/test_game_2.slp` (Slippi 2.0.1) contains 33 fresh starts
with a raw post-frame float of exactly zero in 14 contexts absent from
`actiondata.csv`. Console supplements 219 pairs: these 14 starts, DK's
paired capture wait, [54 pulls, four grab overrides, 24 additional waits
and 27 pummels](#grab-to-pull), two grounded side-B activations and
[93 additional aerial landings](#aerial-landings).
Only the four grab overrides and two activations have packaged rows.
`test_replay_animation_origins_preserve_rate_freeze_wrap_and_fraction`
checks every entry and selected subsequent packets.

| Internal fighter:action | Replay examples | Entry in [pinned ftCommon][common] |
| --- | --- | --- |
| DK `3:35,43` | 1294, 19 | `ftCo_FallSpecial.c:40`, `ftCo_Landing.c:110,122` start at zero; landing speed varies |
| DK `3:71,72,74`, Marth `18:72` | 1516, 2429, 1439, 898 | `ftCo_LandingAir.c:67–68` sets rate from lag after entry |
| DK `3:180,181` | 835, 1099 | `ftCo_Guard.c:586,666` starts at zero; stun may freeze and skip |
| DK `3:216,224`, Marth `18:216` | 915, 148, 2819 | `ftCo_CatchWait.c:21,37`, `ftCo_CaptureWait.c:90`; the latter also carries time at line 265 |
| DK `3:351,356,358` | 1146, 934, 938 | `ftCo_CargoWait.c:35`, `ftCo_CargoKneebend.c:29`, `ftCo_CargoJump.c:36`; the last two set rate zero |

DK `3:224` and `3:227` share an origin. `ftCo_CaptureWait.c:90,188`
starts both at zero without an extra update; lines 225–226, 265–266 and
298–299 carry the current time between them. Using different offsets would
introduce a discontinuity. The replay witnesses DK 224 at raw 0, **not**
DK 227. The latter is a callback-based extension, not a fifteenth replay
witness. Marth 227 already reports 1 on frames 915 and 1119. Leave both
Marth states unshifted; a first visible packet need not be the first tick.

Animation time is not elapsed game time. For instance, DK's special landing
advances 1→4→7; cargo knee bend repeats 1. A carried transition does not reset
the clock. Action 91 enters at 1 for both fighters, then wraps 15→0→1.
At frames 149 and 2849, Marth 221/219 and DK 241/239 enter near 0.877193,
not zero. Keep the existing integer truncation for these throws and preserve
negative counters. Do not infer a new origin from a nonpositive public value.

### Aerial landings

The [landing-lag callback][landing] requests start 0 at speed 1 and only
then sets `(animation_end + 0.1) / lag`. The first counter is zero even
when subsequent samples repeat or skip integers. Apply one increment
after integer conversion, not one increment per simulation tick.

There are 135 dispatches: 70–74 for 26 internal fighters (including Nana),
and [Game & Watch][gw-landing] 350, 71, 351, 352, 74 in neutral, forward,
back, up, down order. The pinned extractor resolves all five DAT entries
73–77 per fighter to nonempty animations. Of these, 38 already have a
`True` flag, four had replay-backed overrides, 92 have no flag and Peach
`9:71` has `False`. Ordinary forward air 66 reached 71 at raw 0, then
1.204 and 2.408 in a native run. This does not apply to float attack 345
or basic landing 42. Game & Watch uses its own landing callbacks for
neutral, back and up, not common 70/72/73.

The 93 additions affect **only Console**. They have no packaged rows.
Keep Kirby `4:74`, Pikachu `12:72,74` and Game & Watch `24:351` unchanged:
their sparse recorded slots and static poses do not establish the duration
of an arbitrary landing. For example, Kirby's ordinary down-air landing
had two enabled passes at raw 0 and 1.505, then none at 3.01; the CSV
has no public key 2. Do not insert a sample or infer an inactive pass.

[landing]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_LandingAir.c#L17-L69
[gw-landing]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGameWatch/ftGw_AttackAir.c#L320-L659

### Grab to pull

Marth and DK keep the grab's zero-based animation clock through standing
pull (212→213) and running pull (214→215). Console adds one on both sides.
In `test_game_2.slp` each pull lasts one observed tick before wait (216)
starts at raw 0, public 1.

| Fighter, port | Replay frames | Actions | Raw counters | Public counters |
| --- | --- | --- | --- | --- |
| Marth P3 | 146–148 | 212→213→216 | 6→7→0 | 7→8→1 |
| DK P2 | 913–915 | 214→215→216 | 9→10→0 | 10→11→1 |
| DK P2 | 1117–1119 | 212→213→216 | 7→8→0 | 8→9→1 |
| Marth P3 | 2817–2819 | 214→215→216 | 9→10→0 | 10→11→1 |

In [pinned ftCommon][common], `ftCo_Catch.c:103–113` starts the grab at
zero and registers `fn_800D9CE8`. [CatchPull lines 27–43 and 64–66][pull]
pass `cur_anim_frame` to `Fighter_ChangeMotionState` at rate one for these
fighters. [The motion table][motions] retains `Catch` or `CatchDash` for
the corresponding pull. `ftCo_CatchPull.c:103–122` can then enter
`ftCo_CatchWait.c:15–22` at zero. The victim uses a separate callback
(`ftCo_CapturePulled.c:67–68,108–124`). No victim or throw counter changes.

`actiondata.csv` marks 212 and 214 zero-based for 25 roster IDs. Console
overrides the four `False` flags for [Peach and Zelda](sweetspot-roster-audit/branch-frame-origins.md#already-adjusted-captures)
only for these grabs. For all 27 internal fighter IDs, motions 212/213
share DAT 242 and 214/215 share DAT 243. Normalize all four counters
once. A pull does **not** restart at public 1:

- Link, Young Link and Samus retract the article without replacing the
  requested start. Article completion controls exit (CatchPull lines
  45–58, 77–102). Override Samus `13:213=False`, the sole recorded pull
  flag. Link standing contacts at raw 10 and 13 retained 10 and 13;
  running retained 11. Samus retained 17 on both paths.
- Yoshi standing contacts at raw 17, 19, 20, 21 and 22 sought to raw
  44, 40, 38, 36 and 34 (public 45, 41, 39, 37 and 35). The callback indexes `x12C` by
  `int(frame − 16)` for `16 ≤ frame < 28`. Do not add the contact time
  to that result. Running pull bypasses the seek and retained raw 10.

Both entries to wait 216 (DAT 244) start at zero, including the return
from pummel 217 (DAT 245). Pummel also starts at zero. See
`ftCo_CatchWait.c:15–41` and `ftCo_CatchAttack.c:12–28` in [ftCommon][common].
Samus 216 already has a `True` flag; DK and Marth waits are included in
the replay witnesses. A wait wrap or hitlag repeat during pummel is not
a motion change. No 213/215/216/217 timing rows are added. The new
observations are native callback traces, not Slippi packets.

[common]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon
[pull]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_CatchPull.c#L27-L66
[motions]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftmotionstates.c#L2470-L2522

## Timing evidence

`FrameData.timing_evidence(character, action)` and `ActionSummary.timing`
report positive parsed `sample_count`, `first_sample_frame`, `last_sample_frame`,
`has_internal_gaps`, `sentinel_frames` and the applied `packaged_frame_offset`.
The offset describes the CSV rows. All 118 shifted recordings start at public
2, including the nine tether recordings without catalog poses. Never apply the
offset to a parsed key or use it to infer a catalog correction.
`supplemental_console_zero_start` identifies Console's additions and overrides
to `actiondata.csv`. Peach and Zelda's grabs already have adjusted keys;
Falcon and Ganondorf's grounded side-B activation also has a packaged offset.
Console normalization alone never shifts packaged keys or supplies missing samples.
`duration_frames` is unknown. `frame_count()` and `total_frames` retain the last
key, not the number of samples. Marth jab 2 has 27 samples at 2–28, with the
first recorded flag at 22. No frame 1 is implied. The Yoshi `14:342` sentinel
remains in raw results without creating a timed interval.

`iasa()` and `iasa_frame` retain their numeric behavior and the legacy `IASA`
tag includes estimates. Check `timing.iasa_source`: `recorded_flag` carries
`recorded_iasa_frame`; `last_sample_fallback` uses the last key without a flag;
`no_recorded_attack` means no attack in the CSV; `unavailable` means no timed
samples. Fox and Pichu up tilt both return 23, but only Fox has the flag.
Neither a fallback nor a historical flag certifies a live punish window.
`melee.bot.framedata_query.get_timing_evidence(Character, Action)` also accepts
identities without rows; structured and raw queries retain their missing-row errors.

## Prediction limitations

The geometry is an unblended unit-rate fighter-root pose at scale 1, facing
right; prediction mirrors X for a left-facing attacker. It is independent of
the CSV's four captured geometry slots, whose engine IDs are not known.
Conditional/grabbed-owner hitboxes and articles are not included. Nine covered
CSV actions fail static pose extraction and are explicitly marked unavailable.
Actions not covered by the historical query resolver are not added by this
catalog. Animation blending, dynamic bones, gameplay callbacks, projectiles,
runtime scales, and full engine collision/priority are outside this model.

`FrameData.in_range`, `range_forward`, and `range_backward` accept the same
physical-hitbox selectors. `in_range_sweetspot` and `in_range_sourspot` are
convenience wrappers. Unselected calls retain historical CSV behavior (with
inactive-slot false positives fixed). Selected calls use posed geometry and
combat ground/air flags, with the existing movement approximation and stationary
single-sphere defender. Legacy `in_range` skips missing CSV samples; its zero
can mean a miss **or** unavailable evidence. A contact
prediction does **not** establish that a sour hitbox wins over an overlapping
sweet hitbox, that the defender is vulnerable, or that the aerial survives landing.

`FrameData.predict_contact(attacker, defender, stage, *, hitbox_id=None,
phase_id=None, spot=None)` checks frames strictly after `attacker.action_frame`.
`ContactPrediction.outcome` is `estimated_contact` (public `frame`),
`estimated_miss` (including `target_ineligible` and `window_elapsed`), or
`unknown` (`missing_movement` or `missing_geometry`, with `missing_frame`
when known). A missing movement sample before a future pose invalidates the
projection, even if a later sample exists. Pichu `23:347` from 3 lacks movement
at 4; Popo `10:343` from 11 lacks it at 12. Unselected CSV slots lack target
flags and projectile geometry. Explicit unmatched selectors still raise
`HitboxPhaseError`. Reads never extend the shared recording.

`window_elapsed` refers only to the chosen source. From Kirby's down-air
landing at 1, the last recorded active CSV slot has elapsed, but selecting
ID 0 reports missing movement at 2. Neither result determines the live
landing rate. From 5, both Links' aerial tethers report missing geometry
at the projectile marker at 6. From 7, all six grounded tether grabs report
the same limitation at 8. Once the marker passes, the estimate considers
only future recorded slots. Both predictors share the [Samus tether direction
limitation](#tether-aerials); mirroring travel does not correct slot positions.

For both geometry sources, `predict_contact` applies recorded horizontal travel
in the action's starting direction. It reverses the observed facing when the
current sample has `facing_changed`; without a current sample it assumes the
observed facing was the starting one. Live velocity already uses world coordinates.
From frame 1, Fox's dash attack against Mario at ±25 estimates contact at 4 in
both directions. Legacy `in_range` adds recorded X unchanged (right 4, left 0).

Both Challenger and Evolve receive local read-only `get_framedata`,
`get_hitbox_phases`, and `get_raw_framedata_csv` tools. Raw CSV tools cannot
filter sweet/sour phases because no reliable slot-to-engine mapping exists.

## Regeneration

Use an unmodified checkout of the exact extractor commit above on `PYTHONPATH`:

```sh
PYTHONPATH=/path/to/pinned-extractor python scripts/build-hitbox-catalog.py \
  /path/to/legally-supplied-game.iso melee/framedata.csv melee/hitbox_catalog.json
python -m unittest test_hitbox_phases
```

The generator verifies its extractor checkout, stores disc-build provenance and
the source CSV SHA-256, and writes numerical data only. No ISO bytes, animation
tracks, credentials, or local ISO paths are packaged. The JSON is included in
the installed libmelee wheel; runtime tools require no ISO or extra dependency.
