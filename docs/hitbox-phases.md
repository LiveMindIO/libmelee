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

**114 pairs** project both CSV and catalog timing (518 phases, 1,445 poses).
Eight more project only the catalog: [Peach Bomber](#peach-bomber),
[Falco's launch](#up-special-launches) and [six release tails](#carried-launches).
Twenty-four more project only the CSV:
three [tether aerials](#tether-aerials), six [grounded tether grabs](#grounded-tether-grabs),
three [flights](#carried-launches), four [Thunder recordings](#recorder-collisions),
[Zelda's airborne reappearance](#zelda), [DK's aerial charge loop and
Ness's aerial launch](#charge-loops-and-cutter), four [Shadow Ball loops](#shadow-ball)
and [Rollout's air release](#rollout).
Use the public keys directly. A CSV conversion need not be a constant offset.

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
- [Fox and Falco](#up-special-launches) share a launch clock but not a
  flight duration or CSV correction.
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

### Zelda

Both [neutral-special entries](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftZelda/ftZd_SpecialN.c#L62-L93)
advance immediately. DAT 295 and 296 share the same commands, including
the absolute wait to 12. Ground `19:341` already has the correct keys.
For air `19:342`, subtract one from CSV keys 2–60 and undo the extractor's
extra tick on the 24 poses. Both attacks pulse at 12, 15, 18, 21, 24 and 27.
Neither Console counter changes. No live air-neutral hit is implied.

For airborne reappearance `19:354`, subtract one from **CSV only**.
All eleven measured vertical deltas at counters 1–11 match historical
keys 2–12 uniquely within 0.0001. The contiguous recording becomes 1–61;
the zero tail alone cannot identify the origin. The static pose remains
at 1. Fresh 353→354 clears before collision; its first movement sample is
not an active slot. [Carried 351→354](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftZelda/ftZd_SpecialHi.c#L615-L621)
remains unverified. Do not translate travel `353`: its 20 movement rows
cannot be aligned by an offset to a counter frozen at 34.
See [#72](https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/72) for the
collision fixture and comparisons.

### Recorder collisions

The [historical recorder][capture-zero] promoted an initial zero to key 1.
On the next sample it checked the **new** row's flag, not the saved flag.
It [kept the first duplicate][capture-first]. Where that collision is
established, `csv_public_frame` keeps key 1 and adds one to later keys.
Public 2 has **no row**. Raw CSV filters still use historical keys.
This applies to [71 earlier projections](sweetspot-roster-audit/branch-frame-origins.md#limits-of-the-first-row-and-iasa),
the four Thunder recordings below, Fox's aerial launch, the three
[air recordings](#charge-loops-and-cutter), [both Inhale loops](#inhale)
and [both Shadow Ball charge loops](#shadow-ball).
Another 47 recordings still begin at public 2 provisionally. This does
not establish which inactive sample survived.

Pikachu and Pichu Thunder `361/365` start at raw 0 on fresh
[bolt activation][thunder]. Their aerial recordings begin with vertical
deltas `0.644, 0.612, 0.596`, skipping `0.628` at raw 1. Grounded
recordings have the same flags and boundaries but no vertical evidence.
The initial relative wait of 10 runs from timer −1. Ground and air traces
for both fighters show active raw 0–8, then clear at 9. The catalog already uses
public **1–9**; parsed CSV activity is **1, 3–9**, inactive at **10**.
`hitbox_count` counts one pulse, not two. The structured active ranges split
at the missing sample. Prediction skips the missing movement.

The animation wraps at ten while script time continues. Repeated public
1–9 do **not** prove another pulse. The last CSV key is not a duration
or an interrupt window. The [Pichu callbacks][pichu] share the clock,
not the damage. Three observed wraps per path did not reactivate the slot.

### Charge loops and Cutter

These three recordings retained raw 0 at key 1 and lost raw 1. Keep
**public 2 missing**. The clocks come from [native entries][clock-src],
not CSV key counts. The [whiff traces and tests][clock-tests] distinguish
animation advance, movement and enabled slots. They are not Slippi packets.

- **DK 375:** `ftDonkey/ftDk_SpecialN.c:52–112,233–240,356–402,461–559`.
  Startup and release advance on entry; loop and cancel do not. Console
  adds one to 370/375 and 371/376, including carried time. The observed
  charge repeats 1–12. Landing from raw 6 continues at raw 7, public 8.
  In the delayed aerial run the first four rises were 0.457, 0.357,
  0.257 and 0.157. The [recording][dk-air] skips 0.357. Pressing B six
  ticks sooner gave different rises on the same clock. Ground 370's
  eleven identical rows cannot establish the gap; leave them unchanged.
- **Kirby 390:** `ftKirby/ftkirbyspecialhi.c:79–164,376–435,475–532`.
  Startups 385/389 advance immediately. Console adds one to 390/391 and
  388/392, including time carried between landing animations. The
  [recording][cutter-rows] has zero rise at entry, then matches raw 2–17
  within 0.00011. Raw 1 rose 2.7242. At collision, four slots are enabled
  on public 1–2. The CSV has only 1; the catalog samples animation time 1,
  hence only **2**. Do not fabricate a pose or predict through the missing
  movement. Descent has ID 0 on **25–34**, including zero radius on 28–31.
  Raw 34 clears before switching to 388; it is not another 390 pose.
  Keep 388's indistinguishable samples. Stone 397→394 stays at raw 0,
  public 1 (`ftkirbyspeciallw.c:444–447,491,680,830–833`). Do not infer
  elapsed time from two CSV rows or 30 static poses.
- **Ness 365:** `ftNess/ftNs_SpecialHi.c:522–550,625–639,904–930,1267–1303,1409–1412,1603–1604`.
  Ground 361 needs the same Console correction as air 365, including
  surface changes. Only 365 has packaged samples. All 41 positive rises
  match raw 0 and 2–41 within 0.000004. The first drop is twice the next.
  The relative waits already give public **1–9** clean and **10–36** late
  in the catalog. Shift the recording alone; 37 is inactive. The static
  center does not follow launch rotation. No live Ness capture is implied.

Both DownStand orientations use `ftCommon/ftCo_DownStand.c:20–42` without
an extra advance. Console supplements seven of the 54 pairs: Peach, Pikachu,
Jigglypuff and Zelda 186; Fox, Pikachu and Zelda 194. No recording changes.

[clock-src]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara
[clock-tests]: https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/72
[dk-air]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/ef679270ff95f0d42339dcdf1608282a35023349
[cutter-rows]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/0dc17211a234a2b2c926e5308786ffce5014ed41

### Inhale

Kirby `4:353/371` starts at raw 1. [Animation exhaustion](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftKirby/ftkirbyspecialn.c#L714-L773)
starts `354/372` at raw 0. Console already maps each loop's raw 0–17
to **1–18**. In a [native whiff][clock-tests], the first recorded slot
height matches raw 0, not raw 1. The [recorder](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/c981b48022796b058cb1ca495f057aa20f33c7f6/melee/framedata.py#L702-L837)
kept that sample at 1. CSV keys 2–17 match raw 2–17; expose them at
**3–18**. Static poses sample raw 1–17; expose them at **2–18**.
There is no pose at 1 or movement at 2. Neither gap is a clear.

Animation wraps without another create. A fresh grounded loop has IDs
0 and 1; a fresh air loop has only the larger ID 1. Landing can carry
that air slot into 354 without recreating either grounded slot. Do not
infer capture, reactivation or release time from a pose or the final key.

### Shadow Ball

Mewtwo's ground and air charge loops `16:342/347` start at raw 0.
[Full charge](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialN.c#L554-L584)
and its [air equivalent](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialN.c#L697-L728)
`343/348` carry that time. Console maps raw 0–7 to **1–8** in all
four motions. A promotion at raw 7 followed by a wrap gives 8→1.

On `342/347`, [recorded slot 1](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/83372c21de82b71bd66bf031ebae30ddb631f018/docs/sweetspot-roster-audit/mewtwo-clocks.md#why-the-recording-order-matters)
at key 1 fits raw 0, not raw 1. Preserve key 1, map 2–7 to **3–8**
and leave 2 missing. Recorded activity is **1, 5–7**. Script replay
predicts activity at 2 on the first uninterrupted pass.

On `343/348`, all active samples fit their raw numbers (1, 3, 6).
Translate CSV 1–7 to **2–8**, with recorded activity at **2, 4, 7**.
Inactive key 2 could represent raw 0 or 2. Apply the ordinary shift
provisionally, not a special 2→1 remap. Neither the absence at public
1 nor inactivity at 3 establishes a live boundary.

The script repeats every five ticks against an eight-frame animation.
A constant shift cannot align the static poses to every pass. Keep their
original keys; do not infer release time or projectile contact.

### Rollout

Jigglypuff's [neutral special](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPurin/ftPr_SpecialN.c)
uses three clocks. Startup (`15:346/347/354/355`) already advances to
raw 1. Charge, full charge, release, turn and hit (`348–351`, `356–359`,
`362`) freeze at raw 0, **public 1**. Only `348/356` already have the
zero-based flag. End animations `352/353/360/361` start at raw 0 and
advance; switching ground/air can carry the counter. Air turn `359` is
supported by the transfer callbacks (lines 1222–1227 and 1409–1416),
not a captured turn. Use game ticks or the montage to track charge.

Two adjacent Jigglypuff motions start separate counters.
[Platform drop](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Pass.c#L92-L102)
`244` starts at raw 0 at unit rate for all 27 internal fighter IDs.
Historical flags cover 7 and 25; Console supplements the other 25,
including Puff. Puff was observed through raw 21 (public 1–22).
Across 22 match replays, 34 additional raw-zero entries came from
IDs 2, 3, 9 and 20. The other IDs rely on shared dispatch, not a
recorded start. This does not change when the stick can request fast fall.
[Helpless fall](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_FallSpecial.c#L40-L55)
`15:35` after air end restarts at raw 0 and wraps 7→0 (public 8→1).
Neither has a movement recording or catalog phase.

Release has one recorded sample per motion. Keep ground `350` at 1;
project air `358` from CSV **2 to 1**. There is no advancing frame 2
on either release. Raw queries still use 1 and 2 respectively. The
original recording order is unknown. Keep both sets of 59 static ID 0
poses. They are not 59 ticks of movement. At public 1, unfiltered range
and both forms of `in_range` find no future movement sample and return
zero. Phase-selected forward and backward range still read static poses
and return about 1.953. Neither result establishes whether a slot is live.
Recorded length and fallback IASA do not establish duration or interruptibility.

Ground can carry three slots into the air, and landing can retain just
the air slot. Speed can disable ID 0 without advancing the counter.
On one accepted hit, 350 dealt 18 damage before the post-frame packet
reported 362. The static base damage of 10 is not a live damage result.

### Peach Bomber

Both [startup paths](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPeach/ftPe_SpecialS.c#L114-L279)
enter `9:360` fresh at raw 0 without an extra advance. Console adds one.
The zero-damage detector starts immediately and clears at raw 10.
The [later recording](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/5ac03ac1384d45bcde2b8ca977585be28a2defdc)
already covers public 1–25 with distinct samples at 1 and 2. Keep its
active keys **1–10**. The extractor starts at animation time 1. Translate
phase `0:4:1` from 1–9 to **2–10**; all nine poses match recorded X/Y
and radius within 0.000002. No static pose describes the opener.
Detection does not establish damage from the separate explosion.
Parasol 361, 363 and 369 advance on entry and keep their keys.

### Up special launches

[Fox and Falco][fire] enter both grounded 355 and airborne 356 at raw 0.
Ground loss carries the clock to 356. Only Fox 355 needs an additional
Console correction. Neither 355 has packaged movement or poses.

For 356, the unrotated **static** poses at animation times 1–29 map to
public **2–30**. Neither catalog has a time-zero pose. The flight callbacks
end travel after 30 ticks for Fox and 22 for Falco, sooner on some terrain.
Falco's last eight static poses therefore fall outside flight. Do not use
the phase end as a duration. Preserve the source poses and their labels.

The historical recordings are vertical launches, not arbitrary angles.
Comparing X/Y after rotation about `XRotN` and checking vertical deceleration
identifies Fox's raw 0, 2–29 and Falco's raw 0–21. The [older rows][fire-old]
also distinguish the lost Fox displacement. Parsed Fox activity is **1,
3–30**, one pulse; Falco's **1–22** already uses public keys. `in_range`
cannot evaluate a pose without its movement row. The static and recorded
centers need not predict the same contact.

### Carried launches

[Skull Bash][skull] and [Green Missile][missile] enter release at raw
zero, then carry the animation counter into flight. Creation, any charge
edit and transfer occur at raw 4 **before** fighter collision. Console
adds one on both sides: release 1–4, flight starts at **5**, not another 4.

| Fighter | Release ID | Flight ID | Recorded flight window, raw → public |
| --- | --- | --- | --- |
| Pikachu / Pichu | 347, 352 | 350 | 4–39 → 5–40 |
| Luigi normal / misfire | 347, 353 / 348, 354 | 351 | 4–43 → 5–44 |

The six Pichu/Luigi release scripts own static tails. Their public **keys**
move by one on that launch clock (six phases, 232 poses). They do not
establish active collision passes in the release action. Its three inactive
CSV rows do not identify which early sample was lost; keep those source keys.
Pikachu has no corresponding release rows or phases. Flight has recorded
activity but no local create or catalog pose. Do not copy poses to another
action, infer charge damage, or predict across the transfer with `in_range`.
The flight samples reflect particular trajectories; Luigi's radius matches
misfire, not every launch. Ground and air whiffs confirm the transfer
for all three fighters. [Verification PR #72][launch-tests] compares
collision passes with separate Slippi recordings for Skull Bash, Thunder
and ordinary Green Missile. The natural misfires used the same clock
but had no matching replay. None of these runs measured opponent damage.

[launch-tests]: https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/72

[capture-zero]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0/melee/framedata.py#L354-L372
[capture-first]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0/melee/framedata.py#L458-L474
[thunder]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPikachu/ftPk_SpecialLw.c#L250-L310
[pichu]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPichu/ftPc_Init.c#L67-L297
[skull]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPikachu/ftPk_SpecialS.c#L257-L438
[missile]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftLuigi/ftLg_SpecialS.c#L339-L728
[fire]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftFox/ftFx_SpecialHi.c#L216-L534
[fire-old]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/70691aaf9f72db9ed59ddb29358b9af0adaa05d5/melee/framedata.csv#L3069-L3098

### Rapid jab loops

The [common rapid-jab callback][attack100] advances startup 47 immediately
but enters loop 48 at raw 0 without a second advance. On these five paths
the first wait is **absolute**. DAT 50 and the extractor use the raw
counter for the following two-frame pulses. Console already adds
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
at public 2. The inactive first row belongs to **1**. There is no row at
2. The first **recorded** active sample is 3, also the earliest movement-backed
prediction. Never fill the gap from the catalog.
Mewtwo 48 and Game & Watch 343 use relative waits instead. Across 386
native collision passes the first pulse shifted one tick later on script
resumption, not on every wrap. This does not establish pose accuracy.

### Tether aerials

[AirCatch][aircatch] enters at raw 0. Console already adds one. Apply
`csv_public_frame` only to the recorded rows. All three catalog extractions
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
`actiondata.csv`. Console adds 840 zero-origin pairs: these 14 starts, DK's
paired capture wait, [54 pulls, four grab overrides, 24 additional waits
and 27 pummels](#grab-to-pull), two grounded side-B activations,
[Fox 355](#up-special-launches), [three carried flights](#carried-launches),
[93 additional aerial landings](#aerial-landings), [18 getup and
special clocks](#charge-loops-and-cutter), [Peach Bomber](#peach-bomber),
[two full-charge loops](#shadow-ball), [11 Rollout motions and two
adjacent movement clocks](#rollout), [five halo clocks](#halo-clocks),
[five entry and movement clocks](#entry-and-movement),
[27 jump and fall clocks](#jump-clocks),
[six run, ledge and tumble clocks](#running-and-ledge-timeouts),
[five missed-tech bounces](#missed-tech-and-getup-wait),
[two special landings](#special-landing),
[36 additional shield clocks](#shield-clocks),
[two frozen cargo clocks](#cargo-clocks),
[108 shouldered wait, walk and turn clocks](#shouldered-clocks),
[24 more platform drops](#rollout), 187 more capture and release clocks,
[54 movement, 108 sleep and bind and 14 additional replay-backed clocks](#movement-and-status-reactions).
Only 27 additions have CSV rows. Separately, Console removes the
historical increment for Falco's face-up wait.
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
DK 227. Other match replays show both DK and Marth 227 at raw zero.
Marth 227 on frames 915 and 1119 of the bundled replay already advanced
to raw 1, so both observations are public 2. Do not rebase at the first
visible packet or choose an offset by port.

Apply raw + 1 to grabber release 218, victim waits 224/227, pummel
reactions 225/228 and releases 229/230. High/low transfers preserve
animation time. Keep repeated counters, mash-related skips and wraps.
Victim pulls 223/226 advance once on entry and need no increment.
These are counter corrections, not changes to input or damage rules.

Animation time is not elapsed game time. For instance, DK's special landing
advances 1→4→7; cargo knee bend repeats 1. A carried transition does not reset
the clock. Action 91 enters at 1 for both fighters, then wraps 15→0→1.
At frames 149 and 2849, Marth 221/219 and DK 241/239 enter near 0.877193,
not zero. Keep the existing integer truncation for these throws and preserve
negative counters. Do not infer a new origin from a nonpositive public value.

### Cargo clocks

DK cargo squat (356), fall (357), jump (358) and landing (359) stay
at **raw 0, public 1**. Only 357 and 359 needed new increments. Neither
appears in the bundled replays. In two mirrored Battlefield recordings,
jump stayed in 358 through descent. Passing through a platform or
walking off an edge entered 357. Both jump and fall could land in 359.
All eight landings lasted 16 observations at 1. The landing countdown
is independent of animation time. Track game frames and motion changes.

All four [motions][common] start at time 0 and set the rate to 0:
`ftCo_CargoKneebend.c:29–33`, `ftCo_CargoFall.c:18–28`,
`ftCo_09C4.c:23–29` (platform pass), `ftCo_CargoJump.c:31–40` and
`ftCo_CargoLanding.c:18–35`. DAT 310–314 share a 50-frame `ThrowFWait`
animation. Shared data does not establish entry timing for 360, which
was not observed. No cargo movement rows or poses were added.

The victim uses a separate clock. Fox 266 could first appear at public
1 or 2 depending on update order. DK throw transitions between 361–364 and
365–368 carry the supplied time (`ftCo_CargoThrow.c:141–174,251–260`).
Keep the existing throw counters, including the fractional entries above.

### Shouldered clocks

For all 27 internal fighters, victim motions **266, 267, 268 and 270**
use raw + 1. They use the [common motion table](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftmotionstates.c#L3064-L3117).
`ftCo_Shouldered.c:30–42` requests time 0 and rate 1, using DK's animation
data (`fighter.c:1243–1256`), not DK's current animation time or walk rate.
In mirrored Fox recordings both port orders show 268 wrapping from raw
34 to 0 (public 35 to 1). A wrap is not a new grab.

`ftCo_CargoWalk.c:26–35` adds walk type 0–2 to **266**, so carrier
353 and 354 request victim 267 and 268. `ftCo_CargoTurn.c:26–33`
requests 270. No path to 269 was established. Leave 269 and releases
271–274 unchanged.

Both wait callbacks (`ftCo_CargoWait.c:31–49`) request 266 through
`ftCo_Shouldered.c:30–55`. A fresh wait starts at zero. A victim updated
after DK's callback can already show raw 1, public 2. Repeating a wait
request leaves the clock running. Preserve raw 49→0 as public 50→1.
Mash can change the rate (`ftCo_Shouldered.c:119–134`), not the origin.

### Halo clocks

Descent (12), wait (13) and standing (14) [share an animation][rebirth-states],
not an entry point. [Descent and wait][rebirth] each request time 0 at
speed 1. Neither carries the previous counter. Normalize both to public 1.
Verify standing separately. In two Luigi recordings, descent
ended at raw 59 and wait started at raw 0 on game frame 306. At 366 the
same 59→0 change occurred **within** wait. Both read as 60→1; only the
first is a new action. The wrap neither resets the respawn timer nor
changes the reported hurtbox state.

Eight separate recordings confirm both entries on both ports for Peach,
Zelda, Sheik and Luigi. All waits lasted 240 game frames without input.
The [idle animation][rebirth-idle] can restart or change within that
interval. Luigi restarted after 50 or 60 frames, Sheik after 74 or 90.
Do not derive the time remaining from `action_frame`.

Console supplements Peach and Zelda descent (`False`), and Sheik, Peach
and Luigi wait (absent). The other 49 pairs already have `True`.
No halo action has packaged movement or poses. Leave `actiondata.csv`,
raw samples and hurtbox telemetry unchanged.

[rebirth-states]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftmotionstates.c#L270-L300
[rebirth]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ft_0D4D.c#L129-L284
[rebirth-idle]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftwaitanim.c#L49-L106

### Entry and movement

The same recordings show five more independent raw-zero starts. These
override `False` only for Console. No packaged rows or poses change.

- Peach and Zelda [fall][fall-start] (29) after entry, leaving the
  platform and leaving halo wait. Both show raw 7→0. Peach can also
  show 0, 1, 3, 5, 7, 1; preserve public 1, 2, 4, 6, 8, 2.
- Zelda's [EntryStart][entry-start] (323) reaches raw 10 and stays there.
  Repeat public 11. Keep the `-1` sentinels in 322 and 324.
- Zelda's [basic landing][basic-land] (42) starts at 0. Both completed
  landings and those interrupted after four samples have the same origin.
  [Standing][stand-start] (14) starts at 0 after landing, independently
  of the halo actions. Do not apply these offsets to other states.

Both Peach and Zelda enter normal landing at raw 0. `can_jump()` compares
the **current** public counter to `NormalLandingLag + 1` for all fighters:
the [raw IASA threshold][landing-iasa] of 4 for both becomes public 5.
This is not a prediction of which future tick will consume a button press.
Special and aerial-attack landings remain excluded.

[fall-start]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Fall.c#L51-L75
[entry-start]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ft_0C31.c#L81-L105
[basic-land]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Landing.c#L51-L102
[landing-iasa]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Landing.c#L134-L162
[stand-start]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ft_08A1.c#L55-L100

### Jump clocks

[KneeBend][squat], [ground jump][ground-jump], [aerial jump][air-jump]
and [FallAerial][air-fall] each start at raw 0, rate 1. Do not carry
the last squat frame into the jump. Changing the drift animation during
a fall is not a new action. The common dispatches have these nonempty
animations on NTSC-U 1.02:

| Motion | DAT | Contexts | Already `True` | Console additions |
| --- | --- | ---: | ---: | ---: |
| 24 squat | 15 | 27 | 25 | 2 |
| 25/26 ground forward/back | 16/17 | 54 | 47 | 7 |
| 27/28 aerial forward/back | 18/19 | 49 | 44 | 5 |
| 32 fall after aerial jump | 23 | 27 | 14 | 13 |

Kirby and Jigglypuff use separate aerial jumps. Yoshi uses 27 even
when turning. Peach's separate physics callback still uses the shared
aerial entry. Her `dj_height()` estimate for 27 uses elapsed animation
time (`action_frame - 1`); the height curve itself is unchanged.

Recorded X taps after normal landing raw 2 left Peach and Zelda in
landing at raw 3. An edge after raw 3 instead entered squat at raw 0.
These are PRE_FRAME buttons and POST_FRAME actions, not controller request
times. Peach showed squat 0–4 and Zelda 0–5. Their final public frames
are 5 and 6, when `WavedashMontage` requests its dodge. See the
[separate L trials](#special-landing) for delivery. Forward and backward
jumps both started at 1. [Warp Star][warp-jump] can enter 26 without
KneeBend but also starts at raw 0. Do not infer live coverage from the
dispatch totals.

[squat]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_KneeBend.c#L22-L68
[ground-jump]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Jump.c#L155-L173
[warp-jump]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_WarpStar.c#L180-L191
[air-jump]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_JumpAerial.c#L90-L279
[air-fall]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_FallAerial.c#L13-L28

### Special landing

[Air dodge][dodge-entry] (236) requests time zero and immediately advances
to raw 1. [Floor contact][dodge-floor] starts [special landing][special-land]
(43) at raw 0 without that advance. Normalize only the latter: 24 fighters
already have the increment, DK has a replay-backed supplement, and Peach
and Zelda need one despite their historical `False` flags. Neither action
has CSV movement rows or catalog poses.

In [mirrored Final Destination trials](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/75),
one tick of Y followed by down-diagonal L after the last public squat frame
(Fox 3, Peach 5, Zelda 6) went straight from 24 to 43 in POST_FRAME.
One tick early produced a jump and ordinary landing. One tick late showed
one jump and one air-dodge sample before landing. Do not require a visible
dodge packet for a wavedash or shift its input window.

The scaled entry uses `(0.1 + fp->x2EC) / landing_lag`. All three fighters
showed ten landing samples at public 1, 4, …, 28. DK's slower landing at
frame 1307 of `test_game_2.slp` instead begins 1, 1, 2. Preserve repeats
and skips. Neither the counter nor this input test measures live bot latency.

[dodge-entry]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_EscapeAir.c#L54-L65
[dodge-floor]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_EscapeAir.c#L109-L117
[special-land]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Landing.c#L105-L125

### Reflector jumps

For `WavedashMontage`, only Fox and Falco can start or retry from
grounded Reflector. On Final Destination the three startup samples
(360) showed raw and public 1–3. A fresh X or Y after public 1 or 2
stayed in startup. After public 3 the [animation callback][shine-start]
had already switched to the [loop][shine-loop] (361) at PRE_FRAME.
The jump entered squat (24) at raw 0, public 1. Without a jump the
loop itself starts at raw 0, public 1. Do not wait for loop frame 3.
Turn, hit, end and airborne states are not supported jump starts here.

The game checks [newly pressed bits][jump-edges], not held X/Y as
a group. If the configured button was down at the last controller
flush, release it for one packet before pressing. An opposite-only
hold needs no delay. The same rule gives unconfirmed attempts a new
edge without extending the timeout. A flush records a request, not
proof of delivery. Confirm squat before scheduling the dodge.

Keep an existing B hold through these attempts. Releasing B can latch
an exit: after loop 18 or 22, releasing **with** the jump still worked
in the sampled cases, but an earlier release could put both PRE and
POST in end (363). Reasserting B cannot clear the latch. These
[grounded trials](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/76)
had no hitlag, turn or projectile contact. They do not define a universal
release deadline or change `MultishineMontage`.

[shine-start]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftFox/ftFx_SpecialLw.c#L126-L174
[shine-loop]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftFox/ftFx_SpecialLw.c#L258-L316
[jump-edges]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L1755-L1769

### Movement and status reactions

TurnRun (19), RunBrake (23), SquatWait (40), Ottotto (245) and
MissFoot (251) use raw + 1. A brake reversal can carry the animation
time into TurnRun, including a frozen 11→11 (public 12→12). Walk
speed changes can rescale the prior cycle to zero. Don't rebase them.

Sleep (297), sleep wait (298), wake (299) and grounded bind (300)
start at public 1. Sleep can skip the wait. Preserve the wait's
109→0 wrap as 110→1 and repeated bind samples. These are victim
animation counters, not attack frames or timers for remaining effects.

Additional observed zero starts: Falcon and Mewtwo 6/7, Falcon and
Young Link 203, Young Link 247/249, DK 238/249, Samus 264, Puff
326/345 and Nana 365. Preserve DK's fractional rebound rate and
Puff's frozen ice jump. Do not transfer Nana's offset to Popo or
apply a fighter's special-action timing to other fighters.

### Running and ledge timeouts

[Run][run-start] normally starts at raw 0, rate 1 and then varies with
speed. The [RunDirect][run-carry] callback can pass the current time and
rate into Run, but entry into RunDirect itself has not been demonstrated.
Project the supplied time; never reset on motion change. Five Peach and
Zelda runs entered from dash at raw 0. One Peach wrap was
19.57143 → 0.04762 → 0.52381, public 20 → 1 → 1. The dash itself
already started at raw 1.

[CliffWait][cliff-start] starts at raw 0. Its timeout is independent
of animation wraps. On two Zelda and two Peach paths, CliffCatch ended at 7, then
CliffWait cycled four times through raw 0–159. Only the first 30 of
640 samples reported hurtbox state 2. Timeout entered ordinary
[DamageFall][tumble-start] at raw 0. It wrapped twice through 0–29
without a hit. In both Peach recordings the remaining timeout at each
public 1 was 640, 480, 320 and 160. The seven CliffCatch samples before
the wait had raw 1–7 and already reported hurtbox state 2. Do not add a
second offset to the catch or renew protection when the wait wraps.

Run 21, DamageFall 38 and CliffWait 253 dispatch DAT 13, 29 and 217
for all 27 fighters. Only Peach and Zelda lack the historical `True`
flags. The parasol branch does not enter 38.

[run-start]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Run.c#L25-L102
[run-carry]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_RunDirect.c#L23-L48
[cliff-start]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_CliffWait.c#L22-L74
[tumble-start]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_DamageFall.c#L98-L114

### Shield clocks

All 26 non-Yoshi fighters, including Nana, enter `SHIELD_RELEASE`
(180) and `SHIELD_STUN` (181) at raw 0, public 1. Eleven releases and
three stuns already have a `True` flag. In addition to the two DK
replay cases, Console corrects 14 releases and 22 stuns. There are no
common guard rows in `framedata.csv`.

In [pinned ftCommon][common], `ftCo_Guard.c:569–589,758–778` starts
release at zero, including after stun. Lines 629–685 start stun at
zero and then set its rate. In `test_game_2.slp`, DK's stun repeats
public 1 at frames 1099–1103, then skips to 4 and 7. Do not use the
animation counter to time hitlag or decide when inputs are legal.

Startup, hold and reflect (178, 179, 182) skip animation. Preserve
negative counters, including −2 when reflect carries −1 from startup.
Forward roll, back roll and spot dodge (233–235) instead advance on
entry (`ftCo_Escape.c:105–106,250–252`): raw 1 is already public 1.
Keep all 77 recorded dodge pairs on their existing keys.

Yoshi uses [separate shield states](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftYoshi/ftYs_Guard.c#L215-L425).
Hold (342) preserves −1 and release (343) already increments.
DAT 40 has no animation for shield impact (344). Do not infer its
counter from the common path.

### Missed tech and getup wait

[DownBound][down-bound] (183/191) starts at raw 0. Both orientations
use non-looping 26-frame animations across all 27 internal fighter IDs.
Console adds one for Peach and Zelda on both, and for Samus on 191.
The other 49 already have `True` flags. The bounce can be interrupted.

[DownWait][down-wait] (184/192) advances once on entry. Keep raw 1 as
public 1 and preserve zero on a wrap. Falco 184 is the only erroneous
`True` flag here. On 12 mirrored Fox up-smash trials the bounce ran
0–25, the wait started at 1 and the automatic stand (186/194) restarted
at 0. Wait loops lasted 70 frames for Peach, Zelda and Falco, 100 for
Samus. A loop did not restart the wait.

During either wait, Slippi `hitstun_frames_left` reads the [automatic
getup timer][down-timer], not hitstun. It counted from 220 to 1 with
the stun bit clear. A [return from damage][down-damage] can retain a
shorter timer. Use `CharacterState.in_hitstun()`; hitlag still takes
precedence. Getup options are not ordinary attack or grab permissions.
Taking damage while down (185/193) remains distinct.

The historical bounce rows have no activity or movement discriminator.
Peach and Zelda have keys 1–26. The others end at 25, including Samus
191 despite a live public 26. Neither wait has CSV rows. Do not shift
the recordings or invent the missing tail. `roll_end_position()` falls
back to the current X without changing `last_roll_frame()` or `frame_count()`.

[down-bound]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_DownBound.c#L123-L200
[down-wait]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_DownBound.c#L263-L327
[down-timer]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/types.h#L203-L205
[down-damage]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_DownDamage.c#L48-L70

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
The offset describes the base CSV shift, not every individual key. Of 138
shifted recordings, 83 retain public 1 and lack 2, 49 start at 2, three
start at 5 and three shift back from 2 to 1. Never apply the
offset to a parsed key or use it to infer a catalog correction.
`supplemental_console_zero_start` identifies Console's additions and overrides
to `actiondata.csv`. `removed_console_zero_start` marks a suppressed
historical increment (Falco 184). Peach and Zelda's grabs already have adjusted keys;
Falcon and Ganondorf's grounded side-B activation also has a packaged offset.
Console normalization alone never shifts packaged keys or supplies missing samples.
`duration_frames` is unknown. `frame_count()` and `total_frames` retain the last
key, not the number of samples. Marth jab 2 has 27 samples at 1 and 3–28,
with the first recorded flag at 22. The Yoshi `14:342` sentinel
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
right; prediction mirrors **pose X** for a left-facing attacker. It is independent of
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
single-sphere defender. `in_range` skips missing CSV movement samples.
A zero result means no predicted contact, not a confirmed miss. A positive
result is an action-frame key, not a delay in simulation ticks. A contact
prediction does **not** establish that a sour hitbox wins over an overlapping
sweet hitbox, that the defender is vulnerable, or that the aerial survives landing.

`in_range` adds recorded `locomotion_x` directly to world X in both modes.
For [Mario's running grab](sweetspot-roster-audit/branch-frame-origins.md#running-grabs-with-animation-driven-movement)
and [Roy's grounded third down](sweetspot-roster-audit/branch-frame-origins.md#grounded-movement-at-entry),
the recorded deltas are facing-relative. Mirrored setups can therefore
give different predictions even **after** the missing second sample.
Do not adjust frame keys to compensate. See [#63](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/63).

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
