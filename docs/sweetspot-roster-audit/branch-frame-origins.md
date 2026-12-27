# Frame origins for dance follow-ups, grabs, jabs, activated side-B and Spin Attack

The pinned [`d255abe` extractor](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef)
and NTSC-U 1.02 disc reproduce all 376 Roy and 136 Link stored pose samples,
matching ID, bone, damage, angle and XYZR. Historical CSV and catalog active
keys agree for all 19 actions. This supports source-key alignment, not
equivalence of CSV and catalog geometry or independent live timing.

## Roy

Openers (`26:349`, `26:358`) advance animation immediately after entering at
start 0/rate 1. The sixteen chained branches enter at start 0/rate 1 without
that extra advance. The `actiondata.csv` `zeroindex` flags are `False` and
`True`, respectively. The generator applies no compatibility offset to these
states. Script create and clear keys agree with the catalog, and the records
contain no animation-timer command. See the [shared entry callbacks][dance]
and [Roy's MotionState table][roy].

| Ground/air IDs | Source active frames | Public active frames |
| --- | --- | --- |
| 349/358 | 6–8 | 6–8 |
| 350/359 | 11–14 | 12–15 |
| 351/360 | 13–15 | 14–16 |
| 352/361 | 12–13, 14–16 | 13–14, 15–17 |
| 353/362 | 10–13 | 11–14 |
| 354/363 | 15, 17, 19, 21 | 16, 18, 20, 22 |
| 355/364 | 19–24 | 20–25 |
| 356/365 | 22–25 | 23–26 |
| 357/366 | 12–14, 18–20, 24–26, 30–32, 36–37 | 13–15, 19–21, 25–27, 31–33, 37–38 |

Re-key parsed CSV data and public phases for the follow-ups; preserve every
original pose, combat value and label. The 13–14 public third-up clean window
agrees with the pinned move table, but the ground/air trajectory difference
remains and no label is implied. The [input tests](#dance-input-windows)
cover selected landings and hitlag, not the full collision timeline.

### Grounded movement at entry

The [original Roy rows](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/7d4899f5b4e9f77b97a7daaf686ce607771b377f/melee/framedata.csv#L25827-L26118)
still have the same 292 horizontal deltas for `26:352–357`. On Final
Destination, both ports started from standing, facing inward. After
349 → 351, choose up, side or down, then either stay neutral or repeat
that direction for the fourth move. For each follow-up, subtract the
previous POST_FRAME X (including the predecessor at entry) and multiply
by facing. Both ports stayed grounded without contact.

| Motion | Raw 0 | Raw 1 (absent from CSV) | Raw 2 |
| --- | ---: | ---: | ---: |
| 352 | 0 | 0.343117 | 0.856815 |
| 353 | 0 | 0.380749 | 0.754574 |
| 354 | 0 | 2.377926 | 2.959320 |
| 355 | 0 | 0.815094 | 0.855202 |
| 356 | 0 | 0.357803 | 1.251820 |
| 357 | 0 | 1.286812 | 1.515259 |

The [two routes](public-frame-verification.md#grounded-dance-recordings)
agree through raw 27 of 352–354. Without the fourth input, all three
motions run through raw 45 (public 46) before Wait. With it, 355–356
run through raw 49 and 357 through raw 59. Across both facings, every
CSV row for Marth and Roy 352–357 matches within 0.000004. Key 1 matches
stationary raw 0. Raw 1 has no matching row. Retain **public 1**, leave
**2 missing** and map keys 2 onward to 3 onward. Residual movement on
the first Wait packet belongs to motion 14.

The displacement check cannot identify the exact recorder build.
Stadium's platforms constrained the fourth move near `|X| = 25`, so
those runs are not free movement controls. Do not extrapolate to Roy's
stationary second moves or aerial recordings.
See [verification PR #72](https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/72).

## Marth

The same [native code][dance] handles Marth `18:349–366`. The pinned disc
extractor applies no compatibility offset. All 376 pose samples reproduce,
and all 18 CSV and catalog active sets agree. No action uses an animation
timer command. Both openers retain 6–8. Only the 16 chained branches
receive `+1`. Two rows differ from Roy's table:

- **352/361 (third up):** DAT 306/315 create IDs 0–3 at 12 and clear at
  17. Each Marth ID has one continuous **6%/80°** phase at source 12–16,
  public **13–17**. Roy recreates all four IDs at 14, splitting the same
  active interval into public 13–14 and 15–17. See the
  [ground and air signatures](../sweetspot-labels.md#double-edge-dance-audit-no-additional-labels).
- **354/363 (third down):** Marth creates at 14 and clears at 18
  (source 14–17, public 15–18). Roy has four isolated pulses.

An independent [historical capture][capture] uses fighter ID **23** for
Marth, not today's 18. Group active CSV `(x, y, size)` triples by frame,
then minimize maximum absolute component error across slot permutations
against the catalog `(x, y, radius)` triples. All 352 chained samples on 88
active frames agree at source key + 1 (maximum error < 0.000023). None of
the 64 comparisons to an adjacent active pose agrees within 0.001.
Jab 1 and both openers instead agree without shifting. This tests pose
identity without assuming a slot is an engine hitbox ID.

## Dance input windows

`SwordDanceMontage` schedules a fresh B edge from the **preceding public
observation**, not the active hitbox interval. On an advancing tick the
[script runs before input](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L894-L899).
The opener advances immediately to raw 1. All continuations enter at raw 0,
so their public +1 cancels the one-tick lead. Bounds are inclusive.

| Current ground/air motion | Raw gate | Request on public frame |
| --- | --- | --- |
| 349/358 | 8–26 | 7–25 |
| 350/359 | 16–31 | 16–31 |
| 351/360 | 16–32 | 16–32 |
| 352/361 | 17–37 | 17–37 |
| 353/362 | 15–36 | 15–36 |
| 354/363 Marth | 18–34 | 18–34 |
| 354/363 Roy | 22–34 | 22–34 |

With the [input callback][dance] running, pressing A or B before the
gate opens sets `cmd_vars[1]`. A later edge cannot rescue that segment.
Successful transitions clear both the gate and this latch. Queue directions
through `add_segment()`; let the montage release inputs during hitlag and
check the selected motion. Landing can carry the clock and gate across
the air/ground pair. Do not restart the window on the new motion ID.

[#73](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/73) and
[verification PR #72](https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/72)
cover both grounded boundaries, adjacent failures, retries and selected
air and contact routes. These offline inputs do not measure live delivery latency.

## Grabs and follow-up jabs

The [common grab callback][catch] starts standing and running grab at
zero, rate one, without a further advance. In [common jab code][jab],
compare first jab (lines 114–129, immediate advance) to normal second
and third jabs (185–209, 259–274, no extra advance). The [timer path](timing-conflicts.md#native-timer-branch-check)
and NTSC-U 1.02 DAT commands agree with each **source** window below;
the extractor applies no offset. `actiondata.csv` already shifts the raw
post-frame counter. Add one to recorded active keys and public pose keys.
Treat the [first inactive row](#limits-of-the-first-row-and-iasa) separately.

| Internal fighter:action | Source | Public | Independent clock evidence |
| --- | --- | --- | --- |
| Marth `18:212,214` | 6–7, 9–10 | 7–8, 10–11 | `test_game_2.slp` P3 raw zero at 140 and 2808; [old capture][capture] lines 1871 and 1904 already shifted |
| DK `3:212,214` | 7–8, 9–10 | 8–9, 10–11 | P2 raw zero at 1110 and 904; interrupted standing attempt starts at 2980 |
| Fox `1:45`, Falco `22:45` | 2–3 | 3–4 | Old capture lines 2748 and 6734 begin at zero, old IDs 10 and 9 |
| Falcon `2:45` | 4–6 | 5–7 | Old ID 7, line 4523 starts at zero |
| Falcon `2:46` | 5–8, 9–11 | 6–9, 10–12 | Line 4543 starts at zero. Creates at 5, replaces at 9 and clears at 12 |

Falcon's third jab ends at CSV key 11 (public 12). The script clears at
time 12 (public 13); no CSV sample exists there. Match Gentleman labels to
**source** windows. Do not infer a general origin from `70691aa`: only some
actions were normalized then. Marth used ID 23 and DK has no capture in that CSV.

Marth enters 213/215 on replay frames 147/2818 and DK on 1118/914.
[Both carry the grab clock through pull](../hitbox-phases.md#grab-to-pull)
and start a fresh clock in 216. Neither a transition nor subsequent
throw damage directly shows enabled grab capsules. Preserve the historically
edited DK running-grab CSV geometry separately from the catalog.

### Common entry across the roster

The [motion change][motion] sets the counter to start minus speed
(1217–1222), initializes the timer and advances animation (1285–1295),
then selects the command path (1338–1345). Normal jabs 2/3 and grabs
enter at 0, speed 1. Only the first jab takes the additional advance here.
Pikachu/Pichu's rapid branch and Marth's alternative to jab 3 are outside
these normal entries. The [grab callers][catch] use the same entry for
standing and running grabs.

The following 59 additions extend the earlier 41 projections. For each,
the paired audit at `4c040a3` shows zero extractor adjustment, no animation
timer, loop or frame guard, and identical active keys in the local script,
catalog and CSV. Console already adds one. Project the 1,954 recorded
rows, 154 phases and 387 poses once. The boundary test in
`test_hitbox_phases.py` lists inclusive public windows by internal ID.

| Action | Additional internal fighter IDs |
| --- | --- |
| 45 | 0, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14, 15, 17, 20 |
| 46 | 0, 6, 8, 17, 20 |
| 212 and 214 | 0, 1, 2, 4, 5, 7, 8, 10, 11, 12, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26 |

The [old capture][capture] has raw-zero Falcon and Falco grabs (old
IDs 7 and 9, lines 6119/6149 and 7376/7406); Fox's active keys there
are already 7–8 and 12–13. Popo and Nana share the common entry.
[`a69a5b7`][nana] copied all 2,518 Popo rows and 111 flags to Nana
with matching values after the ID column. Their matching public keys
check package consistency; they supply no independent follower trace.
The [six tether grabs](#grounded-tether-recordings) have no catalog
projection. Their normal jabs are separate.

### Grounded tether recordings

For both Links and Samus, project the **CSV only**. Keep key 1 for
all three running grabs and Samus's standing grab; otherwise add one. All six
recordings mark article creation at raw 7. At the historical keys, all
56 active rows (77 enabled slots) match the corresponding DAT script's
enabled count and radius multiset. Shifting by either adjacent tick fails
for every pair. Slot index is not engine ID. The [public windows](../hitbox-phases.md#grounded-tether-grabs)
keep every recorded sample, even when article state changes the live end.

| Internal ID | Raw launch 212 / 214 | Script clear 212 / 214 | Last CSV key 212 / 214 |
| --- | --- | --- | --- |
| Link 6 | 10 / 11 | 18 / 18 | 84 / 94 |
| Young Link 20 | 10 / 13 | 18 / 21 | 84 / 94 |
| Samus 13 | 17 / 17 | 41 / 33 | 93 / 73 |

Young Link's running script replaces two volumes with one at 15,
not Link's 12. Neither script clear supplies a missing observation.
None of the 522 rows marks IASA. The last parsed sample is a fallback.

Compare [the earlier recorder](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0),
[Samus](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/9353d7cb62d830728891f7f8e293c7669cc09a83),
[the ID remap](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/41a9a7096ff396a90e399907c3667090ddf6231c)
and [both Links](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/c981b48022796b058cb1ca495f057aa20f33c7f6).
[A later edit](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9)
zeroed standing third-slot X at raw 10–12 for both Links. Preserve these
six cells. Timing alignment does not repair [geometry](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/63).

### Already adjusted captures

Peach jab 2 and both grabs for Peach and Zelda have extractor offset `+1`.
Keep all five packaged windows. Only the four grabs require overriding
the historical `False` counter flags. [Peach's earlier rows][peach]
(old ID 4) marked both grabs `True` with activity 6–7. [The next capture][recapture]
has `False` and 7–8. Old ID 15's `True` rows moved to Sheik 66 when
[Zelda was separated][split]; Zelda's grabs show `False` and 12–13.
The historical [reader][reader] adjusted known counters before the
[recorder][rerecord] tested for zero. A normalized capture can thus
produce a false flag. The older ID 15 rows cannot prove Zelda's raw origin.

The NTSC-U 1.02 collision passes reported in [#72][verification] start
standing grab at tick 151 and running grab at 199, both at raw zero.
Peach IDs 0/1 are active at raw 6–7 (public 7–8) on both paths.
Zelda IDs 0/1 standing and 0/1/2 running are active at raw 11–12
(public 12–13). These are path-specific grab observations. See the
[pull callback](../hitbox-phases.md#grab-to-pull) for continuation limits.

## Grounded side-B activation

Captain Falcon's Raptor Boost (`2:350`) and Ganondorf's Gerudo Dragon
(`25:350`) use **public 4–8** for the activated hit. Count from detection.
The three zero-damage search volumes belong to a separate action.

- The [dispatch table][dispatch] selects `ftCa_SpecialS_Enter` for both
  fighters. [Falcon][falcon] and [Ganondorf][ganon] each use 349 for
  grounded startup and 350 for activation. [Startup][detect] advances
  animation again and registers `ftCa_SpecialS_OnDetect`. On detection,
  `onDetectGround` changes motion at start 0, speed 1, with `Ft_MF_UpdateCmd`.
  The [motion change][motion] invokes the [command update][update] without
  the extra startup advance. Console has no historical flag for either 350.
- Each fighter's NTSC-U 1.02 DAT action 304 creates ID 0 on bone 25 at
  command time 3 and clears it at 8. Damage is 7% and 17%, respectively.
  Ganondorf's additional waits at 5 and 17 leave those bounds intact.
  The extractor applies zero offset. [Falcon's capture][falcon-csv] and
  [Ganondorf's capture][ganon-csv] each added 24 CSV rows without an
  `actiondata.csv` entry. All ten active XY/radius triples match their
  catalog samples at keys 3–7 within 0.000004 after mirroring Ganondorf's
  CSV X for comparison. Each adjacent active pose differs by more than
  0.83 in at least one component. Keep both sources unchanged.
- In the local Falcon collision trace for [#72][verification] (`boost2.jsonl`, SHA-256
  `6062585c91a10d8158f0fd6971d5f1a14bfd592931a891c9a0c793530247b01b`),
  tick 256 checks 349 at raw 34, detects the target and starts 350 at raw
  zero before the late sample. Tick 257 checks raw 1. Tick 259 accepts
  ID 0 at raw 3 for 7%; hitlag repeats 3 through tick 263. Raw 7 is
  active at tick 267 and raw 8 is empty at 268. Ganondorf's mapping rests
  on the shared callback and his own script and captures. A live Ganondorf
  collision remains unverified.

Add one to each 350 post-frame counter and phase key. CSV samples span
public **1, 3–25**. The initial X displacement matches startup 349 key 25
within 0.000001 for both fighters (2.7373753 and 2.555006 respectively),
not the short subsequent movement. The initial row records the transfer
tick, not raw 1. Neither script nor CSV specifies IASA;
25 is the last-sample fallback. Preserve 349 and 351, including the
different CSV and catalog search bounds. Aerial activation 352 has neither
CSV rows nor catalog phases. Leave its counter alone.

## Hand Slap and Luigi's taunt

Console already adds one for `3:384` and `17:264`. Both packaged sources
keep raw keys. The extractor applies no adjustment. Project the keys
once and leave controller input, source samples and combat data intact.

| Action | DAT | Source active | Public active | Public inactive neighbors | Parsed CSV |
| --- | --- | --- | --- | --- | --- |
| DK Hand Slap loop | 334 | 5–6, 16–17 | 6–7, 17–18 | 5, 8, 16, 19 | 2–27 |
| Luigi taunt | 239 | 45 | 46 | 45, 47 | 2–70 |

[DK's startup][slap] advances 383 immediately. Both the first and repeated
384 enter at zero, rate 1, without that advance. The script waits until
5, creates four 11-damage grounded-only hitboxes, clears after two ticks,
waits nine more and repeats the two-tick pulse. In the [#72][verification]
whiff, startup exposed 1–13, then each loop exposed 0–26 (ticks 164–190
and 191–217). All 54 collision passes agreed with those windows. The
first loop's active frames are 19–20 and 30–31 **from startup**.
End 385 started at zero. Neither adjacent action has fighter slots;
this correction does not establish the origin of the inactive 385 recording.

[Floor placement][floor] moves the centers before collision. At the
observed position, relative X was about −11.8, 0.2, 12.2 and 0, Y about 2.
The catalog's bone-0 centers are all zero. The [historical cleanup][zero-x]
replaced the corrupt third CSV X with zero, not with a measured location.
The aggregate `ATTACKING` interval spans the inactive gap. Check individual
slots; neither timing nor the sphere estimate verifies reach or contact.

[Luigi's common taunt][taunt] enters at zero, rate 1, without an extra
advance. Both facings select 264: DAT 240 for 265 has no animation.
Absolute waits in DAT 239 create ID 0 (bone 51, damage 1) at 45 and clear
at 46. The pose matches CSV XY and radius within 0.000001 at source 45.
This is entry, script and recording evidence, not a live Luigi capture.

The [DK][dk-record] and [Luigi][luigi-record] recordings each introduced
the origin flag and CSV rows together. Their recorder could collide at
key 1 as described below. Neither script nor CSV has an IASA flag;
27 and 70 are last-sample fallbacks.

## Running grabs with animation-driven movement

Six more running grabs (`214`) can be checked without assuming a
friction rate. The [first three recordings](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/6822fcb751087de4b59aef2dfb2a2ec6a41e9d2a)
for 0, 17 and 21 and [the other three](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/c981b48022796b058cb1ca495f057aa20f33c7f6)
for 4, 8 and 23 retain all 234 original horizontal deltas.

On Final Destination, hold forward from standing for six frames, then
press Z with forward for one frame and release both. The two fighters
face inward and never touch. The last dash frame is raw 6. Measure
displacement from that frame, multiplying each X difference by facing:

| Fighter | Raw 0 / CSV 1 | Raw 1 (missing) | Raw 2 |
| --- | ---: | ---: | ---: |
| Mario 0 | 0 | 0.859840 | 0.847038 |
| Kirby 4 | 0 | 0.994095 | 1.004200 |
| Ness 8 | 0 | 0.360947 | 0.339127 |
| Luigi 17 | 0 | 0.977093 | 0.962540 |
| Dr. Mario 21 | 0 | 0.860653 | 0.849266 |
| Pichu 23 | 0 | 0.524216 | 0.624905 |

Both facings match CSV keys 1–39 at raw 0 and 2–39 within 0.000002.
No row comes within 0.01 of that fighter's raw-1 displacement. Keep
key 1 at public 1 and map 2–39 to 3–40. These are whiffs, not pull or
collision tests. Peach and Zelda already have consecutive opening rows.
No standing-grab decision follows from a running grab.

## Limits of the first row and IASA

The [old recorder][recorder] promoted zero but
tested the new row's flag rather than the remembered origin on later frames.
Raw 0 and 1 collided at key 1; the recorder kept the **first** row.
The previous blanket +1 projection at `3e73812` misplaced that row.
For **71 of those 118** pairs, retain key 1 and shift only subsequent
rows. Public 2 is absent. The following evidence uses current fighter IDs:

- **45 recorder-backed pairs.** [Initial capture][recorder], [Sheik][sheik-code]
  and [Samus][samus-code] added zero-based flags and samples together
  in first-observation order. These cover grabs 212/214 for 1, 2, 7, 12,
  13, 15, 18, 22; jab 45 for the same set except 12; Falcon 46; rapid
  loops 48 for 1, 2, 7, 22; Samus 357 and all 16 Marth dance continuations.
- **Ten more running grabs.** For 5, 6, 10, 11, 16, 20, 24, 25 and 26 the
  first X drop is twice friction and the next is one friction step
  (tolerance 0.000002). This pattern also holds on six earlier grabs.
  Marth's replay at 2808–2810 has deltas 1.71750, 1.65750, 1.59750;
  the CSV keeps the first and third. Nana copies Popo. Yoshi's captured
  0, 0.9608, 0.9837 matches the recorded 0, 0.98374 with raw 1 omitted.
- **DK running grab.** In `test_game_2.slp`, Marth's X displacement
  follows 0.06 friction plus a −0.3 [ground nudge](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftcommon.c#L746-L773)
  from frame 903 through 913. The nudge magnitude comes from the replay,
  not a DAT read. Remove the opposite push from left-facing DK before
  comparing [self-motion](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L2313-L2349).
  Frames 904–906 yield 0, 0.59643745, 0.59623909. Raw 0 followed by
  2–9 matches keys 1–9 within 0.000002. No row matches raw 1.
- **Three transitions.** Both [grounded activations](#grounded-side-b-activation)
  retain startup movement. Kirby's [rapid loop](../hitbox-phases.md#rapid-jab-loops)
  enters inactive at raw 0 with both slots enabled at raw 1; the CSV
  retains the inactive row.
- **Six grounded Roy follow-ups.** [Displacement](#grounded-movement-at-entry)
  distinguishes raw 0 from raw 1 on each third and fourth move.
- **Six more running grabs.** [Mirrored movement](#running-grabs-with-animation-driven-movement)
  distinguishes the stationary entry from the missing second sample.

The other **47** retain the previous first parsed key 2 provisionally.
No raw-1 ownership is established. In particular, identical inactive
samples for Hand Slap and Luigi's taunt cannot disambiguate the collision.
Some later flags predate their rows; the [later recorder][later-code]
also depends on fields absent from its checked-in game state. Do not
infer the capture process from a `True` flag or a matching clone.

For Marth 352 the historical horizontal
deltas start `0, 0.365349, 0.912338`; the packaged rows start
`0, 0.912338, 1.183769`. No key shift can recover the missing displacement.
The translated IASA flag is also not proof of interruptibility: Marth jab 2
reports 22, not the [script-derived 27](timing-conflicts.md). Commits
`82bbee5` and `a560b97` edited historical interrupt flags. Neither duration
nor exact movement, hit confirmation or cancel timing follows from the
active-pose comparison. See also [Thunder and Fox's launch](../hitbox-phases.md#recorder-collisions).

[sheik-code]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/5ac03ac1384d45bcde2b8ca977585be28a2defdc/melee/framedata.py#L430-L559
[samus-code]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/9353d7cb62d830728891f7f8e293c7669cc09a83/melee/framedata.py#L501-L630
[later-code]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/c981b48022796b058cb1ca495f057aa20f33c7f6/melee/framedata.py#L702-L751

## Link

Grounded Spin Attack `6:356` creates IDs 0–3 at script time 8, recreates only
IDs 0–2 at 14, and clears all at 42. The disc, catalog and CSV active windows
agree; ID3 retains the continuous source phase 8–41. The [ground entry][link]
advances animation immediately, `zeroindex` is `False`, and the generator
does not offset the key. Do not apply Roy's chained-state offset here.
[The collision traces in #72](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/92b9f2d8fe6e15558ee417dec4c195303c536948/docs/sweetspot-roster-audit/collision-witnesses.md)
confirm the transition at 14, not 15 or 16, and a persistent ID 3.

## Reproduce

Read `ActionTimeline.hitbox_events` from the pinned `DiscFrameData.action_for_state`
for the stated raw IDs. Compare `record.frame(key)` and `posed_frame` to each
stored combat and geometry sample at its original key. Compare active CSV
slots and catalog phases as sets of active keys, never by assigning slot IDs.
The offline phase regression then verifies the public keys and round-trips
each Marth and Roy phase to the unchanged source samples without an ISO.

[#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61) remains open
for full public timing agreement. Source equality and `zeroindex` alone
cannot establish an offset.

### Roster triage

Across the 790 catalog actions, 134 are marked zero-indexed by `actiondata.csv`,
643 are marked otherwise, and 13 have no entry. Of those groups, respectively
115, 622 and 11 have identical CSV/catalog active-key sets. Agreement is useful
for prioritizing evidence, but both resources can have the same raw origin.
Independently audit identity mappings and already-offset sources before
changing additional cases. Of 1,592 historical CSV pairs, 21 lack a Console
origin entry. Yoshi GuardHold `14:342` has only an all-inactive frame `-1` and no DAT
animation. Raw output preserves that sentinel; structured timing emits no
interval and retains `-1` as the unknown action length.

[dance]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMars/ftMs_SpecialS.c
[catch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Catch.c#L17-L113
[motion]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L1217-L1345
[nana]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/a69a5b7496a31e10e6d4b8856f256a3590354bbf
[peach]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0/melee/actiondata.csv#L655-L656
[recapture]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/5ac03ac1384d45bcde2b8ca977585be28a2defdc/melee/actiondata.csv#L777-L778
[split]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/df9c510eba5fef99f11edbd6452044634316cb16/melee/actiondata.csv#L979-L980
[reader]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/df9c510eba5fef99f11edbd6452044634316cb16/melee/gamestate.py#L185
[rerecord]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/df9c510eba5fef99f11edbd6452044634316cb16/melee/framedata.py#L430-L448
[verification]: https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/72
[slap]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftDonkey/ftDk_SpecialLw.c#L26-L145
[floor]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftDonkey/ftDk_Init.c#L656-L681
[taunt]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_AppealS.c#L53-L105
[zero-x]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9
[dk-record]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/e3f0d32c4e6068a4451e2a60014a88f5fe98527c
[luigi-record]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/756f3aadd0d41e448b9ad7bfcdf34def748dc508
[dispatch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftdata.c#L324-L350
[falcon]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCaptain/ftCa_Init.c#L109-L130
[ganon]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGanon/ftGn_Init.c#L109-L130
[detect]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCaptain/ftCa_SpecialS.c#L61-L210
[update]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1393-L1424
[falcon-csv]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/67f4e50fcc124439fe58fce0c2b88fe1992c32f2/melee/framedata.csv#L2718-L2741
[ganon-csv]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/4c7620a5a0f28ecdefd559536e1821071e115eeb/melee/framedata.csv#L23038-L23061
[jab]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Attack1.c#L114-L274
[capture]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/70691aaf9f72db9ed59ddb29358b9af0adaa05d5/melee/framedata.csv#L660
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0/melee/framedata.py#L354
[roy]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftEmblem/ftFe_Init.c
[link]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftLink/ftLk_SpecialHi.c
