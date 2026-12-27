# Fresh normal attacks and grabs

For [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61),
the [fixture](../../test_artifacts/normal_windows.csv) gives the DAT action
index, first observable raw counter, generator adjustment and **inclusive
public fighter-slot intervals** for 581 recorded fighter/action pairs.
It covers 824 intervals, 4,237 active keys, 2,558 phases, 11,137 poses
and 24,624 historical rows. These are uninterrupted, unit-rate entry
paths, not 581 live captures. [Four new runs](#collision-witnesses)
test specific entries and the difference between activity and pose timing.

## Which clock?

Start the native script at raw zero. At unit rate, initial dispatch
subtracts one before any command executes. Add relative waits to the
timer; replace it with `operand - raw` for absolute waits. Continue while
nonpositive. Only the slots left at the end of the invocation can survive
to collision evaluation. A damage edit does not create a missing slot.
See the [timer sources and expired-wait controls](timing-conflicts.md#native-timer-branch-check).

`Fighter_ChangeMotionState` can be followed by `ftAnim_8006EBA4` on the
same tick. That extra advance makes raw **1** the first observable
counter on these paths. Without it, the first counter is **0**.
Use `public = raw + 1 - first_raw` here, not as a general rule for
carried, frozen, wrapped or fractional counters.

| First raw | Generator adjustment | Pairs | Console adds | Active CSV and phase keys add |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 507 | 0 | 0 |
| 0 | 0 | 68 | 1 | 1 |
| 0 | +1 | 5 | 1 | 0 |
| 1 | −1 | 1 | 0 | 0 |

The 68 projections are 18 second jabs, six third jabs and 44 grabs.
Peach jab 2 and both grabs for Peach and Zelda are already adjusted in
the packaged sources. Samus forward air is the last row. Its historical
adjustment accounts for the first **relative** wait, not a zero start.
Preserve raw filters, source label signatures, damage and pose samples.
The [recorder](branch-frame-origins.md#limits-of-the-first-row-and-iasa)
kept the initial zero at key 1 in 37 of the 68 projections: eight jabs,
seven standing grabs and all 22 projected running grabs, including the
[six animation-driven cases](public-frame-verification.md#running-grab-recordings).
Those lack public 2. The [other 31](public-frame-verification.md#provisional-first-rows)
still lack public 1 provisionally. Do not fill either gap.

## Entry evidence

Paths below are relative to [the pinned native fighter sources](https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft).
`fighter.c:1217–1295,1338–1345` initializes the counter and command stream;
`ftanim.c:370–425,552–570` advances and dispatches. The fixture checks
the DAT index separately from the motion ID.

| Pairs | Entry | Native evidence |
| ---: | --- | --- |
| 27 | Jab 1, including Game & Watch `24:341` | `chara/ftCommon/ftCo_Attack1.c:114–129`, `chara/ftGameWatch/ftGw_Attack11.c:154–169` |
| 25 | Ordinary jab 2/3, no immediate advance | `chara/ftCommon/ftCo_Attack1.c:185–210,259–275`. Not Pikachu/Pichu rapid input or Marth's repeat. |
| 48 | Standing/running grab, no immediate advance | `chara/ftCommon/ftCo_Catch.c:24–114`. Exclude 6/13/20 tethers. [Pulls are continuations](../hitbox-phases.md#grab-to-pull), not fresh grabs. |
| 140 | Common dash and tilts | `chara/ftCommon/ftCo_Attack{Dash,Hi3,Lw3,S3}.c` lines 72, 47, 93, 88 respectively |
| 84 | Common uncharged smashes | `chara/ftCommon/ftCo_Attack{Hi4,Lw4,S4}.c` lines 99, 64, 201 |
| 134 | Common aerials and Game & Watch `24:347–349` | `chara/ftCommon/ftCo_AttackAir.c:130–138`, `chara/ftGameWatch/ftGw_AttackAir.c:350,424,494` |
| 54 | Prone attacks 187/195 | Buffered bounce and idle inputs converge at `chara/ftCommon/ftCo_DownAttack.c:36–52`. DK `test_game_2.slp` P2 enters 195 at game frame 2323, raw 1. |
| 53 | Ledge attacks 256/257, DAT 221/222 | `chara/ftCommon/ftCo_CliffAttack.c:30–69`. Quick below the damage threshold, slow at equality or above. |
| 16 | Additional character-specific entries | Restrictions below |

The last 16 all advance immediately:

- Kirby `4:351` starts on the ground (`chara/ftKirby/ftkirbyattackdash.c:24–42`).
  Do not restart the clock on ground loss or re-landing. Link and Young
  Link `6,20:341` **do** restart for the second slash (`ftattacks4combo.c:21–46`).
- Peach float aerials `9:344–348` call the common aerial entry
  (`chara/ftPeach/ftPe_FloatAttack.c:26–51`). Retain each repeated wait
  in down air: 12–13, 18–19, 24–25, 30–31. Game & Watch `24:345`
  assumes item pickup did not consume the input (`chara/ftGameWatch/ftGw_AttackLw3.c:143–154`).
- Uncharged forward smashes: Ness `8:341`, Peach `9:349–351` and
  Game & Watch `24:346`. See `chara/ftNess/ftNs_AttackS4.c:30–56`,
  `chara/ftPeach/ftPe_AttackS4.c:19–35` and `chara/ftGameWatch/ftGw_AttackS4.c:110–122`.
  Peach's weapons share 15–18, not damage or slot identities.
- Ness `8:342,345` require successful yo-yo creation with charge disabled.
  See `chara/ftNess/ftNs_AttackHi4.c:451–462,609–741` and
  `ftNs_AttackLw4.c:21–79`. The historical projectile marker at 2
  makes the summary start at 2. Fighter slots start at **12**, not 2.
  The helper does not model dynamic hitbox positioning, article failure
  or the separate charge and release states.

### Limits

- Test **slot** activity, not just first-to-last bounds. Kirby `4:195`
  has a one-frame middle window at 24 and an inactive 25. Mewtwo's
  repeated clears are idempotent. Samus `13:195` has a trailing wait
  beyond recorded coverage; do not require it to expire.
- Falcon `2:46`, Link `6:65` and Game & Watch `24:56` lack a recorded
  inactive neighbor after the final window. Link's script ends without
  a clear; sample only to the animation bound. Marth `18:256` and Roy
  `26:69` are absent, not inferred. Young Link `20:187`, Mario `21:50`
  and Ganondorf `25:50` lack Console metadata but advance immediately.
- Nana's historical rows were copied from Popo; the extractor can fall
  back to Popo animations. Nested Console checks do not establish
  independent follower script provenance or live damage. Falco `22:187`
  has 49 repeated keys and six changed rows. Keep last-row-wins parsing.
- Neither a static interval nor a recorded last key establishes IASA,
  movement, charge duration, invulnerability, or behavior after contact.
  Link/Young Link down air can change after a hit. Ledge physics can
  interrupt an attack. Landing rates, rapid jabs, tether articles and
  missing records require separate evidence.

## Collision witnesses

Same [read-only GALE01 revision 2 setup and probe definitions](collision-witnesses.md#reproduction-and-evidence),
including the Dolphin binary digest. These are callback observations, not
Slippi packets. Tick 150 was the controller origin. `N` releases all inputs.
Assume P1 faces right and P2 left for root-relative X and Z; facing was
not directly captured. The [entry fixture](../../test_artifacts/entry_passes.jsonl)
retains 159 collision passes and the [aerial fixture](../../test_artifacts/aerial_passes.jsonl)
retains 76. Neither contains game files.

| Run | P1 | P2 |
| --- | --- | --- |
| grab1 | Peach: 150 Z, 153 N, 194 right, 198 right+Z, 201 N | Zelda: same, left instead of right |
| jab1 | Peach: 150 A, 153 N, 157 A, 160 N | Zelda: neutral |
| boost2 | Falcon: 150 down, 157 N, 222 right+B, 225 N | Zelda: 150 down, 157 N, 190 left, 210 N |
| air1 | Yoshi: 150 X, 159 A, 162 N | Samus: 150 X, 159 C-left, 162 N |

Both fighters entered 212 at tick 151 and 214 at 199, raw 0. Peach's
grabs were active at raw 6–7/public 7–8; Zelda's at 11–12/12–13.
Peach's jabs entered at ticks 151 and 160, raw 1 and 0. Both created at
raw 2 and cleared at 4: public 2–3 and 3–4. All 34 active grab and jab
slot positions agreed with the catalog within 0.0001 per axis.

### Grounded detection is not damage

At tick 256 Falcon's collision pass still saw **349, raw 34**. Three
detectors intersected. `ftCa_SpecialS_OnDetect` (`0x800E350C`) changed
motion to 350, then `0x8007349C` updated commands. Absolute wait 3
replaced timer −1. The late callback saw **350, raw 0** with no active
slot. The first collision pass in 350 was raw 1 on tick 257.

ID 0 was active at raw 3–7, **public 4–8**. At tick 259 it intersected
hurt slot 0, hit processing returned 1 and Zelda took 7. Hitlag repeated
raw 3 through tick 263. Tick 268 was inactive at raw 8. All 700 capsule
tests were unforced: 699 for startup, one for 350. The reducer omits
696 negative startup results, not successful or forced tests.

Ganondorf's 350 shares the [ground detection path](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCaptain/ftCa_SpecialS.c#L133-L210)
and DAT index 304. It creates at 3, waits until 5 and clears at 8;
base damage is 17. No live Ganondorf run is implied. Both use `+1`
for Console and active keys. Both retain inactive CSV key 1 at public 1;
public 2 is absent. Do not shift 349/351 or infer a packaged
352. The shared numbers are not global: Peach 350 is a forward smash.

### Aerial clocks and the Samus pose discrepancy

Both attacks dispatched at raw 0, advanced immediately and reached
collision at raw 1 on tick 160. Yoshi `14:65` used absolute 3, relative
4 and absolute 34. All three IDs had base 14 at 3–6 and 10 at 7–33.
All 93 positions matched the catalog within 0.0001 per axis.

Samus `13:66` used **relative 5** with timer −1, leaving 4. Both IDs
were active at **4–5, 11–12, 18–19, 25–26 and 30–31**. All 20 live
XY pairs match the historical CSV within 0.0001. All 20 stored poses
differ by more than 0.01 in at least one axis (maximum 3.78235).
The [generator](../../scripts/build-hitbox-catalog.py) samples local
animation time `N` but stores this move at `N - 1`. At every second
active frame of a pulse, both live positions match the preceding stored
pose within 0.0001. There is no preceding stored pose at pulse start.
This is a [geometry limitation](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/63),
not a reason to shift activity, move the second pose backwards, or
resample the immutable catalog. Do not claim exact selected-phase range.

## Reproduce

Run `python -m unittest test_hitbox_phases test_collision_witnesses`
without a disc or emulator. To regenerate the interval fixture with the
[pinned extractor and disc](public-frame-verification.md#reproduce):

```sh
PYTHONPATH="$EXTRACTOR" python scripts/audit-disc-frame-origins.py \
  "$ISO" melee/framedata.csv --normal-windows | cmp - test_artifacts/normal_windows.csv
```

The generator follows executed commands **in order**, not sorted DAT
offsets, extractor timestamps or active snapshots. It checks exact
`(public key, slot, damage)` equality against the projected catalog before
writing the intervals. Offline tests then compare Console, structured
queries, phase samples and next-key predictions. The fixture SHA-256 is
`7fdc55900a909d9d73d8c2d21feeec121c39142414973502a37d2889653bff64`.

With the original private traces:

```sh
python scripts/extract-collision-witnesses.py --entries "$TRACE_DIR/detection" | cmp - test_artifacts/entry_passes.jsonl
python scripts/extract-collision-witnesses.py --aerial "$TRACE_DIR/aerial" | cmp - test_artifacts/aerial_passes.jsonl
```

| JSONL | SHA-256 |
| --- | --- |
| grab1 | `e7ae7eaefaa6ce6d4b9f17ca140ec599f6df04fbc678718ba54bfcdb74f9ea64` |
| jab1 | `7d127b943943167faa9bde3f214c4ca7b1b12904ed4bf801c38b4320b7a9af7c` |
| boost2 | `6062585c91a10d8158f0fd6971d5f1a14bfd592931a891c9a0c793530247b01b` |
| air1 | `eef2195e876529c793473c901438b3475501c8be28d9fc9b4762010c7fdbeceb` |
| entry_passes | `8e86985f54620e7b1cf800a2432a5b00060e417b24b2a5c44e7bcdcca0e79d53` |
| aerial_passes | `32828d335be7286a9d8db737527f512b9612aa8f6be7277c414f239f27027515` |
