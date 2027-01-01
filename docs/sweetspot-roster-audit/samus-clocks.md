# Samus (13): Screw Attack

**Keep both clocks unchanged.** [Ground 353 and air 354][hi] each enter
fresh at start 0, rate 1, flags 0. After dispatch at raw 0, both call
`ftAnim_8006EBA4` on entry: first sample raw 1 = public 1. Ground physics
consumes `cmd_vars[0]` to go airborne **within 353**. Neither callback
transfers time or slots to the other motion. Landing or a ledge grab
can cut the move short. See [native sources][src] `ft/ftdata.c:374,590`,
`ft/chara/ftSamus/ftSs_Init.c:166–185`, `ft/ftcommon.c:533–545` and
[entry timing](normal-frame-origins.md#which-clock).

## Uninterrupted unit-rate script

The [NTSC-U 1.02 reports](public-frame-verification.md#reproduce) agree
on both DAT records. Absolute 4 replaces the initial timer of −1 with
`4 − raw`. Each subsequent relative 2 starts at expiry, so every create
lasts two counters (`lb/lbcommand.c:19–31`, `ft/ftaction.c:1321–1350`).
Inclusive keys, decimal DAT wait offsets in execution order:

| Motion / DAT | Absolute 4; relative 2 | IDs 0–3 | ID 0 alone | Final clear | CSV | Phases / poses |
| --- | --- | --- | --- | --- | --- | --- |
| 353 / 307 | 14660; 14800, 14892 × 3, 14992 × 8, 15024 | 4–27 | 28–29 | 30 | 1–49 | 49 / 98 |
| 354 / 308 | 15068; 15172 × 3, 15272 × 8, 15304 | 4–25 | 26–27 | 28 | 1–47 | 45 / 90 |

The [two whiffs](special-witnesses.md) confirm the listed windows,
base damage and clear order. At 353 frame 6, all four 2% slots become
1% **without a clear**.
Still-enabled slots retain group 0 and victim history. All other creates
after the opener follow a same-dispatch clear, including 354 at 6.
The first recreated slot starts with empty victim lists; its peers copy
them. No inactive frame intervenes. Every pulse in 354 has base damage 1%.
See `ft/ftaction.c:289–347,444–448`, `ft/ftcoll.c:283–318,3121–3129`
and `lb/lbcollision.c:1952–1988`. Phase count cannot establish hit count.

## Offline checks

[`python -B -m unittest test_samus_clocks`](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_samus_clocks.py)
checks all 96 counters and CSV rows. All 188 static poses match recorded
XY and radius within 0.000005 in slot order. Repeated poses alone cannot
date the pulses. No IASA or projectile flags appear; summary IASA falls
back to the final row. In the native ground-start whiff, 353 goes
airborne at raw 4 while Y stays at 25.0001. The first rise is at 5.
The synthetic packets use the observed air flag, not the first rise.

With both players at the origin and a grounded Fox target, `in_range`
returns the next active CSV key from 54 counters and zero from 42.
All 188 next-pose phase queries return the requested key. From two ticks
before each of 86 subsequent phases, selecting the ID returns the prior
phase's last key; selecting the new phase returns its first. All 94
expired-phase and 94 distant-target controls return zero. These checks
do not establish Slippi sampling, trajectory, collision priority or
accepted damage.

[hi]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftSamus/ftSs_SpecialHi.c#L28-L264
[src]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee
