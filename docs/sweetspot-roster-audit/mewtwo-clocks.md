# Mewtwo: Shadow Ball charge and Confusion

All six motions give **positive offline next-key predictions** from positive
raw and public counters. Only Confusion has agreement across the entire
fresh window. The two full-charge probes use recorded keys on a carried
clock. No prediction starts at a fabricated frame zero.

| Motion | DAT | Console | CSV active → public | Catalog active | Selected public keys tested with CSV activity |
| --- | ---: | --- | --- | --- | --- |
| 342 charge | 296 | raw + 1 | 1, 4–6 → 1, 5–7 | 1, 4–6 | 5, 6 |
| 347 air charge | 301 | raw + 1 | 1, 4–6 → 1, 5–7 | 1–2, 5–7 | 5, 6 |
| 343 full | 297 | raw + 1 | 1, 3, 6 → 2, 4, 7 | 1–2, 5–7 | 7 |
| 348 air full | 302 | raw + 1 | 1, 3, 6 → 2, 4, 7 | 1–2, 5–7 | 7 |
| 351 Confusion | 305 | raw | 12–15 | 12–15 | 12–15, both IDs |
| 352 air Confusion | 306 | raw | 12–15 | 12–15 | 12–15, both IDs |

Sources: [motion table][motions], `origins.json` → `contexts["16:…"]`
([disc report][disc], [join][join]) and `2149831`. All six retain
their raw CSV and catalog keys. The 138 CSV rows, six origin flags and 35 poses in
12 phases agree between the wheel and the [verification checkout][verification].

## Entry and activity

- **Confusion.** [Both entries][side] request start 0, speed 1, then advance
  once. [Initial evaluation][init] samples the [requested frame][aobj];
  the [extra advance][advance] reaches **raw 1**. Absolute waits 12 and
  16 at DAT `0x3ab8` and `0x3b38` create IDs 0/1 at `0x3acc`/`0x3ae0`
  and clear both at `0x3b3c`. Both are 0% capture volumes on bone 66.
  ID 0 admits ground and air (radius 5.4684); ID 1 admits ground only
  (9.99936). [Reflection][reflect] and [victim damage][limits] are separate.
- **Charge.** After [ground][ground] or [air][air] startup, an incomplete
  charge enters the loop at **raw 0** without the extra advance. A stored
  full charge goes directly to the end motion. The 2% fighter slot on bone
  58 is independent of the [released article][release]. On uninterrupted
  fresh entry, [dispatch][dispatch] subtracts 1 before the first create
  (`0x3994`). [Relative waits][wait] 3, 2, 3 leave the first clear at
  raw 2, recreate at 4 and clear at 7. This gives **public 1–2, 5–7**
  before any wrap. The extractor reports event times 0/3/5/8; only 342
  has a generator adjustment of −1. From public 3 the selected lookup
  returns 4 for 342 and 5 for 347; from 6 it returns 0 and 7 respectively.
  The unfiltered lookup returns 5 then 7 for both. The air CSV and catalog
  also have opposite X signs on their common active keys.
- **Full charge.** [Ground][full-g] and [air][full-a] pass `cur_anim_frame`
  at speed 1. [UpdateCmd][flags] omits `SkipHit`: [old slots clear][clear]
  and [the seek][seek] skips already-due fighter commands, including the
  opening create at `0x39d4`. No fresh full-charge origin follows from
  the `False` flags. [Ground/air switches][switch] also carry time;
  [charge][charge-switch] and [Confusion][side-switch] can lose activity
  during the switch.

## Why the recording order matters

The [original recorder][recorder] introduced all six flags and rows together;
all 24 retained fields match. It promotes a first raw 0 to key 1, but a
later raw 0 for an already known motion to **2**. Other integers pass through.
[First observation wins][dedup] at duplicate keys. The file order for each
full motion is **7, 2, 1, 3, 4, 5, 6**.

The four animations loop at eight frames with zero blend. Each charge
and full pair shares an animation. In the NTSC-U 1.02 `ftDataMewtwo`
special attributes (root +4 pointer), the float at +0 is 7, the iteration
threshold at +12 is 16 and lag at +16 is 0. Starting empty, uninterrupted
unit advances give seven increments at 17-tick intervals. Promotion
carries raw `119 % 8 = 7`, not a new start at 1.

One conditional reconstruction explains both full recordings. Seek at raw
7: timer −8 plus 3, 2, 3, 2 leaves 2, with no slot. If the next sample
wraps to raw 0, the timer drops to 1; raw 1 creates, 4 clears, 6 recreates
on the repeating 3/2 waits. That puts inactive raw 0 at key 2, discards
active raw 2 and leaves 1, 3, 6 active. But this is **not unique**.
Sampling ticks 0–7 or ticks 0, 11, 42–47 after promotion gives the same
order and active keys. In the second case tick 11 supplies inactive raw
2 instead. The five-tick pulse and eight-frame animation drift apart.
The original sampling sequence is unavailable. Do not infer which tick
survived from the new capture. Both full-charge recordings have active XY
samples matching **raw 1, 3, 6**. Translate 1–7 to 2–8, including the
ordinary +1 on inactive key 2 provisionally. Do not special-case it to
public 1 or infer a live clear at 3.

