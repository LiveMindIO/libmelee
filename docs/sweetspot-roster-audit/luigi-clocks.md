# Luigi (17): punch, Cyclone and Green Missile

**Four prediction pairs: `17:355`, `17:356`, `17:357`, `17:358`.** Keep
their public keys. `17:347,348,353,354` each create a slot and immediately
hand it to **351**. Count none of these releases as a same-action prediction.

## Clock evidence

Paths refer to [doldecomp `d15c9cffe`][src], relative to `src/melee/ft`.
`chara/ftLuigi/ftLg_Init.c:47–220` binds motions to the callbacks below.
At start 0, speed 1, the first command dispatch sees raw 0 and timer −1.
An extra `ftAnim_8006EBA4` reaches raw 1 on entry. Public 1 corresponds
to that first entry sample. Absolute waits replace the timer with target
minus raw; relative waits add to it. A positive-time switch at `n` seeks
to `n − 1` then advances to `n`. `SkipHit` preserves slots; `UpdateCmd`
processes waits but skips target fighter commands through `n`. See
`fighter.c:950–957,1217–1345`, `ftanim.c:370–425,552–570`,
`ftaction.c:1321–1350,1393–1424` and [waits][waits].

### Public = raw

Inclusive script windows; base damage in ID order, starting at 0.
All slots target both ground and air. No recorded IASA or projectile flags.

| Motion | DAT | CSV | Public activity | Phases / poses |
| --- | --- | --- | --- | --- |
| 355 | 308 | 1–39 | 5 (25), 6–23 (1,1) | 3 / 37 |
| 356 | 309 | 1–39 | 5 (20), 6–23 (1,1) | 3 / 37 |
| 357 | 310 | 1–79 | 6–29 (8,8), 43 (12,12,12) | 5 / 51 |
| 358 | 311 | 1–79 | 6–29 (9,9,9), 43 (12,12,12) | 6 / 75 |

- [Super Jump Punch][hi] enters 355 or 356 with the extra advance.
  Absolute 5 creates the sweet hit; relative 1 replaces ID 0 and adds ID 1.
  Relative 3 reaches opcode 25 operand 2 at 9: airborne, same motion
  (`ftaction.c:522–537`, `ftcommon.c:533–545`). Absolute 24 clears both.
- [Cyclone][lw] enters **358** from either input with the extra advance.
  Ground contact can carry the clock to 357; ground loss or an eligible B
  tap can return to 358. Both switches clear `cmd_vars[2]`. The scripts
  set it at 6, create at 6, clear at 30, recreate at 43 and clear one
  tick later. At 44 the air script signals Cyclone charge via `cmd_vars[1]`.
  A switch after creation at 6–29 can retain the source count and damage
  through 29. The table describes each script without that carryover.

### Green Missile: launch-relative public = raw + 1

1. [Startup and hold][side] (`43–98,114–128,200–261,310–337`): 343/349
   advance on entry; 344/350 start at zero and loop over eight animation
   frames. The separate charge count starts at 20 if `x673 < 3`, else 0.
   Startup also rolls `HSD_Randi(8) == 0` for misfire. Hold increments
   before testing `> 90`; releasing B in IASA also launches. Constants:
   `PlLg.dat`, big-endian `ftDataLuigi + 4` → `0x3504`,
   `chara/ftLuigi/types.h:15–38,65–70`.
2. **Fresh launch** (`405–441,464–496,563–616`): normal 347/353
   (DAT 299/305), misfire 348/354 (300/306). All request 0 at speed 1
   without the extra advance. Ground/air switches preserve time. Raw 0–3
   are public 1–4. Air scripts jump to their ground counterparts. Absolute
   wait 4 at DAT file offsets 13952/14016 expires at **raw 4**. Opcode 19
   sets `cmd_vars[0]` at 13964/14088, then 13968/14092 creates ID 0 on
   bone 22, base 10/25, radius 3.5154/4.6872. Neither script clears it.
3. **Same tick** (`339–385,498–543,685–728`): for an enabled non-misfire
   slot the animation callback passes `5 + 0.2333333343 × chargeFrames`
   to `ftColl_8007ABD0`'s unsigned integer argument (`ftcoll.c:2991–3007`).
   The flag sends all four paths into 351 at raw 4 with `SkipHit` and
   `UpdateCmd`. Flight resets the flag and installs `deal_dmg_cb`.
   DAT 301 has no create. Its absolute 24 sets the flag for the physics
   change (public 25). All five use the same 44-frame animation at
   offset 489760, size 7514. The four static 4–43 tails describe
   **public 5–44** on uninterrupted flight, with the slot inherited by 351.
4. **Collision**: [process order][order] is commands/animation 1, map 6,
   slot positions 9, fighter collision 13, damage processing 14
   (`fighter.c:894–908,1681–1692,2480–2483,2540–2556,2609–2627,2916–2920`).
   Landing or wall contact can end flight before the fighter check.
   Dealing damage can replace 351 afterward. Expiry also ends flight;
   346/352 restart at zero (`100–112,618–683,792–813`).

## Green Missile captures

Two ordinary GALE01 revision 2 whiffs have independent Slippi recordings.
Both start at charge 20. P1 uses grounded 347, P2 aerial 353. Each release
has four empty passes at raw 0–3. At ticks **172/181** (P1/P2) the script
creates ID 0 at raw 4, damage changes 10→9 and the callback transfers the
slot to 351. `UpdateCmd` retains raw 4 and the same damage before collision.
Flight stays active through raw 43. At **212/221** the disable callback
sees 352 with outgoing raw 44; collision sees 352 empty at raw 0.

