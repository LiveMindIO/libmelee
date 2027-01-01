# Zelda: Nayru's Love and Farore's Wind

`bd02104` **keeps all six Console origins**. Two recordings are one
frame late. Project `19:342` by **−1 for CSV and catalog**, and `19:354`
by **−1 for CSV only**. The [offline tests][test] check the original
keys, corrected predictions, static poses and phase IDs separately.

| Motion | DAT | Source CSV keys | Source catalog keys | Decision |
| --- | ---: | --- | --- | --- |
| 341 ground neutral | 295 | 1–59 | 12, 15, 18, 21, 24, 27 | Keep |
| 342 air neutral | 296 | 2–60 | 13, 16, 19, 22, 25, 28 | Use 1–59 and the same pulses as 341 |
| 349 ground startup | 303 | 1–33 | 10–11 | Keep |
| 352 air startup | 305 | 1–33 | 10–11 | Keep |
| 353 air travel | 305 | 35–54, inactive | 10–11 | Frozen counter; no constant translation |
| 354 air reappearance | 306 | 2–62, inactive | 1 | Movement 1–61; keep static key 1 |

Bounds are inclusive. **265 rows, 52 phases, 55 poses** break down as:

- **Three unchanged attacks** (341/349/352): 125 rows, 26 phases, 28 poses.
- **One corrected attack** (342): 59 rows, 24 phases, 24 poses.
- **Two static-only windows** (353/354): 81 inactive rows, two phases,
  three poses. Neither contributes a verified future attack.

## Clock and evidence

The local NTSC-U 1.02 [disc report][setup] (`disc-report.json`,
SHA-256 `16dcdf471d2cb802f92f26fc83506016a8ada8bc8515443e042ba7d57dd404b8`)
uses extractor `d255abefd162cfb63aabe875fb99aec4b62726ef` and the packaged
CSV (`8e0d811290b511902076c0011db1a0116356a7ddaa68dfa369ea4f5dcdc93777`).
Read `contexts["19:<motion>"]` for waits, events, DAT offsets and extractor
adjustments. Regenerating the report reproduced the same digest.

Native paths are relative to [doldecomp `d15c9cffe`, `src/melee/ft`][native].
`ftdata.c:380,488,524,596` dispatches the four specials.
`chara/ftZelda/ftZd_Init.c:17–39,106–171` binds their motions and callbacks.
All six packaged `actiondata.csv` flags are `False`.

- **Fresh start 0, speed 1.** The [first evaluation][aobj] samples 0.
  `Fighter_ChangeMotionState` dispatches there; the extra `ftAnim_8006EBA4`
  advances to 1 and dispatches again. The first dispatch subtracts 1 from
  timer 0. [Absolute waits][waits] set `target − counter`; relative waits
  add to the timer. Continue while nonpositive. See `fighter.c:1217–1345`,
  `ftanim.c:370–425,552–570` and `ftaction.c:1321–1351`.
- **Carry at positive counter n, speed 1.** The motion change requests
  `n−1` and evaluates twice to reach `n` within the animation. `SkipHit`
  bypasses slot clearing. `UpdateCmd` processes waits and skips fighter
  commands already due by their word lengths. No extra advance follows.
  See `fighter.c:950–957,1263–1295,1338–1345`, `ftcoll.c:3121–3129`,
  `ftaction.c:209–213,1393–1424`, `chara/ftCommon/inlines.h:72–90`.

## Nayru's Love

[Both entries][neutral] (62–93) advance immediately. Ground loss and
landing (189–245) carry `cur_anim_frame` via `ftZd_MF_SpecialN_Coll`
(`chara/ftZelda/forward.h:35–37`, `chara/ftCommon/forward.h:9–12`).
Both flags above apply. The reflector has a separate callback.

DAT 295 and 296 have identical waits and hit events. Absolute 4, 10, 12
at `0x3a3c`, `0x3a4c`, `0x3a7c` anchor both clocks at 12. Five repetitions
create IDs 0–3 on bone 0 (`0x3aac`–`0x3ae8`, damage **1/1/2/2**), wait 1,
clear at `0x3b00`, wait 2. The finisher at 27 (`0x3b0c`–`0x3b48`,
**5/5/4/4**) clears at 28 (`0x3b60`). A switch on a pulse retains the
source state through the seek. The next scheduled clear can still run.

The [extractor][offset] adds 1 for Zelda `NEUTRAL_B_CHARGING` (342)
at `melee/framedata.py:22–31,168–175`. The report gives local keys
12 through 27 and offsets 0/1 respectively. Independently, all 59 air
CSV rows match the preceding ground key outside action/frame and active
Y differences below `0.00000014`. Both packaged sources agree with each
other one frame late. There is no live 342 witness here.

