# Spin Attack: Link in air and Young Link on ground and in air

**Keep all three fresh-entry clocks.** At unit rate, raw counter, public
`action_frame`, CSV key and catalog key agree. These three pairs support
positive next-key predictions. A ground-loss switch into 357 can inherit
different slots and velocity. The [grounded Link witness][ground] covers
`6:356` only.

| Fighter:motion | DAT | Inclusive active keys | Phases / poses |
| --- | --- | --- | --- |
| `6:357` | 309 | 8–13, 16–20, 22–27, 31–37, 46–50 | 20 / 116 |
| `20:356` | 308 | 8–43 in twelve three-tick pulses, then 44 | 52 / 148 |
| `20:357` | 309 | 8–13, 16–20, 22–27, 31–37, 46–50 | 20 / 116 |

## Entry and commands

Paths are relative to [doldecomp `d15c9cffe`, `src/melee/ft`][src].
`ftdata.c:360–381,576–597`, `chara/ftLink/ftLk_Init.c:196–214` and
`chara/ftCLink/ftCl_Init.c:207–225` bind both fighters to [Link's callbacks][hi].
Both entries request start 0 at speed 1. First dispatch at raw 0 subtracts
one from timer 0. The first absolute wait sets it to `2 − 0`; the extra
`ftAnim_8006EBA4` reaches raw 1 with one tick left. At 2 the next absolute
wait sets `8 − 2`. Relative waits add to the timer. See
`fighter.c:1217–1295,1338–1345`, `ftanim.c:370–425,552–570`,
`ftaction.c:1321–1350` and [waits and counted loops][waits].

- **Air, both fighters.** Create IDs 0–3 at 8, 16, 22, 31 and 46.
  Relative waits `+6`, `+5`, `+6`, `+7`, `+1 +4` clear at 14, 21, 28,
  38 and 51. Link's ID 0 create / clear DAT file offsets are
  `15176/15260`, `15268/15352`, `15360/15444`, `15452/15536`,
  `15548/15668`; add 476 for Young Link. First and last base damage in
  ID order: Link `(4,6,6,6)`, Young Link `(3,3,3,3)`. Middle pulses:
  all 2. Bones: `(26,26,23,51)` and `(28,28,25,53)` respectively.
- **Young Link ground.** Counted loop at 15256: four bone-0 creates
  (15260–15320, all 1), wait `+3` at 15340, clear at 15344. At 11,
  14, …, 41 the next iteration recreates all four that tick. At 44 the
  twelfth clear precedes four finisher creates (15352–15412, all 3).
  Wait `+1` at 15432 clears at 45. Absolute 42 at 15440 is already due;
  the second clear at 15452 also runs at 45. No rewind or intervening
  empty sample. Later waits to 52, 56 and 74 add no slots.

Every create targets grounded and airborne fighters in hit group 0.
Clear disables all four. On recreation the first ID finds no enabled
peer and resets its victim lists; later IDs copy same-group history
(`ftaction.c:177–179,289–315,444–448`, `ftcoll.c:305–318,3121–3129`,
`../lb/lbcollision.c:1952–1988`). Thirteen ground activations give one
continuous CSV range per slot. The [legacy override][count] returns
`hitbox_count() == 10` there; air returns 5. Use phase boundaries for
activations. Accepted hits per victim remain unverified.

## Ground loss and interruption

The ground collision callback calls `doColl` on loss of floor contact
(`ft_081B.c:398–409`, `../mp/mpcoll.c:987–1002,2689–2704,3987–4007`).
Map processing follows the command tick and precedes slot placement and
fighter collision (`fighter.c:894–905,1681–1692,2480–2483,2540–2556,2609–2627`).
`ftCommon_8007D60C` sets air, clears ground speed and spends the jumps
(`ftcommon.c:533–545`). The switch seeks 357 to the current counter `n`
via `n − 1`, without the fresh launch. `SkipHit` preserves slots.
`UpdateCmd` processes waits and skips fighter commands through `n`
(`fighter.c:950–957,1263–1295,1338–1345`, `ftaction.c:1393–1424`).

Example, conditional on switching at **14**: the skipped air wait to 8
sets `−6`; adding 6 reaches zero. The air clear is skipped too. Wait 16
leaves 2. Enabled ground slots (Link base `(5,5,5,15)`, Young Link all 1)
can survive through 15 where fresh 357 has none. At 16 the air creates
write all four IDs, without guaranteeing a victim reset for slots still
enabled in group 0. The synthetic 356:13 → 357:14,14,15,16 sequence checks
counter preservation and the static lookup difference only. Switch timing,
reachability and live slot history need a trace.

The IASA callbacks are empty. Air expiry enters special fall; landing or
ledge interaction can end the path earlier (`ftLk_SpecialHi.c:73–149`).
An animation length of 80 and CSV keys 1–79 do not establish a cancel at
79. `FrameData.iasa()` falls back to the last recorded key when no flag
is set. `attack_state()` spans the first through last hit, including the
empty air gaps (`melee/framedata.py:245–262,688–709`).

## Movement and prediction

Ground physics applies friction, increased above walk speed
(`ft_084E.c:41–52`). Fresh air entry halves X, sets Y to 2.30/2.31
(Link/Young Link) and spends the jumps. With no outside forces, each
air physics tick subtracts `0.11 × 0.5 = 0.055` down to −2.13. Stick
acceleration scales by 0.04 and horizontal target speed by 0.6/0.8;
neutral applies 0.005 friction (`ftcommon.c:259–267,342–375,421–434,468–474`,
`fighter.c:2163–2165,2280–2288,2346–2354`). Source: big-endian DAT root
pointers at +0/+4, common and extended data offsets `0x33dc/0x3560`
for Link and `0x3580/0x3704` for Young Link; `types.h:616–618,714–719`,
`chara/ftLink/types.h:31–35`.

The [recorder][old] omits ordinary air X and clips negative Y. All X and
ground Y deltas here are zero. Air Y matches `max(0, launch − 0.055 × key)`
within 0.000003. Last positive keys: 41 and 42. Young Link's `4.7683716e−7`
at 42 represents the rounded 42–45 segment; rows 43–45 are exactly zero
(`melee/bot/framedata_query.py:840–865,924–940`).

`in_range()` uses a nonzero CSV delta instead of integrating either speed.
With two zero deltas it applies generic friction or gravity, using the
last simulated speeds (`melee/framedata.py:394–446`). Three probes isolate
the consequences on Final Destination with a right-facing attacker:

- At 12→13, add 0.5 air X speed. A Fox 0.2 beyond ID 0's stationary
  horizontal reach still misses for both fighters. Ground 43→44 with
  0.5 speed advances 0.42 and reaches Fox at X 25.67.
- At 12→13 and 49→50, start at Y 30 with nominal current Y speed.
  Align Fox with the last ID 0 pose in that pulse. Its base Y at tangency
  is `30 + launch − 0.055 × next + pose.y + radius` because Fox's size
  cancels. At 0.02 inside, both rise probes hit and both descent probes
  miss: the predictor subtracts 0.11 on descent. At 0.07 inside all hit;
  0.02 outside all miss. Long forecasts across the apex also carry stale
  velocity from the recorded rise.
- At Young Link ground 43→44, Fox at `(0, 9.75)` yields 44 unfiltered
  and zero for each selected ID. CSV slot 3 X is zero; the two inner
  catalog centers are at ±6.749568. The [historical edit][zero] replaced
  all 95 active third-slot X values for these three actions.

These are limits of the legacy predictor. Any change to drift, gravity,
carried slots or the ground count needs separate review. No Console,
CSV or catalog shift follows from these results.

## Offline evidence

At libmelee `3fc4d91` the [reference reports][setup] match the three
`describe` records exactly. NTSC-U GALE01 revision 2, extractor
`d255abefd162cfb63aabe875fb99aec4b62726ef`. SHA-256 of the concatenated
binary SHA-256 digests of `PlXX.dat`, `PlXXAJ.dat`, in that order:

- `Lk`: `9e41779e479b69236abd8dae7e3a8377cb49f30a43f3c9374c41806cf60192be`
- `Cl`: `eeaf28eb5dd550c9b5e788454517883988f3f3c83048d8aa9d296beb1cca7319`

For each motion, [ordered wait replay][audit] with `first_raw=1` reproduced
every `(key, ID, damage)`; `posed_frame` reproduced all 380 XYZR samples
and combat records across 92 phases. No animation loop, timer wrap,
unbounded script loop, frame guard, script IASA or generator offset.
Console zero-index flags are false. All 237 CSV keys agree with the
public activity; no IASA, projectile, facing-change flags or spot labels.

Minimize the maximum absolute XY/radius error over all 24 permutations,
excluding only CSV slot 3 X. Same-key maxima: `6:357` 0.000179449,
`20:357` 0.000231301, `20:356` 0.000034021. All 48 directed active
neighbor comparisons per air motion exceed 1.36. Ground 8–43 gives
70 indistinguishable directed neighbors; only 43↔44 separates the
finisher. Geometry alone cannot recover the twelve pulses.

Run `python -B -m unittest -v test_link_clocks` from the libmelee root.
The [tests][test] need neither disc nor emulator. Synthetic Console
packets drive all 380 selected next-key probes with fixed Fox roots
`(0, 0)` on ground or `(0, 30)` in air, independent of queried geometry.
Each phase also has a two-tick startup probe, an expired selection and
a distant target. Neither reference replay witnesses these entries.
The [airborne Link whiff](special-witnesses.md) independently confirms
the five windows, base damage and final clear at raw 51. This does not
verify Young Link, a switch from ground, Slippi sampling, dynamic poses,
collision acceptance or hitlag timing.

[src]: https://github.com/doldecomp/melee/tree/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft
[hi]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftLink/ftLk_SpecialHi.c#L50-L149
[waits]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L54
[count]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/04e26f52c47dd6ba9bd8aae866619bf39fffd019
[old]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/c981b48022796b058cb1ca495f057aa20f33c7f6/melee/framedata.py#L723-L741
[zero]: https://git.jacoby6000.com/LiveMindIO/libmelee/commit/062ed4f6cbbbb66a33150636794d11b4551229a9
[ground]: collision-witnesses.md
[setup]: public-frame-verification.md#reproduce
[audit]: ../../scripts/audit-disc-frame-origins.py#L48-L94
[test]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_link_clocks.py
