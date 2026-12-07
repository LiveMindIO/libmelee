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

Phase queries and selected range prediction share the reviewed catalog-to-public
projection. For Marth jab 2 (`18:45`), the source catalog and label keys are
4–8; the public phase interval and the same five poses are keyed 5–9. Exact
matching occurs before projection. Do not add another correction when consuming
the projected frames. Peach jab 2 is also flagged zero-indexed in Console but
already has a generator offset; Yoshi nair's 3–6/7–33 boundaries stay unchanged.

Historical CSV keys, unselected `FrameData` behavior, structured CSV segments
and raw CSV rows are unchanged; for Marth jab 2 their active rows are still
4–8. Do not use these keys as proof of public timing. Selected range prediction
still uses historical movement rows as an approximation; it does not certify
raw-to-live movement or collision. Other phase keys retain their historical
values unless a correction has been reviewed. Positive/catalog-local keys do
not establish agreement with Console for every action.

[Issue #61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61) tracks the
remaining per-action audit and consistent public timing merge gate. Inventory
closure and passing tests do not close that gate. For each correction retain
script time, original pose key, CSV provenance and public boundaries, test the
adjacent inactive frames and already-normalized controls, and translate exactly
once. Do not infer a correction from CSV activity or `zeroindex` alone.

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
single-sphere defender. Missing CSV movement frames are still skipped. A contact
prediction does **not** establish that a sour hitbox wins over an overlapping
sweet hitbox, that the defender is vulnerable, or that the aerial survives landing.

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