## Farore's Wind

- **Startup.** [349/352][up] (95–160,185–228) advance immediately and
  carry time both ways with `transition_flags1`. Absolute 10 creates
  bone 3, ID 0, damage 4 (`0x3c90`/`0x3d1c`); absolute 12 clears it
  (`0x3ca8`/`0x3d34`). DAT 305 clears again at 33. Both CSVs agree on
  slot 1 at 10–11. Vertical movement depends on entry velocity.
- **Travel.** Ground 350 and air 353 reuse their respective startup
  animations. Fresh travel requests 35, advances and sets rate 0.
  Both switches keep the current time and rate 0 (335–358,432–449,524–536).
  Nonzero entry without `UpdateCmd` uses the alternate dispatch table
  (`ftaction.c:193–207,367–371,450–453,1353–1391`). The [published
  observations][collision] have 20 passes at 34 in 353. All 20 CSV rows
  advance Y by about 4.2. No constant offset maps those distinct keys
  to one counter. The shared static 10–11 window precedes travel.
- **Fresh reappearance.** Expiry goes 350→351 or 353→354. A ground wall
  can select 351 with floor support or 354 after floor loss. Air travel
  also supplies `8013A764` as a terrain collision callback (230–248,
  261–286,308–333). Both reappearance helpers start at 0 and advance to 1
  (623–669). See the [existing fresh 353→354 evidence][collision] for the
  clear before collision. These entry calls have different physics timing:
  animation expiry precedes physics; map collision follows it
  (`fighter.c:894–906,1681–1692,2163–2165,2480–2483`).
- **Carried reappearance.** Losing the floor *during 351* calls `8013A648`
  (592–621), which selects 354 at the current time with `transition_flags0`.
  For an integer `n ≥ 1`, the seek starts with timer `−n`, subtracts 1,
  skips the DAT 306 create at `0x3d48`, and adds 2 at `0x3d5c`.
  `1−n ≤ 0`, so it skips the clear at `0x3d60` too. Even `n = 1`
  can therefore have a different command history from fresh entry.
  The seek preserves the empty source slots derived below. Landing from
  354 enters `LandingFallSpecial`, with no reverse carry to 351.

### Ground reappearance and floor loss

The paired report omits 350 and 351. A direct NTSC-U 1.02 disc read
resolves 351 to DAT 304. Both scripts have exactly two hitbox events:

| Motion | DAT | Non-looping frames | Create ID 0, damage 4 | Relative wait 2 | Clear all |
| --- | ---: | ---: | --- | --- | --- |
| 351 | 304 | 22 | `0x3cb8` | `0x3ccc` | `0x3cd0` |
| 354 | 306 | 62 | `0x3d48` | `0x3d5c` | `0x3d60` |

The extractor labels create and clear local frames 1 and 2. On fresh
351 entry, `8013A6A8` ([up] lines 623–644) changes motion with flags 0,
start 0 and speed 1. At raw 0 the first dispatch creates ID 0 and leaves
timer `0 − 1 + 2 = 1`. The immediate `ftAnim_8006EBA4` advances to raw 1,
reduces the timer to 0 and executes clear-all before the helper returns.
DAT 304 never recreates a slot. Even if 350 expires into 351 and ground
collision selects 354 in the same tick, the ordinary unit-rate path
therefore carries **no active hitbox**. The 4 is scripted damage.
No carried contact or damage was measured.

An ordinary walk-off can fail to trigger this transfer. The 351 collision
callback calls `ft_800827A0` (`ft_081B.c:411–428`), which uses
`mpColl_8004B2DC` with flag 2. An unobstructed valid floor endpoint can
clamp Zelda to the edge and retain support (`../mp/mpcoll.c:4016–4020,
2689–2703,3950–3958,3590–3656`). A disabled or hidden floor invalidates
the old line (`../mp/mplib.c:4525–4539`); another floor can still restore
support (`../mp/mpcoll.c:2936–2956,3934–3999`). This gives a conditional
path, with no confirmed stage setup. The [recorded air entries][collision]
go through 353. A runtime check needs the 351 dispatches, failed ground
test, `8013A648` seek and first collision slots in order. A same-tick
transfer could leave no 351 POST sample.

With `EXTRACTOR` and `ISO` set as in [Reproduce][setup], run outside
the runtime package directory. This reads the disc in memory:

