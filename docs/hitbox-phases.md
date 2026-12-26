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

Public `PlayerState.action_frame` starts at **1**. Console uses a
character/action-specific raw counter mapping for both leaders and Nana.
This mapping is not an offset table for the catalog or historical CSV: the
extractor's script timing, pose sampling and compatibility adjustments are
separate from the raw post-frame counter.

Phase queries, parsed `FrameData`, structured timing and range prediction
use the reviewed projections. For Marth jab 2 (`18:45`), both packaged
sources key their active records 4–8; public timing and the same pose samples
use 5–9. The sixteen [Roy Double-Edge Dance follow-ups](sweetspot-roster-audit/branch-frame-origins.md)
move one frame later; the two openers stay at 6–8. Labels match source keys
before projection. Peach jab 2 already has a catalog offset; Yoshi nair's
3–6/7–33 boundaries stay unchanged.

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
adjacent inactive frames and already-normalized controls, and translate exactly
once. Do not infer a correction from CSV activity or `zeroindex` alone.

## Timing evidence

`FrameData.timing_evidence(character, action)` and `ActionSummary.timing`
report positive parsed `sample_count`, `first_sample_frame`, `last_sample_frame`,
`has_internal_gaps`, `sentinel_frames` and the applied `packaged_frame_offset`.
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