For **342/347**, hold the first ID 0 bone-58 definition fixed and compare
the recorded XY offsets against animation times 0–7 at both facings using
the [pinned extractor][verification]. Ground faces right, air left. Key 1
fits raw 0 within 0.000005 on each; raw 1 misses by 0.093 and 0.231.
Keys 4–6 fit the same raw numbers. This supports keeping key 1 and
projecting keys 2–7 to public 3–8. This is a recording correction, not
an instruction to move the catalog. Ground catalog keys 1,4,5,6 sample
times 2,5,6,7. Air keys 1,2,5,6,7 sample those same-numbered times.
Pose time alone cannot establish activity. No static poses were moved.

## Native whiffs

The [offline profile](public-frame-verification.md#offline-roster-profile)
recorded 328 fighter collision passes at ticks 150–313. Both startups
advance through raw 1–17. P1 enters 342 at tick 168 and P2 enters 347
at 178. ID 0 (base 2) is enabled at raw 0–1 and 4–6 on each first pass,
but **not** at the next raw 0. At tick 192 P2 lands in 342 at raw 6
without a slot. Do not restart the eight-frame clock on landing.

Both promotions occur 119 ticks after entering charge. At 287 and 297
respectively, 342 raw 6 → 343 raw 7 → 343 raw 0 gives **7→8→1**.
The first two full-charge passes are empty, then ID 0 appears at raw
1–3, clears at 4 and reappears at 6. The next raw 0 still has that slot.
The 44 full-charge passes cover only grounded 343. No hit, released
article or aerial 348 was observed.

The [fixture](../../test_artifacts/charge_passes.jsonl) stores collision,
apply and late sequence numbers for each player. Each callback lists
sequence, motion, raw counter, timer, ID 0 state and any arguments.
Each enabled slot lists ID, state, base damage, radius and center XY
relative to the fighter. [Tests](../../test_charge_witnesses.py) check
34 wraps, both seeks into full charge and all 11 active CSV positions
for the three captured loops. Each matches only its projected public
counter within 0.00001 XY units. A [separate Slippi recording](public-frame-verification.md#separate-slippi-recordings)
reproduced the late counters, including both promotions and wraps.

## Reproduce and limits

Run `python -B -m unittest test_mewtwo_clocks` with `frame_witness.py` and
the candidate package on `PYTHONPATH`. For the [coverage recount][coverage]
use `MewtwoClockTests.test_confusion_next_keys_and_target_masks` and
`MewtwoClockTests.test_charge_next_keys_with_recorded_activity` in that
module. Charge uses raw 3/4 → public 4/5 → prediction 5/6; full uses raw
5 → public 6 → prediction 7. Confusion uses raw 11–14, adjacent stops,
two target states and an outer-only distance. Synthetic packets test parsing
and lookup. Neither bundled replay supplies a witness here. Historical sampling order,
stored-charge entries, alternate paths and accepted contact remain open.

With `EXTRACTOR` and `ISO` as in [reproduction][verification], run the
[numeric pose comparison](../../scripts/audit-shadow-ball.py) from this checkout:

```sh
PYTHONPATH="$EXTRACTOR" python -BP scripts/audit-shadow-ball.py "$ISO" melee
```

Use the installed `melee/` directory instead for the wheel. The 14 active
CSV positions fit within 0.000013 XY units; the next best time misses
by more than 0.020. The 19 catalog poses include Z and radius checks.
Output SHA-256: `e5bc7aef89c33dcae586b966c8752fe289b9c88e3b9c4266b6a5e13ed4cd1bcb`.

[motions]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_Init.c#L38-L155
[disc]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1d0a5673744a343449e429bed867cda369afc126/scripts/audit-disc-frame-origins.py#L140
[join]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1d0a5673744a343449e429bed867cda369afc126/scripts/audit-frame-origins.py
[verification]: public-frame-verification.md#reproduce
[side]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialS.c#L71-L129
[init]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L1217-L1345
[aobj]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L91-L151
[advance]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftanim.c#L370-L385
[reflect]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialS.c#L261-L292
[limits]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1d0a5673744a343449e429bed867cda369afc126/docs/sweetspot-roster-audit/group-d.md#L43-L44
[ground]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialN.c#L497-L511
[air]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialN.c#L664-L679
[release]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialN.c#L274-L288
[dispatch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1321-L1351
[wait]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L31
[full-g]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialN.c#L554-L584
[full-a]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialN.c#L697-L728
[flags]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialN.c#L39-L41
[clear]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L950-L957
[seek]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1393-L1424
[switch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/inlines.h#L72-L90
[charge-switch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialN.c#L1015-L1111
[side-switch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftMewtwo/ftMt_SpecialS.c#L211-L247
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/c981b48022796b058cb1ca495f057aa20f33c7f6/melee/framedata.py#L705-L722
[dedup]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/c981b48022796b058cb1ca495f057aa20f33c7f6/melee/framedata.py#L817-L837
[coverage]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/scripts/audit-prediction-coverage.py
