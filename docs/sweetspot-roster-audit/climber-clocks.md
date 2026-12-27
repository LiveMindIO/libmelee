# Ice Climbers: Ice Shot and Squall Hammer

**Keep the existing keys.** Fresh entry supports `raw = action_frame = script key`
for Popo `10:341–346` and Nana `11:341–342`. Seven have positive prediction
checks. Popo `10:343` lacks movement at every pulse. Nana `11:343–346`
have package checks only; [recruited Nana](#recruited-squall-recordings)
uses `11:359/360` and starts at 1 alongside Popo.

## Native startup

Paths below are relative to [doldecomp `d15c9cffe`, `src/melee/ft/`][ft].
`chara/ftPopo/ftPp_Init.c:21–87` and `chara/ftNana/ftNn_Init.c:26–92`
list motions 341–346 in DAT order 295–300. Entry depends on dispatch:

- **Ice Shot:** `ftdata.c:479–480,515–516` assigns both fighters
  [the same callbacks][ice] (33–69). Ground starts 341; air starts 342.
  A repeated aerial use skips the initial lift, lowers the ice spawn and
  restarts the animation. Losing ground or landing exits the move (99–141).
  The accessory callback (153–189) manages the ice object separately.
- **Squall Hammer:** `ftdata.c:335–336,443–444` assigns [ground and air
  side-B][squall] to Popo. [Recruitment][partner] (44–110) checks follower
  presence, the hidden status nibble and squared distance against the
  truncated scaled threshold. Failure selects solo 343/345; success starts
  Nana in 359/360 and Popo in 344/346 (ground/air). Popo can exit early if
  Nana leaves those states (`ftPp_SpecialS.c:242–250,285–301`).
- All these fresh entries request start 0, speed 1, then call
  `ftAnim_8006EBA4` once (`ftPp_SpecialS.c:121–201`, `ftNn_SpecialS.c:132–156`).
  The first animation evaluation samples 0; the extra call reaches 1.
  `fighter.c:1217–1295,1338–1345`, `ftanim.c:370–425,552–570` and
  [`aobj.c:91–135`][aobj] establish the counter independently of CSV flags.

## Script and recording

Used the [disc and paired reports](public-frame-verification.md#reproduce)
at `813b60f`. All 12 disc records match the paired report. No extractor
offset, loop, animation timer or frame guard applies. Starting at raw 0
with timer −1 after entry subtraction, replay relative waits by addition,
absolute waits as `operand − raw`. Dispatch while nonpositive; otherwise
advance raw and decrement the timer (`ftaction.c:1321–1351`,
`../lb/lbcommand.c:19–31`). The first absolute wait absorbs the initial −1.

| Motion | Fighter slots, inclusive keys | CSV keys | Active CSV slots |
| --- | --- | --- | --- |
| 341 | 15–20 | 1–59 | 1 at 15–20 |
| 342 | 15–20 | 1–50 | 1 at 15–20 |
| 343 | 12, 14, 17, 20, 23, 27, 31, 35, 41, 47, 55 | **79–89** | none |
| 344 | 10, 14, 18, 23, 28, **34, 41**, 52 | 1–69 | 1 and 2 at each pulse |
| 345 | same as 343 | 1–78 | 1 and 2 at each pulse |
| 346 | 10, 14, 18, 23, 28, **35, 42**, 52 | 1–69 | 1 and 2 at each pulse |

Ice Shot waits for 7, 15, 17 and 21. The projectile marker at 7 sets
`first_hitbox_frame`; fighter ID 0 creates at 15 (DAT offset 13720, damage
9) and clears at 21 (13760). Squall creates IDs 0 and 1 together, alternating
2 damage (13848/13868) with 4 (13792/13812). A relative wait of 1 precedes
each clear and another precedes return. Solo returns at 14; the absolute
wait for 14 is already due. The second pulse fires immediately. Extra
clears at 72/72/61/58 for 343–346 leave the slots empty.

Popo's 336 rows retain the fields from [`c981b48`][capture]. The recorder
stores positive counters directly (`melee/framedata.py:702–722,748–751`).
Lines 45509–45520 of that CSV place `345:78` directly before `343:79–89`,
consistent with a late landing. Row order alone cannot establish the route.
[`a69a5b7`][copy] copied all 336 to Nana. The [extractor][extractor] can
also fall back to Popo when Nana lacks an animation.

## Carry and follower limits

Popo's B presses can change lift without restarting the pulses. Takeoff
and landing carry `cur_anim_frame` between 343↔345 or 344↔346
(`ftPp_SpecialS.c:369–508,526–685`, `chara/ftCommon/inlines.h:82–90`).
`0x0C4C528A` and `ftPp_MF_SpecialS_Coll` preserve slots and seek past
destination hit commands (`forward.h:177,206`, `chara/ftPopo/forward.h:41–42`,
`chara/ftCommon/forward.h:9–12`, `fighter.c:950–957,1338–1345`,
`ftaction.c:1393–1424`). Animation runs before physics and map collision
(`fighter.c:894–899,1681–1692,2163–2164,2480–2481`).
At 34 a switch from 344 can carry an enabled pair into 346, whose fresh
script waits until 35. A reverse switch can skip 344's create. Check live
slot history before predicting across switches, especially at 34–35 and 41–42.

Nana's side-B dispatch entries are null; `chara/ftCommon/ftCo_SpecialS.c:26–31`
and `ftCo_SpecialAir.c:32–40` reject them. In 359/360 her animation callbacks
copy Popo's counter while paired and collision changes preserve it
(`ftNn_SpecialS.c:168–201,258–369`). Neither dataset covers these motions.
Do not substitute 343–346.

## Recruited Squall recordings

Four offline NTSC 1.02 Final Destination matches against idle Fox give ten
whiffs, five per port. The ground control starts at Slippi frame 60, the
jump route at 220 and the repeated-B route at 390. Separate transfer trials
start at 60 and 260. Each pair advances through 69 consecutive POST packets
with `native counter = raw POST = public frame` for **both** fighters.

On entry the previous POST has both climbers standing (14) or jumping (25).
Popo's PRE still reports that motion. Nana's PRE already reports 359 or
360. Both POSTs show key 1 on Popo's processed B edge. Nana's processed
B arrives on key 7, six frames later. Her physical button field mirrors
the pad and cannot establish when her follower input arrived.

| Route | Airborne keys, inclusive | Sixth and seventh pulses |
| --- | --- | --- |
| Ground, either port | none | 34, 41 |
| Jump, either port | 1–43 | 35, 42 |
| Repeated B, P1 / P2 | 8–69 / 31–62 | 35, 42 |
| Transfer at 60, P1 | 32–45 | 35, 42 |
| Transfer at 60, P2 | 34–47 | **34–35**, 42 |
| Transfer at 260, P1 | 39–52 | 34, 42 |
| Transfer at 260, P2 | 41–54 | 34, **41–42** |

Both fighters have IDs 0 and 1 together at the other six pulses: 10, 14,
18, 23, 28 and 52. Both damage fields on each ID alternate 2/4 for Popo
and 4/2 for Nana, beginning with 2 and 4 respectively. The two bold ranges
each count once. At Slippi 93→94 and 300→301 the same two airborne IDs
on each fighter change state 2→3 with damage unchanged, then clear.
Taking off two keys earlier leaves both IDs empty at 34 or 41 and shows
state 2 at 35 or 42. Port and input timing vary together in these controls.
The airborne motion and counter alone cannot distinguish these histories.
These are per-frame snapshots; they do not resolve intermediate callbacks,
collision acceptance, actual damage, hitlag, interrupted recruitment or
landing exactly on a disputed pulse.

### Verification

The private archive contains the four completed runs, harness revisions
and offline verifier. The two `failed/squall-*` logs failed during summary
serialization **after** finalization and packet export. The archived verifier
replayed all four retained streams with the `459d8b8` wheel, checking
`players[port].nana` separately against follower PRE/POST. The original
replays stayed in temporary profiles. Ten opaque `0x10` packets per match
survive only as lengths and hashes; the original file and raw-stream hashes
cannot be recomputed from the projection.

The reducer pins `SHA256SUMS`, verifies the retained bytes, accounts for
omitted offsets and checks 17,757 PRE/POST pairs through the final bookend
and one terminal method-2 GAME_END. Declared raw lengths were 695730 and
663704 bytes for the transfer trials, 762172 and 731580 for the controls.
Native reads at `0x80390CFC` align to POST at scene tick minus 124;
the separate follower object supplies Nana's counter and four slot states.
Only numeric samples enter the fixture. From the libmelee root:

```sh
python -B scripts/reduce_squall.py "$SQUALL_ARCHIVE" | cmp - test_artifacts/squall_clocks.jsonl
python -B -m unittest test_squall_clocks test_climber_clocks
```

The tests need only the checked-in fixture. They compare all 1,380 fighter
samples with current Console counter handling and check slot IDs, states,
damage fields and empty intervals independently of the catalog.

## Offline checks

`python -B -m unittest test_climber_clocks` checks 156 phases, 176 poses and
672 CSV rows. Synthetic Console packets cover the eight supported starts,
nested Nana 359/360, repeated counters and carried time. The follower packets
test parsing only. Comparing active CSV `(size,x,y)` to poses by radius gives
maximum component errors below 0.0002 for Popo Ice Shot, 0.011 for Nana
Ice Shot and 0.000004 for Squall. Adjacent Ice Shot poses differ by over 2.89.

With a left-facing, grounded synthetic attacker, one-step `in_range` checks selected and
unfiltered keys for `10:341,342,344,345,346` and `11:341,342`, plus package-only
`11:344–346`. Both 343 records return 0 for every selected pulse because
movement is missing. These checks establish lookup behavior only. Live
contact, article timing and accepted partner damage remain open.

[ft]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[ice]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPopo/ftPp_SpecialN.c
[squall]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftPopo/ftPp_SpecialS.c
[partner]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftNana/ftNn_SpecialS.c
[aobj]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L91-L135
[capture]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/c981b48022796b058cb1ca495f057aa20f33c7f6
[copy]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/a69a5b7496a31e10e6d4b8856f256a3590354bbf
[extractor]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef/melee/disc_framedata.py#L457-L470