```sh
PYTHONPATH="$EXTRACTOR" python -B -P - "$ISO" <<'PY'
import sys
from melee.disc_framedata import DiscFrameData
from melee.enums import Action, Character

disc = DiscFrameData(sys.argv[1])
for motion in (351, 354):
    r = disc.action_for_state(Character(19), Action(motion))
    t = r.timeline
    print(motion, r.dat_action_index, r.animation_frame_count, r.animation_loops)
    print([(hex(e.command.dat_offset), e.local_frame, e.change.value,
            e.hitbox_id, e.hitbox.damage if e.hitbox else None) for e in t.hitbox_events])
    w = t.commands[1].command
    print(hex(w.dat_offset), w.opcode, w.parameter("frame"))
PY
```

Wait opcode 1 is relative. Both waits print `1 2`.

### Reappearance movement

The [existing `distant1` positions][passes] give an independent check on
the historical vertical recording. Subtract successive collision Y values
from ticks 292–303. For all **11** reappearance counters 1–11, exactly one
of the 61 CSV deltas matches within `0.0001`: source key **counter + 1**.
Maximum error is below `0.00009018`; every alternative differs by over `0.0401`.
The first two differences are 0.7560 and 0.6804. This comparison uses no
hitbox state.

The historical [recorder][recorder] stored `max(ΔY, 0)` (467,474–497).
Source keys 3–9 follow `0.9 × previous`; 10–13 follow `previous − 0.073`
and 14–62 are zero, within `0.000006` per step. See [air physics][up]
570–590, `ftcommon.c:468–479` and Zelda's `characterdata.csv` gravity.
The [62-frame non-looping animation][teleport] exits when evaluation
finishes ([up][up] 548–559, `ftanim.c:515–538`, `../lb/lb_00B0.c:29–37`,
[animation end][aobj]). The contiguous 61 rows fit counters 1–61. Only
the first 11 have direct position comparisons; the zero tail cannot
identify its own keys. This supports translating this recording. It
does not establish the trajectory for other directions or carried entry.

## Integration and checks

At the [historical ID split][split], old ID 15's `True` rows for 342,
353 and 354 moved to Sheik 66. The new Zelda 15 rows already have today's
key ranges (`df9c510:melee/framedata.csv:17881–17994,18073–18105,18182–18299`).
`41a9a70` remapped Zelda to 19. The [reader][reader] could increment
known counters before recording. The exact capture configuration is unknown.

- Apply `−1` once for 342 in the shared catalog and CSV mapping
  (`_SHARED_FRAME_OFFSETS`), and for 354 in `CSV_FRAME_OFFSETS` alone.
  These affect **120 CSV rows, 24 phases and 24 poses**. Preserve raw CSV
  filters and keys. Neither recording has a promoted key 1.
  Leave 353 and the 354 catalog alone.
- Run `python -B -m unittest test_zelda_clocks`. [CounterStream][stream]
  checks synthetic switches and repeats. The suite checks all slot windows,
  damage, phase IDs, target masks and pose keys. No CSV row flags IASA
  or a projectile. All 52 active slot samples match X-sorted pose centers
  and radii within `0.000002`; this establishes no general slot-ID mapping.
- From one counter before each native sample, selected and plain
  [`in_range`][range] return the expected key for all 52 poses. At
  `813b60f` all 24 air-neutral poses returned one late. Selected phase-end
  and distance probes miss. Both static travel poses lack movement rows;
  artificial pre-pose queries miss without inserting rows. Re-keying 354
  movement leaves all slots inactive. Its static pose is already past the
  future search at public 1; an artificial counter 0 cannot establish a live hit.

[test]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_zelda_clocks.py
[setup]: public-frame-verification.md#reproduce
[native]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[aobj]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L91-L166
[waits]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L31
[neutral]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftZelda/ftZd_SpecialN.c
[offset]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef/melee/framedata.py#L22-L31
[up]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftZelda/ftZd_SpecialHi.c
[collision]: collision-witnesses.md#airborne-farores-wind-19352353354
[teleport]: zelda-teleport-followup.md#fresh-disc-check
[passes]: ../../test_artifacts/collision_passes.jsonl
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/df9c510eba5fef99f11edbd6452044634316cb16/melee/framedata.py#L430-L497
[split]: branch-frame-origins.md#already-adjusted-captures
[reader]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/df9c510eba5fef99f11edbd6452044634316cb16/melee/gamestate.py#L101-L104
[stream]: ../../frame_witness.py
[range]: ../../melee/framedata.py#L343-L446
