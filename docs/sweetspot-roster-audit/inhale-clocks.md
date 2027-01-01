# Kirby: Inhale (4:353/354/371/372)

**Keep the four Console origins.** The startup poses already use public
keys. The loops repeat public 1–18. Neither the pose nor the movement
recording covers all 18 keys.

| Motion | DAT | Fresh raw → public | Create: time, ID @ DAT byte | Active source keys | Tested public next keys |
| --- | ---: | --- | --- | --- | --- |
| 353 ground startup | 305 | 1 → 1 | 17, 0 @ 21208 | 17–19 | 17–19 |
| 354 ground loop | 306 | 0 → 1 | 0, 0 @ 21248 and 1 @ 21268 | 1–17 | 3–18 |
| 371 air startup | 320 | 1 → 1 | 17, 0 @ 21364 | 17–19 | 17–19 |
| 372 air loop | 321 | 0 → 1 | 0, 1 @ 21404 | 1–17 | 3–18 |

## Entry and activity

The [motion table][table] (176–197, 374–395) and dispatch (3772–3791)
identify uncopied Inhale. Both [entries][inhale] (342–391) start at zero,
rate one, then `ftAnim_8006EBA4` advances once. Absolute wait 17 precedes
each startup create. At animation exhaustion (714–773), `0x162`/`0x174`
start at zero without the extra advance. Flags `0x212` omit `SkipHit` and
`UpdateCmd`: [clear old slots][clear] and [dispatch fresh commands][dispatch].
Both loops create immediately; the paired report records repeated relative
waits of 12, **no clear** and the extraction frame guard on both. The
[animation wraps][wrap]; key 17 supplies neither a release time nor evidence
of a new create. Loop IASA checks a countdown and B release (1153–1181).

Ground loss and landing (489–546, 1629–1647) carry `cur_anim_frame`
within each pair. `SkipHit` preserves slots and `UpdateCmd` [skips due
fighter commands][seek]. A carried loop can retain different slots and
radii from a fresh destination. Ground ID 0 only targets grounded fighters;
ID 1 targets both and has size operand 1100 on ground versus 1400 in air.
No fresh air loop ID 0 appears. All five phases use bone 57, element 8 and
damage field 1. These are suction volumes; capture callbacks (393–437)
can change motion. No accepted capture, damage, copying or spit follows
from a static overlap alone.

## Verification

The [paired report][report] (`origins.json`, `contexts["4:<motion>"]`)
shows zero extractor offsets. The [tests](https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/eaeb49efc1f01880fd40b75c4f07d50c6168add4/test_inhale_clocks.py)
compare all 72 source rows and 57 poses. In `test_selected_next_keys`,
synthetic `Console.step()` packets supply raw 16–18 for startup and 1–16
for uninterrupted loops. A fixed Fox at X = −8 gives **54** grounded and
**38** airborne phase-selected next-key results. The 16 outer ground-loop
probes reject the airborne target. At X = −24 only ID 0 reaches Fox:
both selected queries reject airborne Fox, but plain CSV lookup returns 3.
From public 1, selected lookup skips missing movement at 2 and returns 3;
from 18 it returns zero, not a prediction across the wrap.

## Recorded versus static samples: 354 and 372 only

The [extractor][pose] samples animation time `local_frame` modulo animation
length. Its [snapshot bounds][bounds] give 17 samples here. A time-zero
create shares key 1 with the time-**one** pose. Static keys 1–17 therefore
correspond to public 2–18. No time-zero pose is present.

The [original CSV][csv] (47202–47237, 47624–47659) matches all 24 fields
of all 72 rows. The [flags][flags] mark only the loops zero-based. The
[recorder][recorder] promotes initial zero to 1, checks the new row's flag
on subsequent input and keeps the first duplicate. For **each** loop slot,
CSV key 1 Y exceeds every static Y by more than 0.00006. Keys 2–17
uniquely match their same-numbered pose within 0.00001; every other Y
differs by more than 0.00017. In the [native whiff](loop-witnesses.md),
the first recorded height matches raw 0 within 0.000008; raw 1 misses by
more than 0.00006. Keep CSV key 1 at public 1 and expose keys 2–17 at
3–18. Do not fill public 2 or create a pose at 1. Animation wrap does not
recreate the slots. Landing retains the air slot. Neither bundled replay
samples Inhale; Slippi sampling and successful capture remain unverified.

[table]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftKirby/ftkirby.c
[inhale]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftKirby/ftkirbyspecialn.c
[clear]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L950-L957
[dispatch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L1263-L1345
[wrap]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L121-L151
[seek]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1393-L1424
[report]: public-frame-verification.md#reproduce
[pose]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef/melee/disc_framedata.py#L621-L649
[bounds]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/d255abefd162cfb63aabe875fb99aec4b62726ef/melee/_subaction.py#L798-L828
[csv]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/c981b48022796b058cb1ca495f057aa20f33c7f6/melee/framedata.csv#L47202-L47237
[flags]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/c981b48022796b058cb1ca495f057aa20f33c7f6/melee/actiondata.csv#L2240-L2255
[recorder]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/c981b48022796b058cb1ca495f057aa20f33c7f6/melee/framedata.py#L702-L837
