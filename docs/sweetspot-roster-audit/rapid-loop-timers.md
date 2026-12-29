# Rapid-jab timers at entry and wrap

**Mewtwo and Game & Watch start each pulse one tick later after script
resumption.** The five absolute-wait controls keep their timing. These are
static predictions for uninterrupted unit-rate playback on GALE01 revision 2,
for [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61) and
[#72](https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/72).

## Two clocks

Elapsed tick `t` starts at zero on entry to the loop motion or resumption
after opcode 8. For these seven scripts, `raw = t % animation_period`.
All seven `actiondata.csv` entries have `zeroindex=True`, so the predicted
public counter is `raw + 1`. One script traversal runs until the next
resumption. Ordinary animation wraps can occur **inside** it.

- **Mewtwo `16:48`**: one 51-tick period per traversal. IDs 0 and 1,
  base 2 each, for one tick. Fresh public keys **6, 13, 20, 27, 34, 41, 48**;
  resumed **7, 14, 21, 28, 35, 42, 49**. At public 6, the answer depends
  on whether the motion just started or the script resumed.
- **Game & Watch `24:343`**: six 12-tick periods per traversal, 72 ticks
  total. IDs 0, 1 and 2, base 3 each, for three ticks. Fresh elapsed starts
  **5, 14, 23, 32, 41, 50, 59**; resumed **6, 15, 24, 33, 42, 51, 60**.
  The fresh pulse at `t=23` survives the wrap: public **12, 1, 2**. The
  following table includes every active public key, grouped by period.

| Period within traversal | Fresh | Resumed |
| ---: | --- | --- |
| 1 | 6–8 | 7–9 |
| 2 | 3–5, 12 | 4–6 |
| 3 | 1–2, 9–11 | 1–3, 10–12 |
| 4 | 6–8 | 7–9 |
| 5 | 3–5, 12 | 4–6 |
| 6 | 1–2 | 1–3 |

The [five controls](../hitbox-phases.md#rapid-jab-loops) each have one
period per traversal and two-tick pulses, base 1 per ID:

| Motion | Period | IDs | Public starts, fresh and resumed |
| --- | ---: | --- | --- |
| Fox `1:48`, Falco `22:48` | 36 | 0, 1, 2 | 3, 10, 17, 24, 31 |
| Captain Falcon `2:48` | 40 | 0, 1 | 5, 13, 21, 29, 36 |
| Kirby `4:48` | 20 | 0, 1 | 2, 6, 10, 14, 18 |
| Sheik `7:48` | 36 | 0, 1, 2 | 3, 9, 15, 21, 27, 33 |

## Why the first wait matters

1. [Common 47→48][common] and [Game & Watch 342→343][gw] enter DAT 50
   at speed 1, start 0. Startup advances immediately; loop entry has no
   extra advance. [Motion initialization][entry] sets the timer to zero.
   The [dispatcher][dispatch] subtracts one **before** executing commands,
   so the first timer is −1. Execute while nonpositive, including commands
   following an expired wait. Sample slots only after dispatch.
2. [Opcode 1][commands] adds its operand. Relative 6 leaves 5 on fresh
   entry. A counted loop repeats seven times: wait 6, create, wait 1
   (Mewtwo) or 3 (Game & Watch), clear and set `throw_flags_b3`.
   Later waits start at timer zero. **Opcode 2** replaces the timer with
   `operand − raw`, erasing the entry difference on all five controls.
3. [Animation wraps][animation] at its endpoint. The seven DAT records
   set the loop bit and clear the [frame accumulation bit][carry]. Positive
   waits keep counting down across raw zero. **Opcode 8** advances the
   command pointer, stores `F32_MAX`, and ends this dispatch. Subsequent
   dispatches skip subtraction and stay suspended while `raw >= 1`.
   At the next raw zero the timer becomes `−raw = 0`. The saved command
   runs immediately. **Opcode 7** jumps to the original entry without
   resetting the timer. Relative 6 now leaves 6.

Offsets below are hexadecimal **DAT file offsets**, including the `0x20`
header. Suspension ticks are elapsed within each traversal. Every final
clear runs on the suspension tick; no slots remain.

| Fighter | Opcode 8 | Resume path → entry | Suspend tick fresh / resumed |
| --- | --- | --- | --- |
| Fox | `46ac` | `46b0` → `4670` | 32 / 32 |
| Captain Falcon | `4770` | `4774` → `4730` | 37 / 37 |
| Kirby | `8374` | `8378` (20), `837c` → `82cc` | 19 / 19 |
| Sheik | `4234` | `4238` → `4210` | 34 / 34 |
| Mewtwo | `440c` | `4410` → `43e0` | 48 / 49 |
| Falco | `47c4` | `47c8` → `4788` | 32 / 32 |
| Game & Watch | `4944` | `4948` → `4924` | 62 / 63 |

Kirby's extra [opcode 20, operand 0][flag] sets `throw_flags_b3` on
resumed tick 0 before the jump. The other occurrences are at ticks 7
and 15. This adds an opportunity for the [animation callback][common] to
end the loop after [command processing][order]. The table assumes continued
input and no exit, item pickup, interruption, rate change or hitlag.

## Reproduce

From this checkout, set `EXTRACTOR` to a clean
`d255abefd162cfb63aabe875fb99aec4b62726ef` checkout and `ISO` to the
local read-only NTSC-U 1.02 disc image:

```sh
PYTHONPATH="$EXTRACTOR" python -B scripts/audit-rapid-loops.py "$ISO"
```

The [verifier](../../scripts/audit-rapid-loops.py) reads the DOL motion
mapping and FigaTree length. It uses the extractor's ordered calls and
counted loops through opcode 8, then decodes again from the next word.
It checks the relocated jump target and the entire repeated command order.
The timer replay ignores extractor timestamps and snapshots. Output lists
`wait=opcode:operand`, opcode 20 ticks, `(ID, base damage)` pairs, elapsed
active ticks and public keys by period. SHA-256 of stdout with LF endings:
`cb295b5f4f08b07ca1d20aa3ba1f122e5263a588113fc98e8125ed389ab04dd6`.
The script pins the SHA-256 of concatenated binary member digests (fighter
DAT then AJ per fighter in numeric order). It writes no disc data.

The verifier compares every `(elapsed tick, ID, base damage)` with the
packaged catalog after replay. Stored keys equal fresh elapsed ticks for
the controls and Mewtwo (generator adjustment −1 for Mewtwo). Game &
Watch's stored keys equal **fresh elapsed + 1**, reaching 62; his public
counter wraps at 12. The historical CSV covers only keys 1–11 for him,
active at 5–7. No single public-key offset describes both traversals.

## Native whiffs

The [offline roster profile](public-frame-verification.md#offline-roster-profile)
recorded fresh entry, animation wraps and script resumption for both
relative waits. Both players requested A every four ticks from 150 to
342, releasing two ticks after each request.

| Motion | Collision ticks | Passes | Complete traversals + partial ticks | Enabled passes | Slot samples |
| --- | --- | ---: | --- | ---: | ---: |
| `16:48` | 169–356 | 188 | 3 + 35 | 26 | 52 |
| `24:343` | 161–358 | 198 | 2 + 54 | 60 | 180 |

All 386 raw counters, enabled ID sets and base damages agree with the
replay above. Both enter at raw 0 with timer 5. At Mewtwo tick 220 and
Game & Watch tick 233 the timer is **6** at raw 0. In contrast, Game &
Watch tick 185 has timer 2 at raw 0 and all three slots still enabled.
An animation wrap alone does not identify a resumption.

The [fixture](../../test_artifacts/relative_passes.jsonl) records dispatch,
relative waits and collision order. Command offsets are relative to the
first loop dispatch. The [disc-free check](../../test_relative_witnesses.py)
compares every enabled ID and base damage with the catalog. For zero-based
tick `t` within a traversal, use key `t` for Mewtwo and `t + 1` for Game &
Watch. Subtract one on resumed traversals. This comparison requires known
entry and uninterrupted unit-rate progression. It does not remap CSV
movement or predict contact from `action_frame` alone.

Replaying only the fresh traversal
misclassifies 38 Mewtwo and 26 Game & Watch passes. Using the first
observation at each raw counter instead misses 38 and 73 respectively.
The capture includes both final clears before exit, outside the loop
collision counts above. A [separate Slippi recording](public-frame-verification.md#separate-slippi-recordings)
matches the late counters across the whole input window.

The [prediction controls](../../test_relative_witnesses.py) use a stationary
target at the first stored X of each selected phase, not observed damage.

- Mewtwo: for all 26 pulse starts × two slots, `in_range` returns the stored
  key `k = 5, 12, …, 47` from public `k−1`. The observed start is `k+1`
  fresh or `k+2` resumed. From its actual predecessor, selecting that phase
  returns zero even though the movement key exists.
- Game & Watch: at elapsed ticks 4, 16, 40, 76 and 88 the public counter
  advances 5 → 6. The next pass creates pulse one, has no slots, creates
  pulse five, has no slots or continues pulse two, respectively. Selecting
  the first phase returns 6 in all five cases. Selecting the fifth returns
  zero: it starts at key 42 and movement ends at 11.

The [600 earlier passes](collision-witnesses.md#loop-landing-and-tether-runs)
cover four absolute-wait controls. None of these whiffs establishes
pose accuracy, article behavior, intersection or accepted damage.

[common]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/ftCo_Attack100.c#L147-L239
[gw]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftGameWatch/ftGw_Attack100.c#L22-L83
[entry]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L1217-L1345
[dispatch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1321-L1350
[commands]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L19-L82
[animation]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L91-L151
[carry]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftanim.c#L370-L425
[flag]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L478-L491
[order]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L1681-L1692