| Native `side-probes/` | Recording `side-post/` | Ticks | Native samples | Active |
| --- | --- | --- | ---: | ---: |
| `missile` | `missile` | 150–218 | 138 | 78 |
| `missilefull2` | `missilefull` | 150–228 | 158 | 80 |
| `missilefull` | — | 150–228 | 158 | 80 |

The short trace ends at P2 raw 41, still active. The extended ordinary
trace covers both disables. All 296 paired samples match at Slippi frame
`tick − 123`; release parses as public 1–4 and flight as **5–44**.

The first long trace, `missilefull`, rolled **two natural misfires**
(348/354) with the same inputs. The activation and disable ticks match
ordinary flight, but damage is 25, radius is 4.6872 versus 3.5154 and the
first X delta is 4 versus 1.73333. The ordinary recording differs on
13 motion samples and 5 animation samples. Only `missilefull2` pairs
with that recording. The misfire's `alignment` and parsed counters are
`null`; its public counters come solely from synthetic parser checks.
These whiffs provide no accepted damage, wall impact or other charge data.

### Halo wait

Outside both paired windows, the Luigi recordings show P2 changing from
12 raw 59 to **13 raw 0 at frame 306**. The archived parser returned 0.
[RebirthWait entry][halo] requests start 0, speed 1. At frame 366 the
counter wraps from 59 to 0 within 13. Only frame 306 is a fresh start.
Pichu and Pikachu enter 13 at frames 288 and 289 respectively with raw 0
parsed as 1. The fixture stores `[port, frame, prior motion, prior raw,
archived parsed]` for each raw-zero 13 packet. Current Console returns
1 for both Luigi packets. The [longer recordings](public-frame-verification.md#respawn-recordings)
also show a restart after 50 frames. Neither counter measures invulnerability.

### Reproduction

From the libmelee root, run the [tests](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_launch_witnesses.py).
For regeneration, set `TRACE_ROOT` to the private archive containing
`side-probes/` and `side-post/`. See [paired recordings](pikachu-witnesses.md#paired-recordings)
for the shared checks, schema and teardown status.

```sh
python -B -m unittest test_launch_witnesses
python -B scripts/extract-launch-witnesses.py "$TRACE_ROOT" | cmp - test_artifacts/launch_passes.jsonl
```

[Fixture](../../test_artifacts/launch_passes.jsonl) SHA-256:
`800c33d7729d3bd7f676db1dbf4d3ee0704ce58fce8f3af17f96ba8461ac658d`.

## Projection decision

- At `813b60f`, synthetic Console packets gave public 1–4 for each launch,
  then **4** for 351 raw 4. To preserve the shared launch clock, #50 now
  supplements `POST_FRAME_ZERO_STARTS` for `17:351` and projects its CSV 4–43 to 5–44
  via `CSV_FRAME_OFFSETS`. It has no catalog phase. All 40 recorded radii
  match misfire within 0.000001; XY matches at 7–43 within 0.0001 but
  differs at 4–6. Recorded Y displacement starts at 1.19 and falls from
  1.0 to 0.9 at 24, consistent with misfire velocity 1.2 and gravity
  changing from 0.01 to 0.1. This cannot supply every charge trajectory.
- The four catalog tails add one for launch-relative display. Keep the
  release CSV decision separate: these shifts apply only to the catalog.
  The [original recorder][old] promotes the initial 0 to 1, checks the
  current sample's flag on subsequent calls and drops duplicate keys.
  Raw 0 and 1 can therefore collide. Each launch has just three inactive,
  zero-displacement rows (1–3). A uniform shift cannot recover four
  samples. Preserve the gap; do not manufacture a row or assign the
  misfire capture to every launch. `in_range` skips absent movement rows
  and stays in the queried motion (`melee/framedata.py:394–397,434–446`).
  A cross-motion prediction would need the launch variant and charge.

## Offline checks

With the [pinned extractor and disc][setup], SHA-256 of concatenated binary
SHA-256 digests of `PlLg.dat`, `PlLgAJ.dat` was
`840657096adcf510c0d07034a2943a1ae6bd087a272139e98fa97f491d6bb58d`.
`describe` matched both reports for all eight motions plus 351. `posed_frame`
reproduced 360 XYZR samples across 21 phases. [Ordered wait replay][audit]
with `first_raw=1` matched every `(key, ID, damage)` for 355–358.

`python -B -m unittest test_luigi_clocks` checks [236 recorded keys][test]
through Console and structured queries. Minimizing maximum absolute XY/radius
error over slot permutations, reflecting only 356 X, gives 88/88 same-key
errors below 0.00005 and 160/160 comparable neighbor errors above 0.01.
The [historical edit][zero] zeroed third-slot X at 26 Cyclone keys.
All 200 next-pose phase predictions hit the requested key; all 17 end and
17 distant-target controls returned zero. Synthetic packets and static poses
cannot verify live sampling, blending, switch reachability or accepted hits.

[src]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[waits]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L31
[hi]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftLuigi/ftLg_SpecialHi.c#L28-L54
[lw]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftLuigi/ftLg_SpecialLw.c#L69-L336
[side]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftLuigi/ftLg_SpecialS.c#L43-L813
[halo]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ft_0D4D.c#L252-L279
[order]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/gobj.c#L88-L141
[old]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/756f3aadd0d41e448b9ad7bfcdf34def748dc508/melee/framedata.py#L702-L838
[zero]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9
[setup]: public-frame-verification.md#reproduce
[audit]: ../../scripts/audit-disc-frame-origins.py#L48-L94
[test]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_luigi_clocks.py
