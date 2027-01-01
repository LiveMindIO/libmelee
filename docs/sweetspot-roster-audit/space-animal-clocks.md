# Fox and Falco: up special and Reflector startup

**Keep all eight Console origins.** Fox's two holds and
both fighters' four Reflector starts also have correct packaged keys.
**Both 356 launches use separate pose and CSV mappings.** Fox's recording
skips public 2. Falco's recording is complete, but his flight ends before
the static animation does. The [offline suite][test] checks these limits.

| Fighter:motion | DAT / length | Fresh raw | Uninterrupted public activity | Current catalog | Active CSV / last row |
| --- | --- | ---: | --- | --- | --- |
| Fox `1:353,354` | 307,308 / 43 | 1 | even 20–32 | even 20–32 | even 20–32 / 42 |
| Fox `1:356` | 309 / 30 | 0 | 1–30 | 2–30 | 1, 3–30 / 30 |
| Falco `22:356` | 309 / 30 | 0 | 1–22 | 2–30 | 1–22 / 22 |
| Fox `1:360,365` | 313,317 / 4 | 1 | 1 | 1 | 1 / 3 |
| Falco `22:360,365` | 313,317 / 4 | 1 | 1 | 1 | 1 / 3 |

All bounds are inclusive. Each create enables hitbox ID 0 against ground
and air. CSV slot 1 is the only recorded active slot. No script IASA,
recorded IASA or projectile marker occurs here. For attacks,
`FrameData.iasa()` falls back to the last CSV row (`melee/framedata.py:697–718`).

## Entry and switch clocks

Paths below are relative to [doldecomp `d15c9cffe`, `src/melee/ft`][native].
`ftdata.c:362–419,542–599`, `chara/ftFox/ftFx_Init.c:159–300` and
`chara/ftFalco/ftFc_Init.c:156–297` bind both fighters to Fox's callbacks.
With start 0 and speed 1, the [first evaluation][aobj] samples 0.
`fighter.c:1217–1345` dispatches commands there. An extra `ftAnim_8006EBA4`
advances to 1 (`ftanim.c:370–425,552–570`). The first dispatch subtracts
one from timer 0. [Relative waits][waits] add to the timer; absolute waits
set it to target minus raw. Execute while nonpositive. See
`ftaction.c:177–192,289–350,444–448,1321–1350`.

- **[Holds][hi] (69–101,111–136,171–214).** Both entries advance again.
  Fox's air script jumps to the ground script. Absolute waits 15 then 20
  precede seven repetitions: create at DAT file offset 15244 (bone 0,
  damage 2), wait 1, clear at 15268, wait 1. The last clear is at 33.
  Falco's 353/354 controls repeat a wait of 11 four times without a create.
  All 84 Falco hold rows are inactive and neither action has a phase.
