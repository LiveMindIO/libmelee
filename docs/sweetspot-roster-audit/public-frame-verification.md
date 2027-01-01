# Public frame verification

Follow-up to [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61),
based on [PR #50](https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/50)
at `c7bb870f03cfbc0837d03aefb92e7d9725749805`. The checks below verify
source preservation and reviewed conversions. The [collision witnesses](collision-witnesses.md)
and [entry traces](normal-frame-origins.md#collision-witnesses) cover
specific paths, not roster-wide live timing.

Start with the [per-action ledger](action-dispositions.md). Each of the
1,592 CSV contexts has a source comparison, conversion decision and
evidence limits. Console-only corrections outside that inventory are
listed [separately](#remaining-inventory).

## Verified

- Regenerated the catalog from NTSC-U 1.02 with the clean `d255abe` extractor
  and the packaged historical CSV. The result is byte-identical:
  SHA-256 `ad1c7a27d10da8c0ad0b4fd3d558ba104dabca634e5353077d84a8fb998a6940`.
  This covers 790 catalog actions and the same nine explicit pose failures.
- Compared all 3,916 public phases, 17,330 pose samples and 620 source-key
  label signatures with the packaged JSON and CSV. **122** pairs change
  coordinates: [24 jabs and 44 grabs](normal-frame-origins.md),
  [16 follow-ups each for Marth and Roy](branch-frame-origins.md),
  [two grounded side-B activations](branch-frame-origins.md#grounded-side-b-activation),
  [five rapid jabs](../hitbox-phases.md#rapid-jab-loops),
  [Hand Slap and Luigi's taunt](branch-frame-origins.md#hand-slap-and-luigis-taunt),
  [six release tails](../hitbox-phases.md#carried-launches),
  [two launches](space-animal-clocks.md), [Zelda's air neutral](zelda-clocks.md),
  [Final Cutter](special-witnesses.md), [Peach Bomber](peach-clocks.md)
  and [two Inhale loops](inhale-clocks.md).
  These cover 526 phases and 1,715 poses. All four dance openers stay at 6–8.
  Tests derive expected shifts independently of `actiondata.csv` and the runtime map.
- For each of the 3,916 phases, select its exact ID and compare both
  directional ranges with the original pose coordinates before and at
  the first and last keys, then after the last key. Only strictly future
  keys contribute. This tests lookup boundaries, not live collision.
  Independently expand structured segments across all 1,592 contexts
  and compare every recorded slot's status, size and XY coordinates
  against the CSV, including inactive rows and gaps. The untimed Yoshi
  sentinel remains raw only. Do not equate slot numbers with catalog IDs.
- Checked all 64,717 historical CSV rows across 1,592 pairs. Parsed rows use
  the last observation at a duplicate key (49 repeats, six changed values).
  **138** pairs use a CSV projection (5,050 rows, 4,967 changed keys).
  Of these, 114 also project the catalog. The 24 CSV-only corrections
  cover nine tethers, four Thunder recordings, three flights, Zelda 354,
  [DK 375](special-witnesses.md), [Ness 365](ness-clocks.md),
  [four Shadow Ball loops](mewtwo-clocks.md) and [air Rollout](puff-clocks.md).
  The six release tails, Falco 356 and Peach 360 change only the catalog.
- [Recorder collisions](branch-frame-origins.md#limits-of-the-first-row-and-iasa)
  preserved raw 0 at key 1 in **83** recordings. Do not invent public 2.
  [Another 47](#provisional-first-rows) provisionally start at 2. Both full-charge recordings also
  start at 2: key 1 fits raw 1, not raw 0. Three flights start at 5.
  Two Zelda recordings and air Rollout subtract one to start at 1. Kirby `4:48` has
  inactive raw 0, **missing** movement at public 2 despite live and
  catalog activity, and a first positive prediction at 3.
- **764/790** pairs have a positive offline phase prediction from a
  public counter of at least 1 to the next key. **759** remain after
  excluding five synthetic frozen-counter checks (Pikachu travel, Kirby
  Stone and Yoshi Egg Roll). Coverage for DK and Game & Watch is partial.
  These are offline counts. The first 671 cover 581 normals and grabs, 36
  dance actions, two activations, grounded Spin Attack, five rapid jabs,
  Hand Slap, Luigi's taunt and [44 specials](#special-actions-retaining-their-keys).
  For normals, compare individual slot activity as well as the union of
  active keys. Matching slot occupancy does not prove a CSV geometry slot
  and a catalog ID describe the same bone. [Synthetic packets](../../frame_witness.py)
  pass raw counters through `Console.step()`, including nested Nana.
  Some probes use that attacker directly; others test parsing separately.
  Defenders use sampled poses, fixed positions or contact boundaries.
  A positive result is one integer **key** ahead, not necessarily one tick.
  Movement over missing
  samples, native entry, live geometry, priority and contact need separate evidence.

### Additional prediction checks

| Contexts | Pairs | Scope |
| --- | ---: | --- |
| [Fox and Falco](space-animal-clocks.md) | 4 | Fox 353/354/356 and Falco 356. Launch checks cover Fox 3–30 and Falco 2–22. Four Reflectors are entry-only and excluded. |
| [Falcon and Ganondorf](falcon-clocks.md) | 16 | 276 ordinary and 222 search poses. Selected lookup at 35 can exceed the native search gate. |
| [DK](dk-clocks.md) | 8 | `3:382` has 174 positive pose checks but lacks both opening poses at 2. Selected lookup returns 3 where the CSV returns 2. |
| [Climbers](climber-clocks.md) | 7 | Popo 341/342/344–346 and Nana 341/342. Exclude Nana's copied 343–346; recruitment uses 359/360. |
| [Pikachu and Pichu](pikachu-witnesses.md) | 8 | Four Thunder recordings and Pikachu 353/354/356/357. Travel 354/357 freezes at 14; the synthetic 13→14 query has no recorded travel predecessor. |
| [Luigi](luigi-clocks.md) | 4 | 355–358, 200 next-pose checks. Keep the misfire recording separate from other trajectories. |
| [Zelda](zelda-clocks.md) | 4 | 341/342/349/352, 52 next-pose checks. Neither teleport window verifies a future hit. |
| [Kirby](special-witnesses.md) | 2 | 390 descent at 25–34. The opening poses at public 2 have no recorded movement. Stone 397 stays at 1; the 1→2 lookup is synthetic. |
| [Bowser](bowser-clocks.md) | 5 | 347/353/359/360/362, 151 selected poses. Landing 363 has no in-motion predecessor. |
| [Link and Young Link](link-clocks.md) | 3 | Link 357 and Young Link 356/357, 380 selected poses. Grounded Link is in the original 671. |
| [Ness](ness-clocks.md) | 1 | 365 keys 3–36, both target states. The static pose ignores launch rotation. |
| [Samus](samus-clocks.md) | 2 | 353/354, 188 selected poses. Ground launch goes airborne at raw 4, before rising. |
| [Sing](sing-clocks.md) | 2 | 365/366, 98 and 70 predictions against grounded targets. Not the right-facing scripts. |
| [Peach](peach-clocks.md) | 4 | 360/361/363/369, 111 selected poses. Bomber has a recorded detector at 1 but its first static pose is at 2. |
| [Yoshi](yoshi-clocks.md) | 6 | 346/351/366/368, 24 selected poses. Egg Roll 357/362 keeps public 1; both 1→2 lookups are synthetic. |
| [Inhale](inhale-clocks.md) | 4 | 353/371 startup 17–19; 354/372 loop predictions 3–18. No recorded movement at 2. Landing can retain the air slot. |
| [Chain](sheik-clocks.md) | 2 | 349/352, 24 selected probes. At repeated counter 25, both enabled and cleared slots occur. |
| [Pound and right-facing Sing](puff-clocks.md) | 4 | 363/364/367/368, 232 selected probes. Air Sing has no movement after 97. |
| [Shadow Ball and Confusion](mewtwo-clocks.md) | 6 | 342/343/347/348 charge lookups test the package, not an entire pulse history. Both Confusion starts use 12–15. |
| [Game & Watch rapid jab](#rapid-jab-loops) | 1 | 343, first fresh pulse only. Six selected probes at 6–7. |

### Checks against earlier wheels

At `4c040a3` the new 581-pair test failed on exactly 63 pairs:
19 follow-up jabs, 40 grabs and the four Peach/Zelda grabs with incorrect
Console flags. At `c443e6b` it passed. The paired and disc-free reports
changed only 59 packaged entries and added 47 Console supplements. The
four grab overrides do **not** change packaged keys.

`c443e6b` still failed the two 350 projections in each of the catalog,
CSV and boundary checks and the live Falcon entry regression. `683f8d3`
passes those checks. Both reports changed only `2:350` and `25:350` and
added the same two Console supplements. Neither update changed the replay
sections. Source and installed-wheel reports match byte-for-byte.

From `683f8d3` to `d76739f`, only five rapid-jab and three tether
contexts change. All 93 new Console supplements are landing dispatches
without packaged samples. Neither replay section changes.

From `d76739f` to `60a40c7`, only the six grounded tether grabs change in
the paired and disc-free context tables. The all-row test against the
previous wheel fails for exactly those six pairs. Another 58 Console supplements cover seven
pulls, 24 waits and 27 pummels. Both replay sections remain unchanged.

From `60a40c7` to `3e73812`, only `3:384` and `17:264` change in both
reports. The `60a40c7` wheel fails exactly those two cases in each of the
catalog, CSV and boundary tests. Console already adds one.
[DK's two loops](hand-slap-witnesses.md)
show activity at public 6–7 and 17–18 **within each loop**. Luigi's public
46 is based on the native entry, script and recorder, not a live capture.

From `3e73812` to `0c95243`, 73 context records change and four Console
supplements are added. From `0c95243` to `bd02104`, only DK `3:214` and
Zelda `19:342,354` change. Both replay sections stay identical throughout.
At `bd02104`, projection tests against `3e73812` failed on nine catalog and
69 CSV pairs. Against `0c95243`, they fail on one catalog and three CSV
pairs.

From `bd02104` to `12afcec` both reports add 18 Console supplements and
change only `3:375`, `4:390` and `8:365` in the context table. The Peach
correction adds one supplement and changes only `9:360`. The `bd02104`
wheel fails the three CSV checks and the Cutter and Peach catalog checks.
Replay sections did not change. Both reports match byte-for-byte across
source and installed wheel.

From `37b0807` to `36bf804`, only `4:354,372` change in both reports.
The previous wheel fails exactly those two cases in each of the catalog
and CSV projection checks. Console and replay sections stay unchanged.

From `36bf804` to `2149831`, only the four Shadow Ball recordings
`16:342,343,347,348` change. Console adds 343/348. Both replay sections
and the entire pose catalog stay unchanged. The previous wheel fails
four CSV projections and both full-charge next-key checks. The intermediate
`228caa4` wheel still fails the two full-charge projections and predictions:
correcting the counter without moving those samples loses the hit at 7.

From `2149831` to `91999c4`, only `15:358` changes in the context table:
CSV 2 becomes public 1. The 13 Console additions cover 11 Rollout motions,
platform drop and helpless fall. The bundled replay sections and poses
are unchanged. [Separate recordings](puff-clocks.md#separate-recordings-and-collision-passes)
confirm 1,445 corrected zeros. Air turn 359 is a callback-only case.

From `91999c4` to `e370af4`, the reports change only in ten Console
supplements. The [respawn recordings](#respawn-recordings) reproduce
the earlier parser's incorrect zeros. Correcting the clocks alone left
`can_jump()` true at raw 3 for Peach and Zelda. Both now compare the
current landing counter against public 5.

From `e370af4` to `fc29146`, both reports add only 27 Console
supplements. The earlier wheel fails all 27 parser cases and misses
both final squat inputs. See [jump recordings](#jump-recordings).

From `fc29146` to `afd3e45`, both reports add only six Console
supplements. Of 38,230 archived post-frames, 1,677 counters increased by
one. The other 36,553 include all 3,100 negative sentinels. Public
zeros fell from 160 to 133; all remaining zeros are fractional
`WALK_FAST` samples, not fresh entries. See [movement recordings](#movement-recordings).

From `f5dac67` to `51cfbe1`, both reports add five bounce increments
and remove one wait increment. No context or bundled replay changed.
Replaying the [twelve launches](#knockdown-recordings) through both
installed wheels changed 700 animation counters and corrected 2,628 of
2,640 wait classifications from Hitstun to Downed. The twelve samples
at timer 1 already classified as Downed. Hitlag and the timer values
were unchanged.

From `51cfbe1` to `d593582`, both reports add only `9:43` and `19:43`.
Across [three mirrored recordings](#wavedash-recordings) these corrections
raise 120 of 10,002 player counters by one. Neither the motion-236 clock
nor the montage's final squat request changes.

From `d593582` to `459d8b8`, both reports add only 14 common shield
releases and 22 stuns. Neither bundled replay changes. The corrected
[wavedash jump requests](#reflector-recordings) use existing public
counters; they do not shift Reflector timing or change Multishine.

From `459d8b8` to `9c1f8cd`, both reports add only [DK 357 and 359](#cargo-recordings).
From `9c1f8cd` to `984b492` they add only [victim 267, 268 and 270](#shouldered-recordings)
for 27 internal IDs. Neither change shifts a packaged key.

From `984b492` to `2dabe3a` both reports add only 211 Console pairs:
24 platform drops and 187 capture and release clocks. In the 22 deployed
games 7,641 of 450,975 counters change. Of 34,491 action entries, 812
still have nonpositive public counters, down from 1,193. These include
negative guard clocks and fractional throws; do not clamp them to 1.

From `2dabe3a` to `fad87b0` both reports add only 176 Console pairs.
The same 22 games change 16,653 counters and 109 previously nonpositive
entries become positive. All 703 remaining nonpositive entries fall into
four groups:

- 640 raw −1 observations: 532 guard, 54 death, 48 entry end, two
  rebound stops and four ice states.
- 40 throw or victim fractions between 0.877 and 0.962, truncated to 0.
- Two rescaled [walk phases](pass-movement.md).
- 21 [shouldered waits](#shouldered-recordings) (266), resolved below.

From `fad87b0` to `c7bb870`, both reports add only 27 victim wait
pairs. The 223 wait samples gain one. The remaining 682 nonpositive
entries are the first three groups above. Preserve all of them.

This accounts for the observed entries, not every possible dispatch.

### Special actions retaining their keys

| Reviewed contexts | Count | Limit |
| --- | ---: | --- |
| [Mario and Dr. Mario 345–350](plumber-clocks.md) | 12 | Both tornado starts use 350. Motion 349 inherits the clock; CSV starts at 10. |
| [Marth and Roy 343, 344, 347, 367, 368](sword-special-clocks.md) | 10 | Roy 343 lacks CSV keys 1–8. Keep the 5–10 window and the two recorded active rows. |
| [Game & Watch 353–374](game-watch-clocks.md) | 22 | Fresh entries only. Chef can carry enabled slots through a rewind. Aerial Chef has no CSV rows after 27. |

These three missing prefixes account for three more disagreements within
the reviewed pairs, alongside Kirby's rapid jab. None supports a blanket
shift. A catalog pose without a movement row cannot supply the missing
sample for prediction.

## Grab and jab checks

Between `684d8d0` and `1f38bea`, only the eight reviewed pairs changed in
the paired report. Their 22 phases and 53 poses move one frame later.
The same boundary test against `684d8d0` failed for exactly these eight pairs.

| Fighter:action | DAT create → clear (exclusive) | Public active (inclusive) |
| --- | --- | --- |
| Marth `18:212`, DK `3:212` | 6 → 8, 7 → 9 | 7–8, 8–9 |
| Marth `18:214`, DK `3:214` | 9 → 11 | 10–11 |
| Fox `1:45`, Falco `22:45` | 2 → 4 | 3–4 |
| Falcon `2:45` | 4 → 7 | 5–7 |
| Falcon `2:46` | 5 → replace at 9 → clear at 12 | 6–9, 10–12 |

Fox jab 1 (`1:44`) also creates at 2 and clears at 4. Its entry advances
immediately, so public frames remain 2–3. Falcon jab 3 retains all four
Gentleman signatures at source keys 5–8 and 9–11. Its last recorded row is
public 12. The clear at public 13 supplies no CSV row; prediction must leave
that key absent.

### Grab to pull

At `4c040a3`, compared with `1f38bea`, the paired and disc-free reports each add just
`3:213`, `3:215`, `18:213` and `18:215` to `console_supplements`. All
1,592 packaged pairs and the 41 projections are unchanged. The paired
report from source matches the one from the installed wheel byte-for-byte.

The report lists raw transitions and nonpositive public counters. To check
positive values separately, we compared both wheels' accepted snapshots
in replay order by frame, port, follower, fighter and action. All 2,076
samples in `test_game_1.slp` matched. Exactly four of 7,678 changed in
`test_game_2.slp`, each on the pull tick:

| Frames | Grab → pull → wait | Raw | Public at `1f38bea` | Public at `4c040a3` |
| --- | --- | --- | --- | --- |
| 146–148 | Marth 212→213→216 | 6→7→0 | 7→7→1 | 7→8→1 |
| 913–915 | DK 214→215→216 | 9→10→0 | 10→10→1 | 10→11→1 |
| 1117–1119 | DK 212→213→216 | 7→8→0 | 8→8→1 | 8→9→1 |
| 2817–2819 | Marth 214→215→216 | 9→10→0 | 10→10→1 | 10→11→1 |

The [pinned callbacks and motion table](../hitbox-phases.md#grab-to-pull)
carry ordinary grab time into pull. Wait starts at zero on these paths.
Neither replay covers Yoshi's standing remap, item-dependent tether
pulls or another fighter's pull origin. The native callback evidence
supersedes Samus `13:213=False` for Console, not for the historical file.
The [twelve accepted grabs and separate whiff](grab-witnesses.md) distinguish
the earlier grab scan from the later collision pass, including Yoshi's
standing seek and Link and Samus article retractions.

## Script and entry controls

Times below are for the pinned static script. The [native timer](timing-conflicts.md#native-timer-branch-check)
continues dispatch while the timer is nonpositive. An expired absolute wait
therefore need not produce a visible frame. Common aerial entry advances
immediately. These controls do not establish the order of every collision pass.

| Fighter:action | Evidence and retained decision |
| --- | --- |
| Peach `9:45` | Script 2–3. Generator already adds one; catalog, CSV and parsed results stay 3–4. Console converts raw 0 to 1 independently. |
| Yoshi `14:65` | [Relative wait 4](timing-conflicts.md#yoshi-1465-relative-wait-is-decisive) gives 3–6 and 7–33. No shift. |
| Popo/Nana `10:66`, `11:66` | DAT 69, create 19, clear 23. Both stay 19–22. Separate follower counter; no recorded follower hit is implied. |
| Kirby `4:65` | DAT `0x8890` creates 12% at 10; absolute 8 at `0x88b4` has expired. `0x88b8` changes damage to 10% in the same invocation. Retain 10–17, 18–29, 30–34; no separate 12% frame. |
| Falcon `2:68` | Relative waits 5 and 3 after 6 reach 11 and 14. The 8%/6% creates at 14 precede expired absolute 13 at `0x5088` and clear at `0x508c`. Only 6–10 and 11–13 survive. |
| Link `6:356` | Create IDs 0–3 at 8. Relative wait 6 at DAT `0x3a34` recreates only 0–2 at 14. Absolute 42 clears all. Keep 8–13/14–41 and ID 3 continuously 8–41; do not substitute external 15/16. |
| Zelda `19:354` | Create at time 0/local 1, clear at 2. CSV key 2 gives movement at public 1. [Travel and reappearance](zelda-clocks.md) use different entries; movement is not a live hit. |

### Timing does not verify direction

Ganondorf `25:350` has [opposite-facing recorded geometry](branch-frame-origins.md#grounded-side-b-activation).
With a right-facing, stationary attacker at the origin on public 3 and a
grounded Fox at X=12, unfiltered `in_range` returns 0, while `hitbox_id=0`
returns 4. The boundary test places the target on each dataset's own side.
It verifies the returned **frame**, not equivalent reach. Preserve the
historical samples; track geometry separately under [#63](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/63).

The [grab](#running-grab-recordings) and [dance](#grounded-dance-recordings)
whiffs also show opposite world X displacement on the two ports.
`in_range` mirrors hitbox X but adds the same recorded `locomotion_x`
in both directions. To reproduce, use grounded, stationary players on
Final Destination. Start the attacker at (0, 0) on public 2 and a Fox at
(±X, 0) in front. Use positive X for a right-facing attacker, negative
for left. Both the unfiltered and `hitbox_id=0` queries give:

| Fighter:motion | X magnitude | Facing right | Facing left |
| --- | ---: | ---: | ---: |
| Mario `0:214` | 14 | 11 | 0 |
| Roy `26:354` | 19 | 16 | 0 |

These results match on `ac57e9f` and `4445d68`. Both predictions start
with row 3, bypassing the disputed first two keys. Negating only the
recorded X deltas through the first active key in an isolated left-facing
control restores 11 and 16. Neither whiff tests actual contact. Do not
apply that sign change globally or mutate shared data.

## Repeated, skipped and article-dependent counters

### Rapid jab loops

For the [five absolute-wait loops](../hitbox-phases.md#rapid-jab-loops),
check synthetic Console counters through the wrap, the start and end of
each two-frame pulse, and the historical CSV independently. The
[collision samples](collision-witnesses.md#loop-landing-and-tether-runs)
cover Fox, Falcon, Kirby and Sheik, not Falco. The [independent timer replay](rapid-loop-timers.md)
predicts a one-tick difference between fresh and resumed relative waits
for Mewtwo `16:48` and Game & Watch `24:343`. The [native whiffs](rapid-loop-timers.md#native-whiffs)
confirm this on all 386 observed loop passes. Do not apply a constant
shift to either recording. From public 5 or 6, both first-phase
selections for Mewtwo return 0; plain and hitbox-ID queries return 12.
All miss the fresh pulse at 6 or resumed pulse at 7. From public 4
both first-phase selections return 5, before the first activation.
The [same error](rapid-loop-timers.md#native-whiffs) occurs at each
of the seven pulses. For Game & Watch, the same public 5 → 6 can create
different pulses, continue an existing pulse or have no active slots.

For Game & Watch `24:343`, count only the **first fresh pulse**. At unit
rate the first dispatch subtracts one from zero; relative wait 6 leaves 5.
The script enables IDs 0, 1 and 2 at base damage 3 for raw 5–7 (public
6–8). The CSV records activity at 5–7. With a grounded Fox at each pose's
X, plain and phase-selected `in_range` agree on **5→6 and 6→7**.
From 7, selection returns 8 and plain returns 0: row 8 exists with no
active CSV slots. This discrepancy stays outside the recount. Both paths
return 0 at X=1000. These offline lookups establish no timing after a
wrap or resumption, live collision, or correspondence of CSV slots to IDs.

### Landing attack clocks

The [common loader](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_LandingAir.c#L17-L69)
selects 70–74 when the aerial's landing-lag flag is set. It applies
L-cancel reduction before choosing the rate. Game & Watch's
[350–352](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGameWatch/ftGw_AttackAir.c#L554-L660)
call the lower-level loader directly, bypassing that reduction. Up uses
back-air lag. Motion starts at 0, speed 1, **then** rate changes to
`(animation_end + 0.1) / lag`. Relative wait `N` initially leaves `N−1`;
later dispatches subtract the actual rate. A frame key need not correspond
to one collision pass.

| Landing | DAT | Relative wait | Active CSV keys | Active catalog keys | First two CSV keys |
| --- | ---: | ---: | --- | --- | --- |
| Kirby `4:74` | 77 | 3 | 1 | 1–2 | 1, 3 |
| Pikachu `12:72` | 75 | 2 | 1 | 1 | 1, 2 |
| Pikachu `12:74` | 77 | 2 | 1–2 | 1 | 1, 2 |
| Game & Watch `24:351` | 75 | 2 | 1 | 1 | 1, 3 |

All four create fighter slots at script time 0. Keep the data unchanged.
Missing key 2 is not an inactive sample. Pikachu's down-air key 2 has CSV
activity but no pose. None has a CSV projectile marker. Game & Watch's
two 3% slots do not establish article damage. Its custom paths still need
live checks.

Console now adds one after truncating the raw counter on [all 135
dispatches](../hitbox-phases.md#aerial-landings): 38 historical `True`
entries, four earlier overrides, 92 absent flags and Peach `9:71=False`.
The last 93 have no packaged observations. The ordinary and L-cancel
traces confirm Peach's raw-zero start and show why counting elapsed
ticks cannot recover Kirby's and Pikachu's active keys.

### Tether aerials

[AirCatch](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_AirCatch.c#L85-L255)
enters at zero without another advance. A later callback creates and
positions the tether; creation failure and terrain can interrupt it.
Console already adds one. The catalog explicitly failed on bone 139
for all three. Project the recorded keys, not the lifetime of the article:

| Motion | DAT create → clear | CSV slots → public | Marker → public | Live enabled (public) |
| --- | --- | --- | --- | --- |
| Link `6:360` | 10 → 18 | 10–17 → 11–18 | 5 → 6 | 11–18 |
| Young Link `20:360` | 10 → 18 | 10–14 → 11–15 | 5 → 6 | Not witnessed |
| Samus `13:357` | 9 → 28 | 9–27 → 10–28 | none | 10–26 |

For both Links the marker sets `first_hitbox_frame` to 6. It is not a
fighter hit. The [recorder provenance and callbacks](../hitbox-phases.md#tether-aerials)
explain the CSV-only mapping, not Young Link's short recording or a ground
grab or pull clock. Samus's grapple disabled the slots two ticks before the
script clear. Her left-facing prediction also mirrors the recorded X
offset again; see [the paired control](collision-witnesses.md#loop-landing-and-tether-runs).

### Remaining inventory

The **26** catalog pairs outside the 764 positive checks include 135
phases, 480 poses and 803 CSV rows. Of these, 14 have different source
activity sets (eight `True`, six `False`). Equality on the other 12
(four `True`, eight `False`) is not evidence for retaining the keys.

Ten lack active CSV slots: both Climbers' 343, four Luigi and two Pichu
release tails, and Zelda 353/354. A flight recording is not a release.
Checking the **public** keys separately gives four disjoint reasons:

- **10** have no pose after 1: four [Reflectors](space-animal-clocks.md),
  [Bowser 363](bowser-clocks.md), [Rest 371](puff-clocks.md), Zelda 354
  and three [landing attacks](landing-clocks.md) (`12:72,74`, `24:351`).
  Starting at zero would invent a predecessor.
- **12** have later poses but no movement row at any of those keys:
  Kirby 74, both Climbers' 343, the two [Rollout releases](puff-clocks.md),
  Zelda 353 and the six release tails. A missing row cannot show a miss.
- **3** copied [Nana recordings](climber-clocks.md) (`11:344–346`) support
  package tests, not the native recruitment path. In [ten recruited
  sequences](climber-clocks.md#recruited-squall-recordings), Nana instead
  entered 359/360 alongside Popo. Takeoff at 34 or 41 preserved active
  slots despite an inactive airborne row. Keep the copied contexts
  excluded from the prediction count.
- **1** has a demonstrated discrepancy. Mewtwo's two first [rapid jab](rapid-loop-timers.md)
  phases predict 5 from public 4, then return 0 from 5 and 6. First
  activation was at public 6, then 7 on resumption. Do not count a
  positive on the wrong key or shift every traversal to fit the first.

The [recount](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/scripts/audit-prediction-coverage.py) runs the named
prediction tests and records phase-selected next-key results, excluding
the copied Nana motions. It compares the packaged CSV and catalog
activity directly, using the final CSV row per key. The table gives motion IDs
by internal fighter ID, not enum aliases or a list of offsets to apply.

| Fighter | Different source keys | Same source keys |
| ---: | --- | --- |
| 1 | — | 360, 365 |
| 4 | 74 | — |
| 5 | — | 363 |
| 10 | 343 | — |
| 11 | 343 | 344, 345, 346 |
| 12 | 74 | 72 |
| 15 | 350, 358 | 371 |
| 16 | — | 48 |
| 17 | 347, 348, 353, 354 | — |
| 19 | 353, 354 | — |
| 22 | — | 360, 365 |
| 23 | 347, 352 | — |
| 24 | — | 351 |

Across **all 790** catalog pairs:

| Console origin entry | Same CSV/catalog activity keys | Different activity keys |
| --- | ---: | ---: |
| `True` | 115 | 19 |
| `False` | 622 | 21 |
| Missing | 11 | 2 |

These counts inventory evidence, not conversions. Equal activity keys are
insufficient: both sources can share a raw origin. Different activity keys
can reflect missing samples, conditional ownership or runtime behavior
rather than a uniform offset. The 21 CSV pairs missing Console metadata
**include** the 13 catalog pairs. Of the 134 historical `True` catalog
entries, 117 are projected and 17 retain their keys. Among the latter,
three have generator adjustments. Three catalog projections lack metadata
and two (`19:342`, `9:360`) have `False`. The 42 source disagreements become 47
after projection: Fox `1:356` and Kirby `4:354,372,390` lack movement at public
2 despite a catalog pose. Mewtwo `16:342` has recorded activity at 1, 5–7
versus static 1, 4–6. Do not apply another offset based on this partition.

The 21 missing historical flags break down as follows. This table concerns
**Console only**. It does not turn identical inactive rows into evidence
for a recorder gap.

| Fresh raw | Fighter:motions | Evidence |
| --- | --- | --- |
| 0 | `2:350`, `25:350` | [Ground activation](branch-frame-origins.md#grounded-side-b-activation) |
| 0 | `1:194`, `3:370,375`, `4:388,390,397` | [Common getup entry and native whiffs](../hitbox-phases.md#charge-loops-and-cutter) |
| 1 | `3:369,372–374,377,378` | [Charge startup](special-witnesses.md), [releases](dk-clocks.md) |
| 1 | `4:389,396`, `15:365,366` | [Kirby startups](special-witnesses.md), [Sing](sing-clocks.md) |
| 1 | `20:187`, `21:50`, `25:50` | [Getup and dash attacks](normal-frame-origins.md) |

The generator adds one for `9:45,212,214`, `12:354,357`, `19:212,214,342`
and subtracts one for `13:66`, `16:48,342`. Of 1,592 pairs, only Yoshi
GuardHold `14:342` lacks a DAT record. Its inactive `-1` is not a timed
sample. Nineteen pairs have CSV hitbox activity but no phases beyond the
nine explicit extraction failures. Ten have phases but no active CSV slots.
Seventeen catalog actions loop their animation, nine use an animation timer,
eight loop the script and two (`4:354,372`) reach the extraction frame guard.
These sets overlap. Use the report for exact membership.

The Fox fixture has no public zero. In the DK/Marth fixture, 33 raw-zero
entries establish fresh starts for [14 pairs](../hitbox-phases.md#replay-counter-witnesses)
outside `actiondata.csv`. The 840 Console additions include those 14,
54 pulls, four grab overrides, 24 additional waits, 27 pummels,
two grounded side-B activations, 93 additional aerial landings,
three carried flights, Fox 355, DK 227, seven DownStand entries, four
Giant Punch loop/cancel entries, six Kirby Cutter/Stone motions, Ness
361, Peach 360, Mewtwo 343/348, [13 Jigglypuff motions](puff-clocks.md),
[ten respawn and movement clocks](#respawn-recordings),
[27 jump and fall clocks](#jump-recordings),
[six run, ledge and tumble clocks](#movement-recordings),
[five missed-tech bounces](#knockdown-recordings),
[two special landings](#wavedash-recordings),
[36 additional shield clocks](#shield-recordings),
[two frozen cargo clocks](#cargo-recordings),
[108 shouldered clocks](#shouldered-recordings),
[24 more platform drops](#deployed-match-recordings) and
[187 more capture and release clocks](capture-clocks.md),
[54 movement clocks](pass-movement.md), [108 sleep and bind clocks](sleep-clocks.md)
and [14 replay-backed exceptions](collision-clocks.md). Of the 840, 27 have
CSV rows. Separately, Console removes one historical increment on
Falco 184, a wait with no CSV rows.
DK 227 shares DK 224's clock but is absent from the fixture.
Twelve public zeros remain: eight action-91 wraps
across DK and Marth, and four fractional throw entries (`18:219,221`,
`3:239,241`). Both fixtures contain negative counters outside the catalog.
Neither records nonpositive public counters on observed catalog actions.
Neither observes Link or Roy or records enabled hitboxes. An action change
is not necessarily a fresh start; a repeated action can also restart.

[Replay checks](../../test_recorder_origins.py) confirm all four 91
entries start at 1. Each wrap goes 15→0→1 during uninterrupted hitstun.
At game frames 149 and 2849 both sides of the throw start at 0.877193
and later repeat integer 7. At 917 and 1129 the reversed matchup starts
at 1.149425 and skips 7. Keep truncation and the shared throw rate.
Neither a constant shift nor clamping to 1 preserves these observations.

For example, Marth `212/214` start at raw zero on replay frames 140/2808;
DK `212/214` at 1110/904. DK's second 212 at 2980 is interrupted. These
are entry witnesses, not evidence that a specific grab capsule was live.
At a capture transition the post-frame action can already be 213/215.

Closing #61 still requires per-action evidence for the remaining identity
and correction decisions, and runtime traces where entry, re-entry, timer
or callback behavior is ambiguous. The [live checks](collision-witnesses.md)
confirm grounded Link's transition at 14 and the fresh airborne Zelda clear
before collision. Do not extend them to untested paths. For further checks,
record the build, fighter and entry path, simulation tick, script
timer and command order, animation rate, raw float, public counter and each
capsule's state/damage at collision evaluation. Include adjacent ticks, a
whiff and an overlapping target. Separate enablement from intersection and
accepted damage. Exclude Zelda's carried re-entry when testing fresh 353→354.

## Offline roster profile

The [Shadow Ball](mewtwo-clocks.md#native-whiffs), [relative jab](rapid-loop-timers.md#native-whiffs),
[Rollout](puff-clocks.md#separate-recordings-and-collision-passes),
[Skull Bash and Thunder](pikachu-witnesses.md) and [Green Missile](luigi-clocks.md)
runs use the existing offline roster selector, **not** the earlier
no-cheat profile. A temporary Dolphin home disables the six system groups
and enables only Runner's `Crowd Control Unlock All` group (SHA-256
`201dbf900f2870592bcfd66da001dd43d7cf18842bc48b73103ee7b0af04a568`).
The Slippi device is present; spectator, recording and online play are
off. The harness permits Unix sockets only, reads the disc read-only,
drives controller pipes and observes guest state through DAP. Each run
compares 16 bytes at each of 42 probe sites with the retail executable.
Dolphin SHA-256: `bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46`.
Only complete runs with `end` before teardown are used.

As a control, replaying [Inhale](loop-witnesses.md) with this profile
matched all 222 collision observations on motion, raw counter, rate,
timer, slots, geometry, inputs and damage, plus all 650 negative grab
results. This is a path-specific control, not proof that every setting
or callback is identical. Collision and late snapshots are not Slippi
post-frame packets.

The numeric fixtures run without a disc or emulator. To regenerate them
from the private complete traces, set `OFFLINE` to the archive containing
the harness, manifest and JSONL inputs:

```sh
python -B scripts/extract-charge-witnesses.py "$OFFLINE" | cmp - test_artifacts/charge_passes.jsonl
python -B scripts/extract-relative-witnesses.py "$OFFLINE/relative.jsonl" | cmp - test_artifacts/relative_passes.jsonl
```

- `charge_passes.jsonl` (328 rows): `503ca38f1a9a41ca72ff21f48219a60045781a318b6e6d3617d6866521f5bed8`
- `relative_passes.jsonl` (386 rows): `d9818715d0c07cd6e9f9bb59fea940a0ed8118f0a19bb6a72f50a6a01d080979`

### Separate Slippi recordings

Two more offline matches repeated the Shadow Ball and jab inputs with the stock Slippi
Recording group enabled and only the tick probe armed during play.
Each temporary replay had a finalized raw length and one terminal GAME_END.
Before teardown, the harness decoded the payload-size table and retained
numeric POST_FRAME fields, not replay bytes. It compared the native
big-endian float at event offset `0x22` with `Console.step()` on the same
file for both ports over frames −123 through 400.

Both runs reproduced every pre-tick player snapshot in the trace window.
At frame `tick − 123`, motion, raw counter and percent match the separate
late snapshots for all **328** Shadow Ball and **448** jab samples.
Either adjacent frame fails every comparison. The promotions at Slippi
frames 164 and 174 carry raw 7 and then wrap to 0, parsed as **8→1**.
This checks sampling on these two paths, not the original CSV recording,
not aerial full charge and not the timing of changes within a tick.

The eight [Rollout runs](puff-clocks.md#separate-recordings-and-collision-passes)
use the same recording protocol. They match 2,146 late samples, but
at the accepted contact, collision evaluation sees 350 while the later
packet already reports 362. The two observations answer different questions.

Six more recordings match all 1,052 late samples for Pikachu and Pichu
Skull Bash and Thunder, plus ordinary Luigi Green Missile. Both adjacent
frames fail every comparison. On a separate run, both Luigi launches
misfired. The same inputs gave ordinary launches in the recording and
in a second trace. Only that second trace matches the recording. Keep
the misfire evidence separate. None of these whiffs proves contact,
resolves the six inactive release recordings or adds a prediction pair.
The [launch tests](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_launch_witnesses.py) check 466 release,
flight and Thunder attack samples, 338 with an enabled slot. To regenerate
the fixture from `side-probes/` and `side-post/` in the private archive:

```sh
python -B scripts/extract-launch-witnesses.py "$TRACE_ROOT" | cmp - test_artifacts/launch_passes.jsonl
```

### Respawn recordings

Eight finalized Slippi recordings cover Peach, Zelda, Sheik and Luigi.
P2 runs off 24 or 67 ticks later than P1. Both ports stay neutral
through descent, wait and the first fall packet. On all 16 paths,
descent lasts 60 frames and wait lasts 240. The reported hurtbox byte
is 0 through both actions and 1 on exit. The wait animation restarts
29 times without a new stock change: 12 Sheik, 13 Luigi, four Zelda.
Peach reaches raw 239. See [native entries](../hitbox-phases.md#halo-clocks).

Of 13,184 POST_FRAME samples (−123 through 700), **5,690** change by
one relative to `91999c4`, including **213** previously parsed zeros.
The other 7,494, including 1,560 `-1` sentinels, stay unchanged. The
[fixture](../../test_artifacts/respawn_passes.jsonl) keeps the 11,304
samples in 12, 13, 14, 29, 42 and 323. Each port lists
`[first frame, prior motion, motion, archived first counter, runs]`.
Start at raw 0 and apply each `[delta, count]` run. This preserves
Zelda's 19 samples at raw 10 and Peach's 0, 1, 3, 5, 7, 1 fall
without treating the animation as a timer.

Regenerate from the private numeric archive. The reducer checks the
manifest, capture profile, finalized window, both fighter identities,
input and hurtbox boundaries. The [tests](../../test_respawn_witnesses.py)
feed the raw counters through the current Console, not the archived parser.

```sh
python -B scripts/extract-respawn-witnesses.py "$TRACE_ROOT/halo-post" | cmp - test_artifacts/respawn_passes.jsonl
```

### Jump recordings

Ten finalized recordings pair PRE_FRAME input with POST_FRAME action on
both ports. Six start with a normal landing after respawn. On both Peach
and Zelda, X after raw 2 leaves the fighter in landing at raw 3. After
raw 3 it enters squat at raw 0. Reversing the port order and holding
through takeoff gives the same boundary. `can_jump()` describes the
current snapshot, not the next tick. The final public squat frames are
5 and 6. These matches test jump timing. The [separate L trials](#wavedash-recordings)
check dodge delivery.

Four more matches start the jump from standing. A fresh X edge after
release gives both directions of aerial jump. Each starts at raw 0,
lasts 60 samples for Peach or 50 for Zelda and enters FallAerial at 0.
After Peach's backward jump the fall starts 0, 1, 3, 5, 7, 1. The
finishing stick input at 258 overlaps only the tail of one such fall.
The [native dispatch audit](../hitbox-phases.md#jump-clocks) covers
157 nonempty animations, not 157 live paths. Only 12 of the 27 new
supplements have these direct recordings.

The [fixture](../../test_artifacts/jump_passes.jsonl) retains all 1,267
samples of 24–28 and 32 among 38,230 packets. Each port gives X-held
`[frame, stick X]` pairs, any overlapping finishing input, the first
edge's preceding and resulting `[motion, raw, archived parsed]` and
`[first frame, motion, raw counters]` spans. The archived parser returned
the raw counter on these spans. The [tests](../../test_jump_witnesses.py)
check every sample against the current Console.

Regenerate from `landing-input/`, `landing-reversed/` and `aerial-input/`.
The old aerial recorder rejected a processed direction bit after the
first Zelda match finalized. The reducer checks that recording offline
using physical X and the separate direction bits. Two unfinalized
attempts are excluded. No recordings or game files ship with these tests.

```sh
python -B scripts/extract-jump-witnesses.py "$TRACE_ROOT" | cmp - test_artifacts/jump_passes.jsonl
```

### Wavedash recordings

Three finalized Final Destination games use Fox, Peach and Zelda on
both ports. Each player taps Y on frames 50, 150, 250 and 350. The
one-frame L request aims 30° down from horizontal, inward for the first
three trials and outward for the last. The offsets below are relative
to the first tick **after** the last public squat observation (Fox 3,
Peach 5, Zelda 6). All frame numbers here are Slippi game frames.

| L offset | Previous POST → PRE → POST motion on the L tick | Result |
| ---: | --- | --- |
| 0 | 24 → 25 → 43 | Direct special landing at frame 53, 55 or 56; no POST_FRAME dodge |
| −1 | 24 → 24 → 24 | Jump then 30 samples of normal landing (42) |
| +1 | 25 → 25 → 236 | One jump sample and one dodge sample before 43 |
| +5 | 25 → 25 → 236 | Five jump samples and 32, 10 or 11 dodge samples respectively |

[Air dodge](../hitbox-phases.md#special-landing) advances to raw 1 on
entry. Special landing starts at raw 0. In these trials its ten samples
advance by about 3.01, giving public 1, 4, …, 28. The packaged DK replay
also has a slower landing that repeats 1. Do not count elapsed ticks by
subtracting animation keys. Neither motion has a packaged CSV row or
catalog pose. All 27 internal IDs map to DAT 36 for 43 and DAT 44 for
236; that is not live coverage for all fighters.

The [reducer](../../scripts/wavedash_clocks.py) checks the requests,
releases, PRE_FRAME motion, buttons, sticks and triggers, and mirrored
POST_FRAME movement through standing. The observed airborne Y range is
within −7 to 19; these bounds are trial checks, not stage geometry.
Each native read at tick `T` matches POST_FRAME `T−124` on motion,
counter and position. Shifting by either adjacent frame mismatches all
2,346 reads. The input sent at `T` reaches PRE_FRAME `T−122`. Compare
it with **POST_FRAME `T−123`** for the preceding observation.

The [fixture](../../test_artifacts/wavedash_clocks.jsonl) has 24 rows
`[fighter, port, jump frame, L frame, offset, requested X, requested Y,
samples]` and 888 samples `[frame, motion, raw, X, Y, airborne, jumps,
physical buttons]`. Stick requests precede analog correction. The
[offline tests](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_wavedash_clocks.py) check each public counter
and compare the real montage's pending inputs against all six on-time
trials through the first standing frame. The old wheel fails the twelve
Peach/Zelda special landings but matches the input schedule. These are
isolated controller trials, not a live Runner latency measurement.

```sh
python -B scripts/extract-grounded-entries.py --wavedash "$TRACE_ROOT/wavedash" | cmp - test_artifacts/wavedash_clocks.jsonl
python -m unittest test_wavedash_clocks
```

### Reflector recordings

Eight finalized Final Destination games used separated Fox or Falco
mirrors. P1 tested X and P2 tested Y. The [reducer](../../scripts/reflector_inputs.py)
checks 1,032 commands, 32,264 PRE/POST pairs and 15,848 native reads.
As above, tick `T` reads POST `T−124`, not the last POST before the
requested input. Either adjacent shift disagrees on every native read.
Both installed wheels returned identical counters. These are jump
requests, not tests of the attack hitbox, turn, airborne carry or latency.

In 216 trials, a new jump bit entered squat exactly when the **delivered
PRE** motion was loop (361). [Startup](space-animal-clocks.md) (360)
advances to raw 1 on entry. The last startup POST at public 3 precedes
PRE 361, so the next POST can already be squat at raw 0/public 1.
Otherwise loop starts at raw 0/public 1. Waiting for loop 3 loses inputs.

| Input observations | Count | Squat entries |
| --- | ---: | ---: |
| Fresh X/Y after startup 1 or 2 | 80 | 0 |
| Same jump bit still held | 300 | 0 |
| Other bit newly pressed while the first stays held | 16 | 16 |
| Press after a separate release packet | 32 | 28 |
| Other fresh presses | 112 | 96 |

These 540 observations include repeated held inputs. There were 140
jumps, 24 after startup 3 and 20 and 24 after loop 1 and 2 respectively.
An earlier B release can already have selected end (363) by PRE. For
example, after loop 22 the four reset trials retaining B jumped and the
four releasing B one tick earlier did not. Releasing B **with** a fresh
jump worked on 32/32 loop PREs but 0/8 startup PREs. The four simultaneous
opposite-button edges also worked on loop PRE. The
[loop callback](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftFox/ftFx_SpecialLw.c#L258-L278)
sets `isRelease` without clearing it on a later hold. No trial reasserted
B. Do not infer a deadline from the current loop frame alone.

The [fixture](../../test_artifacts/reflector_inputs.jsonl) has 4,068
samples. Rows identify fighter, trial (fresh, held, release, late),
port, startup, B release and return to standing. Each sample preserves
PRE motion, physical buttons, POST motion, raw and archived public
counter. [Tests](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_reflector_inputs.py) compare 48 matching
held-B handoffs through the jump request with `WavedashMontage`, plus
four separate `MultishineMontage` prefixes. They do not simulate a
whole wavedash from shine. The previous wheel failed all 48 handoffs.

```sh
python -B scripts/extract-grounded-entries.py --reflector "$TRACE_ROOT/shine" | cmp - test_artifacts/reflector_inputs.jsonl
python -m unittest test_reflector_inputs test_wavedash_inputs
```

### Deployed match recordings

The first six available matches per fighter in a snapshot of Zelda,
Mewtwo, Jigglypuff and DK history gave 22 distinct finalized games.
Check the decoded size and SHA-256 against the API before retaining
each `.slp` and its `.sha256` sidecar. The [reducer](../../scripts/reduce_platform_drop.py)
pins that set independently of the changing match list. It checks
207,972 game frames and 450,975 PRE/POST pairs, including nested Nana.
Only reduced numeric observations are checked in.

Three games contain all 34 platform drops: IDs 2 (10), 3 (3), 9 (1)
and 20 (20). Grounded 39 raw 3 precedes airborne 244 raw 0. The next
packet continues 244 at raw 1 in 27 cases and enters down air at
raw 1 in seven. Public sequences are 3→1→2 and 3→1→1. The earlier
[Puff trials](puff-clocks.md) and common Pass dispatch support the
mapping; this corpus does not cover every fighter or shield drop.
For the same corpus's grab observations see [capture clocks](capture-clocks.md).

```sh
python scripts/reduce_platform_drop.py "$TRACE_ROOT/public-matches" | cmp - test_artifacts/platform_drop_clocks.jsonl
python -m unittest test_platform_drop_clocks
```

### Cargo recordings

Two finalized Battlefield games swap DK and Fox between ports. The
[reducer](../../scripts/cargo_clocks.py) checks 7,192 PRE/POST pairs,
46 input changes and 3,036 native reads against POST frames 26–784.
Either adjacent alignment disagrees on 2,926 reads. The [fixture](../../test_artifacts/cargo_clocks.jsonl)
keeps both players on frames 380–826. Frames 785–826 have replay evidence only.

| DK motion | Frames in each game | POST samples | Native samples |
| --- | --- | ---: | ---: |
| 356 squat | 411–414, 519–522 | 16 | 16 |
| 358 jump and descent | 415–456, 523–564 | 168 | 168 |
| 357 drop, platform walk-off, stage walk-off | 479–496, 612–634, 770–826 | 196 | 112 |
| 359 landing | 457–472, 497–512, 565–580, 635–650 | 128 | 128 |

All 424 aligned samples have an animation tree, time zero and rate zero.
Squat and landing count down separately from 3 and 15. Jump can land
directly without passing through fall. [Console](../hitbox-phases.md#cargo-clocks)
now reports 1 throughout all four motions. Only DK's fall and landing change on the carrier
from the recorded `459d8b8` parse. Neither 360 nor a cargo release occurred.
Fox did not mash. The 266 clock differs on 226 frames between port orders;
do not apply DK's correction to the victim. No 269 was observed.
Before cargo, Fox's ordinary wait 227 on frames 389–390 reports raw
1→2 with DK on port 1 and 0→1 with DK on port 2. The four archived
values are unchanged; current Console reports 2→3 and 1→2 respectively.

```sh
python -B scripts/extract-grounded-entries.py --cargo "$TRACE_ROOT/cargo" | cmp - test_artifacts/cargo_clocks.jsonl
python -m unittest test_cargo_clocks
```

### Shouldered recordings

The [same two games](#cargo-recordings) cover Fox as victim. All ten
entries below start at raw 0, rate 1. All 188 samples have native and
finalized packet evidence. [Tests](../../test_cargo_clocks.py) compare
current Console values with the unchanged `459d8b8` fixture.

| DK | Fox | Starts per game | Both games |
| --- | --- | --- | ---: |
| 353 | 267 | 592, 707 | 52 |
| 354 | 268 | 605, 720 | 114 |
| 355 | 270 | 657 | 22 |

Motion 268 wraps at 755 in both games, raw 34→0 and public 35→1.
At 405 and 668, Fox first reports 266 at raw 1 with DK on port 1,
but 0 with DK on port 2. At 612 and 770 both report 0. Repeated
wait requests preserve the running clock. No one mashed.

The [shared dispatch](../hitbox-phases.md#shouldered-clocks) and DK-supplied
animations justify the other 26 contexts per motion. Those controls are
synthetic, not additional recordings. The walk selector adds 0–2 to
266; neither its fastest path nor the turn requests 269. Keep 269
and releases unchanged. No CSV row or pose was added.

**Wait 266.** Both callbacks in `ftCo_CargoWait.c:31–49` reach
`ftCo_Shouldered.c:30–55`. Fresh entry starts at zero; a request
while already waiting skips the motion change. At 405 and 668,
`ftCo_Throw.c:296–307` and `ftCo_CargoTurn.c:49–50` can request wait
before the victim advances. Raw 1 is then public 2, not a new origin.
All 656 mirrored Fox samples gain one; eight wraps become 50→1.

Five of the [22 deployed games](#deployed-match-recordings) contain
21 waits on P1 opposite P2 DK. Victims 2, 10, 11, 16 and 22 enter at
raw 0. Across 223 samples there are 141 unit advances, 60 double
advances and one wrap. One 83-frame wait continues through DK landing
and returning to cargo wait at raw 10 and 26. These packets establish
progression, not which inputs changed the rate. No fractional wait
occurred. The [tests](../../test_shouldered_wait.py) compare the archived
counters with synthetic Console parsing, not live bot input latency.

```sh
python -m scripts.reduce_shouldered_wait "$TRACE_ROOT/public-matches" | cmp - test_artifacts/shouldered_wait.jsonl
python -m unittest test_shouldered_wait test_cargo_clocks
```

### Shield recordings

Fourteen finalized Final Destination games paired Fox with Peach (six)
or Yoshi (eight), switching ports for each input schedule. The
[reducer](../../scripts/guard_clocks.py) checks both players' inputs,
PRE motion, POST shield strength and hitlag, and the archived parser.
All 9,380 native reads agree with POST `T−124`. Either adjacent
alignment mismatches 9,184 reads; stationary repeats alone cannot
distinguish a tick. Across 39,670 player frames the new wheel adds
one to exactly 252 Peach releases and 128 Peach stuns. Tested state,
jump, dodge and shield capabilities are unchanged.

Each defender first raised and released light shield, then clicked L
from light shield. Peach's reflect held −2 after startup −1; direct
reflect held −1. Yoshi's 345 carried raw 2 from 341 or started at 1.
Fox then hit shield with up smash on frame 270. Hitlag counted 9→1
on 270–278. The following frames differ:

| Trial | Impact | First unfrozen POST (279) | Release starts |
| --- | --- | --- | --- |
| Peach, hold L until 310 | 181, raw 0 | 181, raw ≈1.9052 | 180 at 310 after hold |
| Peach, release L at 273 | 181, raw 0 | 181, raw ≈1.9052 | 180 at 289, PRE 179 |
| Peach, light shield at 268 only | 181, raw 0 | 181, raw ≈1.1709 | 180 at 296, PRE 180 |
| Yoshi, hit during hold (342); keep L or release at 273 | 344, raw 100 | 342, raw −1 | 343 at 311 or 280 |
| Yoshi, analog 0.95 at 268 only (341) | 344, raw 4 | 344, raw 5 then 6 | 343 at 281 |
| Yoshi, digital L at 266–272 (345) | 344, raw 6 | 342, raw −1 | 343 at 280 |

Peach's stun repeats public 1 during hitlag. Then it advances by
successive single-precision additions, not a fixed number of public
keys. Both release animations restart at raw 0. Yoshi's impact selects
animation ID 40 **without an animation tree** on all 76 samples. Keep
the observed counter. Neither 100 nor a fresh start applies universally.
These trials do not determine shield stun for other hits or pressures.

The [fixture](../../test_artifacts/guard_clocks.jsonl) contains 1,822
defender samples in 156 spans. Rows give fighter, port and trial. Each
span stores first frame, previous POST motion, entry PRE and POST motions,
next motion, animation ID, tree presence, rate, raw counters and hitlag.
[Offline tests](../../test_guard_clocks.py) feed every sample through
Console. The previous wheel fails 24 spans. The other fighters follow
the [common dispatch](../hitbox-phases.md#shield-clocks), not new live
recordings. Neither the CSV nor the catalog supplies the missing clocks.

```sh
python -B scripts/extract-grounded-entries.py --guard "$TRACE_ROOT/guard" | cmp - test_artifacts/guard_clocks.jsonl
python -m unittest test_guard_clocks
```

### Movement recordings

The same ten recordings contain nine additional spans: five runs
after dash and two ledge waits followed by timeout into tumble.
The [fixture](../../test_artifacts/movement_passes.jsonl) preserves
all 1,677 raw counters, adjacent `[motion, raw]` pairs and runs of
`[hurtbox state, length]`. The archived parser returned `int(raw)`.
Against `fc29146`, all nine spans fail the public-counter check.

Peach and Zelda enter Run at raw 0 after Dash 15. Fractional wraps
can repeat public frame 1. Zelda's two ledge waits start after
CliffCatch 7. Four cycles of 160 frames do not refresh the first
30 intangible frames. Timeout begins DamageFall at raw 0, without
a hit, and it wraps twice. The [callbacks and dispatch](../hitbox-phases.md#running-and-ledge-timeouts)
match Peach's. Neither RunDirect carry nor a damage launch was observed
in these recordings. No CSV or catalog keys change.

```sh
python -B scripts/extract-jump-witnesses.py "$TRACE_ROOT" --movement | cmp - test_artifacts/movement_passes.jsonl
```

### Peach ledge timeout

Two additional Pokémon Stadium matches mirror Peach on ports 1 and 2.
Both players hold X on Slippi frames 73–79, then tap X on 84. Only
the target holds outward on 84 and inward on 145–153. It stays neutral
afterward. The other port holds outward from 258 to finish the match.
Both targets are at 0% with no hitlag and no parasol.

| POST_FRAME | Motion | Raw → public | Hurtbox state |
| --- | --- | --- | --- |
| 201 | FallAerial | 1 → 2 | 0 |
| 202–208 | CliffCatch | 1–7 → 1–7 | 2 |
| 209–848 | CliffWait | 0–159 → 1–160, four cycles | 2 through 238, then 0 |
| 849–919 | DamageFall | 0–29 → 1–30 twice, then 0–10 → 1–11 | 0 |
| 920 | DeadDown | −1 → −1 | 0 |

The [reducer](../../scripts/cliff_timeouts.py) checks 5,698 PRE/POST pairs
and matches 1,862 native pre-tick reads to POST_FRAME `T−124`. Submitted
inputs appear in PRE_FRAME `T−122`. Do not use PRE_FRAME motion as the
previous POST_FRAME. The [float at `fp+0x2344`](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/types.h)
decreases from 640 to 1 on both waits. At public 1 it reads 640, 480,
320 and 160. Neither the timer nor intangibility restarts on wrap.
The [expiry check](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_CliffWait.c#L37-L74)
explains departure; the reads do not sample zero or the callback itself.
This does not test high percent, manual release or damage launch.

The [fixture](../../test_artifacts/cliff_timeouts.jsonl) stores unit-rate
spans `[first frame, motion, first raw, first public, hurtbox state,
first timer or null, count]`. The timer steps down; the counters step up.
Against `fc29146`, 1,280 wait and 142 tumble samples gain one. The 18
adjacent samples do not change. The fixture needs no private recording.

```sh
python -B scripts/extract-grounded-entries.py --cliff "$TRACE_ROOT/cliff" | cmp - test_artifacts/cliff_timeouts.jsonl
python -m unittest test_jump_witnesses
```

### Knockdown recordings

Twelve finalized Final Destination games pair Fox with a neutral target
on either port. Fox walks inward at processed X ±0.5 on frames 28–168,
brakes on 169, presses up+A on 250 and holds A until the release below.
The table uses Slippi game frames, **not** animation counters. Each row
represents two games. In the first two rows the charge ends automatically
before the button is released.

| Target | Release | Impact | DamageFall 38 | Bounce (motion) | Wait | Stand |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Peach | 324 | 316 | 385 | 398 (183) | 424 | 644 |
| Zelda | 324 | 316 | 385 | 402 (183) | 428 | 648 |
| Peach | 289 | 294 | 362 | 365 (191) | 391 | 611 |
| Zelda | 289 | 294 | 362 | 369 (191) | 395 | 615 |
| Samus | 314 | 316 | 385 | 397 (191) | 423 | 643 |
| Falco | 314 | 316 | — | 362 (183) | 388 | 608 |

On impact, Fox's up-smash froze at raw 7 and DamageFlyTop at raw 1.
The earlier hits froze for 10 samples, the others for 11. Falco entered
the bounce directly, retaining a counter of 6 for all 26 samples with
the native stun bit clear. The other paths entered DamageFall at raw 0.

[DownBound, DownWait and DownStand](../hitbox-phases.md#missed-tech-and-getup-wait)
began at raw **0, 1, 0** respectively. Each begins at public 1. The bounce
lasted 26 samples, the wait 220 and the automatic getup 30. The wait
counter at POST_FRAME `0x2B` counted down 220→1 independently of all 34
animation wraps through zero. A return from DownDamage need not restart
that timer. No wait granted an ordinary attack or grab.

The [reducer](../../scripts/knockdown_clocks.py) checks the input history
and 37,692 PRE/POST pairs. On frames 238–510, 6,552 native reads on both
ports match motion, raw float bits and the hitstun flag (`fp+0x221c & 2`
against POST_FRAME `0x29 & 2`). That window covers 1,234 wait samples
and ten wraps; later samples have packet evidence only. As with the
ledge trials, ten hash-only packets per game preclude rebuilding a
complete replay digest.

The [numeric fixture](../../test_artifacts/knockdown_clocks.jsonl) covers
4,194 target samples from impact through getup in 150 spans. Each span
stores `[first frame, motion, raw, parsed by f5dac67, state counter,
hitlag, flags, airborne, hurtbox, length]`. During hitlag the animation
and state counters freeze. Otherwise the animation advances by one;
the launch and wait timers count down to zero. The [Console tests](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_knockdown_clocks.py)
compare each expanded key. Compared with `f5dac67`, 260 bounce samples
gain one and 440 Falco wait samples lose one. No packaged row changes:
Samus 191 reaches public 26 but has no CSV key 26. The old wheel
inserted a new key on each of 1,141 missing-key roll probes. The
corrected wheel inserted none. Both returned identical predictions for
23,788 recorded keys across two facings and four stage positions.

```sh
python -B scripts/extract-grounded-entries.py --knockdown "$TRACE_ROOT" | cmp - test_artifacts/knockdown_clocks.jsonl
python -m unittest test_knockdown_clocks
```

### Grounded dance recordings

Twelve finalized Final Destination matches (**30,732 POST_FRAME packets**)
cover Marth and Roy in both directions. Both ports face inward and mirror
each other's X positions. Motion 349 starts at raw 1 on Slippi frame 28,
351 at raw 0 on 43 and the third move (up, side or down) at raw 0 on 67.

- [With a fourth input](../../test_artifacts/dance_entries.jsonl): six matches,
  15,420 packets. Repeating the third direction on frame 95 gives 24 third-
  and fourth-move spans with 976 samples.
- [Without a fourth input](../../test_artifacts/dance_thirds.jsonl): six matches,
  15,312 packets. The 12 uninterrupted third moves give 552 samples. Their X
  positions match the first set through raw 27, then continue through raw 45.

Both fixtures include the adjacent packets' motions, counters and X positions.
All ranges are inclusive. Each successor starts at raw 0, public 1.

| Motion | Slippi frames | Raw | Public | Next motion | CSV keys compared |
| --- | --- | --- | --- | --- | --- |
| 352, 353, 354 with fourth input | 67–94 | 0–27 | 1–28 | 355, 356, 357 respectively | 1–27 |
| 352, 353, 354 uninterrupted | 67–112 | 0–45 | 1–46 | 14 (Wait) | 1–45 |
| 355, 356 | 95–144 | 0–49 | 1–50 | 14 (Wait) | 1–49 |
| 357 | 95–154 | 0–59 | 1–60 | 14 (Wait) | 1–59 |

The [displacement test](../../test_dance_witnesses.py) compares
`facing × (X − previous X)` to the historical CSV, starting with the
predecessor's X. All **952 + 540 = 1,492** observations agree within
0.000004 per delta across **584 distinct CSV rows**. Uninterrupted moves
add 108 distinct rows (keys 28–45 for three motions on two fighters).
Key 1 matches stationary raw 0. Each raw-1 delta differs from every row
of its action by more than 0.008; the CSV lacks public 2. Keys 2 onward
match the same raw counters (`public frame = raw + 1`).

At raw 6 both adjacent CSV keys differ by more than 0.001 on all 36 spans.
At raw 28 of every uninterrupted third move, keys 27 and 29 each differ by
more than 0.00006. Stationary runs cannot distinguish adjacent samples:
Roy 354 stays still from raw 12 through 26.

The first **Wait** packet on frame 113 still moves forward after Marth 354
(+0.030624) and backward after Roy 352 (−0.138206). On frame 145 after
356, Marth moves −0.048676 and Roy −0.053337. All other returns to Wait
have zero displacement. These deltas belong to motion 14 and are excluded
from the CSV comparisons.

These grounded whiffs avoid the [Stadium platform clipping](branch-frame-origins.md#grounded-movement-at-entry).
They establish movement on the observed routes only. The [phase boundaries](branch-frame-origins.md#marth)
come from the scripts and catalog. Hitbox geometry, collision timing and
[prediction direction](#timing-does-not-verify-direction) require separate checks.

From `ac57e9f` to `46d8a53`, only `26:352–357` change in the paired and
disc-free reports. Neither replay changes.

```sh
python -B scripts/extract-grounded-entries.py "$TRACE_ROOT/roy-flat" | cmp - test_artifacts/dance_entries.jsonl
python -B scripts/extract-grounded-entries.py --thirds "$TRACE_ROOT/dance-third" | cmp - test_artifacts/dance_thirds.jsonl
```

### Dance input windows

The [schedule](branch-frame-origins.md#dance-input-windows) uses the public
observation **before** the tick that processes B. It is not the list of
active hitbox frames. The [disc audit](../../scripts/audit-dance-windows.py)
checks 24 motion assignments, callbacks and command streams. Each sets
and then clears `cmd_vars[0]`. Eleven air scripts jump to their ground
script; Roy 361 has separate commands with the same gate as 352. Raw
gate 8–26 means public 7–25 for both openers. Continuations enter at
raw 0 instead, so their public request bounds equal the raw gate bounds.

The [numeric fixture](../../test_artifacts/dance_windows.jsonl) covers
34 finalized Final Destination matches, **87,250** PRE_FRAME/POST_FRAME
pairs. The [reducer](../../scripts/dance_windows.py) compares all 4,868 pre-tick
snapshots with the recording for motion and raw counter, and checks the
dance gates against the audited script bounds. Harness tick `T`
reads POST_FRAME `T−124`; the isolated B it submits arrives in PRE_FRAME
`T−122`. Use the immediately preceding POST_FRAME (`T−123`) for the
request, **not** the harness read that scheduled it. The game processes
the gate update before evaluating the button edge. These offline trials
do not measure live Runner latency.

Each row identifies fighter, trial and port. Samples are `[Slippi frame,
motion, raw, public, gate, failure latch, hitlag]`. `entry` is the first
dance sample **in the command capture**, sometimes mid-chain. `requests`
and `landings` pair adjacent samples across follow-up B and ground
transitions. Of 132 captured follow-ups, 94 advanced, 24 set the latch,
12 failed on retry and two arrived during a freeze. Another 24 setup
follow-ups precede the command capture; their inputs are recorded but
their gates are not. `freezes` marks hitlag entry with opposing damage. The
[tests](../../test_dance_witnesses.py) also send the raw samples through
the current Console parser.

- **24 grounded matches, 61,410 pairs.** For both fighters and each of
  349–354, P1 succeeded at the first and last request. P2 failed one
  frame early, on retry two frames after the window opened and one
  frame late (60 probes total). The early edge set `cmd_vars[1]`;
  the retry failed despite an open gate. On Marth 349, P2 pressed at
  Slippi 34 after public 6, then at 37 after 9. P1 pressed at 35 after
  7 and entered 351 at raw 0/public 1. The old `097173c` schedule sent
  Marth's queued edge early on all six steps and closed Roy 350/359 late.
- **Four air starts, 10,190 pairs.** Both opener endpoints succeeded.
  Routes requested on public 7 → 16 → 15 or 25 → 32 → 15. All eight
  landings advanced the raw clock by one and retained the observed gate
  and latch. Roy P1 in `carry` landed on 353 at public 15 and immediately
  continued to 355. These are side routes, not all aerial boundaries.
- **Six contact matches, 15,650 pairs.** On both fighters a B tap while
  public 6 stayed frozen (hitlag 3 → 2) neither advanced nor latched.
  A separate edge after public 8 advanced. In the `resume` runs, both
  349 → 351 after 7 and 351 → 353 after 16 succeeded despite four
  preceding hitlag packets per contact. This does not establish geometry,
  collision priority or behavior at every hitlag boundary.

The first command needs the clean extractor and local disc described
[below](#reproduce). The second needs the private archives `dance-gates`,
`dance-variants`, `dance-hit` and `dance-resume`. The tests need neither.

```sh
PYTHONPATH="$EXTRACTOR" python -B scripts/audit-dance-windows.py "$ISO"
python -B scripts/extract-grounded-entries.py --windows "$TRACE_ROOT" | cmp - test_artifacts/dance_windows.jsonl
python -m unittest test_dance_witnesses test_knockdown_clocks test_wavedash_clocks
```

### Running grab recordings

Six more matches (16,984 POST_FRAME packets) cover both directions for
Mario, Kirby, Ness, Luigi, Dr. Mario and Pichu. Each whiff enters motion
214 on frame 34 from Dash 6 and returns to standing on 74. The
[fixture](../../test_artifacts/grab_entries.jsonl) retains X from frame
33 and raw 0–39. [All 468 comparisons](../../test_recorder_origins.py)
at raw 0 and 2–39 match CSV 1–39 within 0.000002. No row matches
[raw 1](branch-frame-origins.md#running-grabs-with-animation-driven-movement)
within 0.01. Only those six first keys change versus `46d8a53`.

The [native entry](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Catch.c#L103-L113)
starts at zero and [clears the root displacement](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L1307-L1313).
[CatchDash physics](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Catch.c#L153-L158)
uses [animation movement](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ft_084E.c#L78-L88)
on these six paths. Independently, the pinned extractor finds TransN
root motion on DAT 243 in each case. Its nominal deltas match the 228
CSV keys 2–39 within 0.000008. Do not apply the friction test to these
animations or treat these whiffs as evidence for hit or pull timing.

```sh
python -B scripts/extract-grounded-entries.py --grabs "$TRACE_ROOT/grab-flat" | cmp - test_artifacts/grab_entries.jsonl
PYTHONPATH="$EXTRACTOR" python -B scripts/audit-grab-displacement.py "$ISO" melee/framedata.csv
```

The first command needs the private archive. The second needs only
the extractor and disc described below. The checked-in fixtures and
their unit tests need neither.

### Provisional first rows

The following 47 pairs map CSV 1 to public 2 without establishing whether
the recorder kept raw 0 or raw 1. All 47 first rows are inactive and
stationary. In 44 the entire payload also matches CSV 2. The exceptions
are `0:45`, `4:45` and `17:45`: their second rows are active, but the
first row still cannot distinguish the two inactive counters.

| Motion | Internal fighter IDs | Pairs |
| --- | --- | ---: |
| Jab 2 (45) | 0, 3, 4, 5, 6, 8, 10, 11, 14, 17, 20 | 11 |
| Jab 3 (46) | 0, 6, 8, 17, 20 | 5 |
| Standing grab (212), excluding tethers | 0, 3, 4, 5, 8, 10, 11, 14, 16, 17, 21, 23, 24, 25, 26 | 15 |
| Standing and aerial tethers (212, 360) | 6, 20 | 4 |
| Grounded second moves (350, 351) and aerial follow-ups (359–366) | 26 | 10 |
| Hand Slap (384) | 3 | 1 |
| Taunt (264) | 17 | 1 |

To reproduce, select `contexts` in `origins.json` with
`parsed_first_positive_key == 2` and an effective CSV shift of `+1`
(`csv_only_shift` if present, otherwise `packaged_shift`). Exclude
[Shadow Ball full charge](mewtwo-clocks.md) `16:343,348`, whose **first**
rows are active at raw 1; only their inactive second rows are ambiguous.
Kirby `4:396` and Zelda `19:346` start at CSV 2 without any shift.
Compare rows by numeric key, not file order, ignoring the frame column.
Only the first three table rows belong to the [68 normal projections](normal-frame-origins.md).

## Reproduce

From this checkout, use a clean extractor worktree at
`d255abefd162cfb63aabe875fb99aec4b62726ef` and a local NTSC-U 1.02 disc.
Set `EXTRACTOR` and `ISO` to their paths. For a disc-free run omit the
first two commands, the `--disc-report disc-report.json` argument
and the `scripts/action_dispositions.py` comparison. That comparison
requires the paired report. `test_action_dispositions` checks the
published ledger without a disc.

```sh
PYTHONPATH="$EXTRACTOR" python scripts/audit-disc-frame-origins.py \
  "$ISO" melee/framedata.csv > disc-report.json
PYTHONPATH="$EXTRACTOR" python scripts/audit-disc-frame-origins.py \
  "$ISO" melee/framedata.csv --normal-windows | cmp - test_artifacts/normal_windows.csv
PYTHONPATH="$PWD" python scripts/audit-frame-origins.py \
  --disc-report disc-report.json --replay test_artifacts/test_game_1.slp \
  --replay test_artifacts/test_game_2.slp > origins.json
python scripts/action_dispositions.py origins.json | cmp - docs/sweetspot-roster-audit/action-dispositions.md
python -m unittest test_action_dispositions
# From the botmelee checkout, with both libraries installed:
python tests/audit-prediction-coverage.py
python -m unittest test_hitbox_phases test_collision_witnesses test_grab_witnesses
python -m unittest test_hand_slap_witnesses test_game_watch_clocks test_plumber_clocks test_sword_special_clocks
python -m unittest test_recorder_origins test_pikachu_witnesses test_space_animal_clocks test_zelda_clocks
python -m unittest test_climber_clocks test_squall_clocks test_luigi_clocks test_dk_clocks test_falcon_clocks
python -m unittest test_special_witnesses test_bowser_clocks test_ness_clocks test_link_clocks test_samus_clocks test_sing_clocks
python -m unittest test_peach_clocks test_yoshi_clocks
python -m unittest test_charge_witnesses test_relative_witnesses
python -m unittest test_rollout_witnesses test_launch_witnesses test_respawn_witnesses test_jump_witnesses
python -m unittest test_dance_witnesses test_knockdown_clocks test_wavedash_clocks
python -m unittest test_cargo_clocks test_guard_clocks test_reflector_inputs test_wavedash_inputs
python -m unittest test_shouldered_wait test_capture_clocks test_platform_drop_clocks
python -m unittest test_pass_movement test_sleep_clocks test_collision_clocks
python -m unittest test_loop_witnesses test_inhale_clocks test_sheik_clocks test_puff_clocks test_mewtwo_clocks test_landing_clocks
python -m unittest test.PostFrameParsingTests.test_grab_clocks_keep_pull_time_and_restart_wait_and_pummel \
  test.SLPFile.test_replay_animation_origins_preserve_rate_freeze_wrap_and_fraction
```

`contexts["fighter:action"]` joins source and public active keys, first
observed sample, historical IASA flag, Console metadata and optional disc
record. `console_zeroindex` is the historical flag, not the effective
Console rule. Apply `console_supplements` and `console_removed_increments`
only to that flag. `packaged_shift` translates catalog keys; `csv_only_shift`, when
present, replaces it for the CSV. `csv_key_overrides` maps individual
source keys directly to public keys instead of adding the CSV shift.
The audit rejects collisions between distinct source keys. `events`
rows are `[local frame, animation time, change, ID, DAT
offset, create damage or raw edit value]`; `waits` rows are `[dispatch
frame, DAT offset, mode, argument]`. The replay section separates raw
consecutive post-frame packet transitions from accepted Console snapshots.
The paired audit rejects mismatched extractor, build, CSV digest, context set
or eligible activity after generator offsets (except explicit pose failures).

Reference SHA-256, using the commands and replay order above:

- `disc-report.json`: `16dcdf471d2cb802f92f26fc83506016a8ada8bc8515443e042ba7d57dd404b8`
- `test_artifacts/grab_passes.jsonl`: `3baee71f108f4c9dbb5218580c9da8f2f8659b02c3f7e12269e8c516237b2962`
- `test_artifacts/hand_slap_passes.jsonl`: `52f0e73b10226836dec81d2c3493d92c9158b0d4dee04024ffad8056877e1725`
- `test_artifacts/pikachu_passes.jsonl`: `09ca05fddc649dea83429bcaa99f7dea81b6af5f015f790348ac7a004b7615c4`
- `test_artifacts/special_passes.jsonl`: `4782805ef26bb39d2da9e237af41e727206b3d3282eb31e51b825efbe609adb6`
- `test_artifacts/loop_passes.jsonl`: `cb19a376f878e6e39c07b53fa44b7f375cc587d9514fcb585147ba16dbac56dd`
- `test_artifacts/rollout_passes.jsonl`: `7e5693bd100853dd8b848ee98cb710c7a2e374ee370d72fa33579190967abef4`
- `test_artifacts/launch_passes.jsonl`: `800c33d7729d3bd7f676db1dbf4d3ee0704ce58fce8f3af17f96ba8461ac658d`
- `test_artifacts/respawn_passes.jsonl`: `d7eb78f90176d71d91c2e86ee5bec33d3e8420dbf6a1db74b4ed3a333db497c6`
- `test_artifacts/jump_passes.jsonl`: `ae8116a4d0367f3eeb5a694898d095f52d6c57821d01b9b4d0d88e2a012335c8`
- `test_artifacts/movement_passes.jsonl`: `52426bd7a53a6dc726f834d90bd55c77ca2ae269603f4a08bd17e8a659d7ae00`
- `test_artifacts/cliff_timeouts.jsonl`: `f6ecafe68a01ffdad1e7ae8f1077a178e9d24d2f4f246c35068d291603b37869`
- `test_artifacts/knockdown_clocks.jsonl`: `71cd3cdc3f5cc57e4b253bec87c55ede1416e9180c028b58a12512a662749d58`
- `test_artifacts/wavedash_clocks.jsonl`: `02ef36cff4c80babaa4f42a6e93d4d1cc2085bc6a3cfbdee332b18affd07cfd3`
- `test_artifacts/reflector_inputs.jsonl`: `867b20f33426bd09debb1e86b50e83ce4c109796d03277dbdaaef8b3e733af16`
- `test_artifacts/cargo_clocks.jsonl`: `d15ecbcf69871553086e46819d4e8a36d2a39997a11bf59de1e2fb52efd8878a`
- `test_artifacts/platform_drop_clocks.jsonl`: `3cc4c3ad2bc3407b43f23b72e08cdb11c91965262bd4bb6c411f73ad111ad0c3`
- `test_artifacts/squall_clocks.jsonl`: `afaaf86cb0e89dfd5c39e4c0edb43e016bbcd10a96aa9ea86742b7cd022fc85c`
- `test_artifacts/guard_clocks.jsonl`: `33f5cfe26089bf83ae32cc4006c457fd5029d1da53d5055f1a7148a74f272947`
- `test_artifacts/dance_entries.jsonl`: `9224bf8fe11dfbdd41d2dae9bb08066a1944d7f16d180f6027067cb83f7911d0`
- `test_artifacts/dance_thirds.jsonl`: `7a78797d600b73a1ed4c7d2aa50d10497268a3eb51ff26199ff7378a4adaec06`
- `test_artifacts/dance_windows.jsonl`: `9d378f6b08e5b24dda1061a12118fc36039a01aea9ced498977128aa276ed054`
- `test_artifacts/grab_entries.jsonl`: `2865fba877397c332988afc2670627ca6bdd5db5ae6e33629a5692ccb1b4bc18`
- `test_artifacts/capture_clocks.jsonl`: `8a38b33baa9b1977a758ae3e8c290aff6ea73b4ca70df60a74938a3eeb18222c`
- `test_artifacts/pass_movement.jsonl`: `f4f612c3c11aeb509312e0f8d8283d14a4bd02ac090c3dbfef5fc075010cb281`
- `test_artifacts/sleep_clocks.jsonl`: `932c89a10a258d4b0039c8705b1a595c17b7f644b36c2c9f2868686c0d499da0`
- `test_artifacts/collision_clocks.jsonl`: `b09b4fce02b78e9e312e05829e13092fccd9794fde32108237e91d118562df70`
- `test_artifacts/shouldered_wait.jsonl`: `0576fa55950aa919a71f0bd5254e76ffe54df5d348782b9628bb8106abc6ef9e`
- `origins.json`: `0afaee3e8186320fc0c14b3d76d30953149206d1301d650640d81f74a51b3dee`
- `origins.json` without `--disc-report`: `c2548f483ce8de49ad6c31fa2b7a9f73d362af0950c1e4df326230ae502f9011`

For catalog regeneration, follow [the pinned extractor procedure](../hitbox-phases.md#regeneration)
with a temporary output path, then `cmp` against the checked-in JSON.
Neither verification writes to the disc, recorded replay or packaged data.