- **[Reflector][lw] (92–164,169–201,226–256,420–444).** Air jumps to
  ground script code. Create at raw 0 (Fox/Falco offsets 15516/15704,
  bone 3, damage 5/8), advance again, clear at absolute 2 (15556/15744).
  Only public 1 survives. The later reflection bubble has separate logic.
  The [grounded jump trials](public-frame-verification.md#reflector-recordings)
  test loop input eligibility, not the fighter hitbox or bubble.
- **Switches.** Holds and Reflector startup carry `cur_anim_frame` through
  ground loss or landing; Reflector can also pass through a platform.
  See `chara/ftCommon/{inlines.h:72–90,ftCo_Pass.c:79–90,forward.h:9–12}`.
  Both flag sets include `UpdateCmd` and omit `SkipHit`. A switch clears
  enabled slots, seeks the current time and skips fighter commands already
  due (`fighter.c:950–957,1263–1295,1338–1345`, `ftaction.c:1393–1424`,
  `ftcoll.c:3121–3129`). A counter on a pulse can therefore lack that hit.
  The next scheduled create can still run.

## Launch 356: public = raw + 1

[Hold expiry][hi] selects ground 355 or air 356 (111–136,419–534).
Both use DAT 309 and enter at zero without the extra advance. Ground loss
355 → 356 carries time, the travel counter and the enabled slot via
`SkipHit | FTFOX_SPECIALHI_COLL_FLAG` (28–31,403–417). Neither 355 has
packaged attack rows. Fox 355 lacks an `actiondata.csv` entry. Console
now supplements it so raw 0 maps to 1, as for Falco 355 and both 356 entries.

The first dispatch creates ID 0 immediately (Fox/Falco 15364/15552,
bone 41/39, zero local offset, damage 14/16). The jump goes to a counted
loop: relative 4 twice, then opcode 8 at 15304/15492. With initial timer
−1 the waits expire at raw 3 and 7. Opcode 8 sets `F32_MAX`; subsequent
dispatch waits for the counter to fall below speed. Neither animation
loops. There is no script clear. The [normal wait checker][audit] rejects
animation timers, so the launch bound comes from the callbacks.

Big-endian `ftDataFox + 4` and `ftDataFalco + 4` point to special attributes
at data-relative `0x3878` and `0x3948`. See `chara/ftFox/types.h:41–46,109–123`.

| Fighter | Duration `+0x68` | Brake threshold `+0x70` | Speed `+0x74` | Deceleration `+0x78` |
| --- | ---: | ---: | ---: | ---: |
| Fox | 30 | 6 | 3.8 | 0.10 |
| Falco | 22 | 4 | 4.2 | 0.17 |

The hold's animation callback installs the launch with `travelFrames = duration`.
The new physics callback runs that tick. Each subsequent advancing animation
callback decrements the counter and exits at zero, clearing the hit before
collision. Thus uninterrupted raw times are **0–29** and **0–21**.
For straight up, at raw `t`, physics increments its counter to `t + 1`
before checking the threshold. Vertical movement is
`speed − max(0, t + 2 − threshold) × deceleration`. See [launch][hi]
216–289,327–417,484–534,637–662 and
`fighter.c:894–906,1681–1692,2163–2165,2480–2483,2540–2556,2609–2627`.
Terrain and ledges can end or redirect flight.

### Independent pose and movement checks

The [extractor][extractor] samples FigaTree time `n` at `posed_frame(..., n)`.
For time zero, use `_pose.pose_matrices` with the same animation context,
unit fighter scale and facing right. Read the translations of joint 2
(`XRotN`) and the launch bone. [Model rotation][hi] (104–109,503–530)
for a vertical launch maps unrotated `(x,y)` to `(h − y,h + x)` about
`(0,h)`. The measured heights are 7.96800092 and 9.13000146. At time zero
the rotated centers are `(2.928395,11.724672)` and `(1.351724,12.389065)`.

| Fighter | Current CSV key → raw time | Max XY error | Max movement error | Nearest adjacent-time XY error |
| --- | --- | ---: | ---: | ---: |
| Fox | 1 → 0; 2–29 → 2–29 | 0.00000866 | 0.00000306 | 0.0014409 |
| Falco | 1–22 → 0–21 | 0.00001134 | 0.00000260 | 0.0003791 |

Errors use the largest absolute component. All 51 rows match; all 98
adjacent comparisons within flight exceed the 0.00002 XY tolerance. The
[earlier recording][old] (then Fox ID 10, Falco ID 9) matches all 30 Fox
keys 1–30 and 22 Falco keys 0–21 in order within the same tolerance.
Fox's old second X is 2.305691; at `813b60f` it is 2.651093, matching
the old third. The [replacement recorder][recorder] promotes raw 0 to 1,
checks the current row's flag on subsequent frames and drops duplicate
keys. That permits a 0/1 collision. The original recording session is unknown.

**Public projection:**

- Both launch catalogs lack the time-zero sample. Static times 1–29
  correspond to public 2–30 for Fox. For Falco, only times 1–21 correspond
  to flight (public 2–22); times 22–29 are beyond exit. A uniform shift
  would still omit entry and retain Falco's excess tail.
- Keep Falco's CSV keys. Keep Fox row 1, map rows 2–29 to public 3–30
  and preserve the missing public 2. Do not derive its movement from a
  pose. `csv_public_frame` handles this independently of the static pose
  offset. The recorded vertical launch
  cannot supply arbitrary launch angles.

## Offline verification

The pinned NTSC-U 1.02 [extraction][setup] reproduced the `disc` fields
of `w325-audit-3e73812.json` for all eight pairs and both empty controls.
`normal_slots(..., first_raw=1)` matched all 18 non-launch samples.
`posed_frame` reproduced IDs, bones, combat fields and XYZR for **20 phases,
76 poses**. SHA-256 of concatenated binary SHA-256 digests in DAT, AJ order:

- `PlFx`: `9c966b90fabab349af845e3e689894c265b8f167fdb905c899167085d6eae1ba`
- `PlFc`: `54dcd056b50949a7d842e9482fe5b79225a044ad0afec2fcd2cfa67fd77334ca`

Run `python -B -m unittest test_space_animal_clocks` without a disc.
The suite compares **147 CSV rows, 69 active**, plus the 84 empty hold
controls. Raw packets and Console agree on all 24 Fox startup samples in
`test_game_1.slp`: four fresh ground entries, three fresh air entries,
raw 1 repeated at P2 frames 206–209, and P1 ground 1 → air 2 at 482–483.
The paired replays have no other entry evidence for the audited motions.

- [Selected `in_range`][range] starts one key ahead. All 14 Fox pulses
  and 49 packaged launch keys (Fox 3–30, Falco 2–22) hit 0.001 inside
  the lower contact boundary and miss 0.001 outside or at distance.
  All 49 launch probes also miss with CSV geometry alone. Those 49
  predictions verify current package lookup only. From Falco 22, the
  eight remaining catalog keys lack movement rows and yield no hit;
  the lookup leaves the row set intact.
- The four Reflector starts already have no future hit at public 1.
  Artificial `action_frame = 0` probes exercise selection only. Count
  **four** pairs with next-key probes (two holds and two launches)
  and four entry-only pairs separately. Synthetic counters, historical coordinates
  and static poses cannot verify live sampling, blending or accepted damage.

[test]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_space_animal_clocks.py
[native]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[aobj]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L91-L166
[waits]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L82
[hi]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftFox/ftFx_SpecialHi.c
[lw]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftFox/ftFx_SpecialLw.c
[setup]: public-frame-verification.md#reproduce
[extractor]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef/melee/disc_framedata.py#L634-L657
[audit]: ../../scripts/audit-disc-frame-origins.py#L48-L94
[old]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/70691aaf9f72db9ed59ddb29358b9af0adaa05d5/melee/framedata.csv#L3069-L3098
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1a5c45567e101d58f9677bdd2626266eb4aaaad0/melee/framedata.py#L354-L474
[range]: ../../melee/framedata.py#L343-L446
