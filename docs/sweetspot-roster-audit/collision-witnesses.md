# Link and Zelda collision-pass witnesses

On NTSC-U 1.02, grounded Link replaced IDs 0–2 at animation **14**, not
15 or 16. Zelda's fresh airborne 353→354 entry created and cleared ID 0
**before the first collision pass**. Neither observation warrants a frame
shift or a change to the static resources. These are path-specific results
for [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61),
[#62](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/62) and
[#63](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/63).

## Grounded Spin Attack (6:356)

Both runs entered from standing. Counters 1–7 had no active capsules.
The relative wait at 8 was six, not an absolute wait until 15 or 16.

| Collision-pass counter | Distant tick | Contact run tick | Base damage by ID 0, 1, 2, 3 |
| --- | ---: | ---: | --- |
| 8 | 158 | 228 | 15, 15, 15, 15 |
| 10 | 160 | 230–237 | 15, 15, 15, 15 |
| 13 | 163 | 240 | 15, 15, 15, 15 |
| 14 | 164 | 241 | 5, 5, 5, 15 |
| 41 | 191 | 268 | 5, 5, 5, 15 |
| 42 | 192 | 269 | none |

The near run had 48 negative capsule tests each at 8 and 9, then 14
negative tests at 10 before ID 1 intersected Zelda's hurt slot 2. At tick
230 the intersection and hit-processing calls both returned 1, pending
damage became 15 and Zelda's percent went from 0 to 15. She changed from
action 29 to 86. All 111 calls had `r6=0`; none took the
[forced success branch](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcollision.c#L1875-L1881).
Hitlag repeated counter 10 for seven more passes. ID 3
stayed at 15; the replacement capsules' **effective** damage was about
4.55 after contact, versus 5 on the whiff. Do not overwrite base values
with scaled damage. This does not establish a second hit or priority.

At tick 227 (counter 7), the stationary-sphere estimate for ID 2 returns
8 with Link facing right at (2.7, 0.0001), zero self-speed and airborne
Zelda at (2.325, 4.1301). At tick 228 she was at (1.45, 2.7301). All
12 engine intersection tests for ID 2 failed. A predicted counter is not
confirmation; these data do not isolate movement from hurtbox shape or depth.

All 136 active (counter, ID) pairs matched the grounded, right-facing
catalog pose within 0.001 per coordinate and 0.00001 radius in both runs,
including the 28 repeated slot observations. Compare world X/Y minus root
X/Y and the recorded Z on this plane. This is not a general error bound
for the single-sphere `in_range` model, blended poses or moving defenders.

### First contact on the replacement tick

Two more runs reached collision on tick 234, counter 14, with all four
slots live. Neither had hit previously. In `link-a`, ID 1 intersected
hurt slot 0 and gave **5 damage, 4 hitlag**. In `link-id3-b`, ID 3
intersected hurt slot 10 and gave **15 damage, 8 hitlag**. In each run
the unforced intersection and processing calls both returned 1, pending
damage matched the selected slot, and the late callback showed the new
percent and both fighters' hitlag. Counter 15 arrived on ticks 238 and
242 respectively. The targets differed; this is not a priority test.

## Airborne Farore's Wind (19:352→353→354)

Both runs showed a startup capsule at 10–11 in 352. The
[travel call](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftZelda/ftZd_SpecialHi.c#L524-L526)
requests start 35; the measured travel counter was **34**, speed 0, for
20 passes in 353. No capsule was present. Do not interpret the argument
as a sampled counter, or CSV keys 35–54 as twenty fresh animation steps.

For [fresh reappearance](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftZelda/ftZd_SpecialHi.c#L646-L652)
all of the following happened on **one tick**: 293 distant, 213 near.

1. `Fighter_ChangeMotionState` called the
   [dispatcher](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1321-L1350)
   with raw animation 0, timer 0, speed 1. The prior script counter 34
   at dispatcher entry became 0. The timer became −1. ID 0 was created
   with base damage 4. Relative wait 2 left timer 1.
2. `ftAnim_8006EBA4` advanced animation to 1. A second dispatch reduced
   timer 1 to 0, so clear and disable ran immediately. The next relative
   wait, positioning, collision and late callbacks all saw no capsule.
3. On the near pass Zelda was at (−42.0575, 35.7451) and airborne Link at
   (−40, 32.1701). No reappearance intersection was tested or damage
   accepted. Proximity is not proof of hurtbox overlap. No capsule
appeared through counter 8 near or 11 distant.

In a third run (`zelda-c`) Link jumped two ticks earlier than in `nearZ1`.
At collision on tick 213, the disabled slot's retained local offset and
bone matrix projected to (−38.83067, 42.06579, −0.09636). A vulnerable
endpoint of Link's hurt slot 0 was **3.04791** units away, inside the
**7.812** radius. This comparison uses only clean joint matrices. It
checks placement, not live contact: the slot was disabled before
positioning. No intersection test or damage followed; Link's late
percent and hitlag were zero. The same probes recorded 22 negative
tests during startup. Carried re-entry was not observed.

The [static 4% sample at key 1](zelda-teleport-followup.md) remains valid
script evidence. The historical CSV starts at 2. Neither reports the
two-dispatch sequence. Grounded, carried, interrupted and forced entries
remain outside this result.

## Reproduction and evidence

Run `python -m unittest test_collision_witnesses` from the checkout. The
[reduced fixture](../../test_artifacts/collision_passes.jsonl) contains
223 collision-pass samples and selected command, intersection and damage
records, not ROM bytes or emulator state. No game or network is needed.

- GALE01 revision 2, read-only disc. Headless Linux Dolphin DAP, Null
  video, single CPU thread mode, cheats, Slippi recording and spectator
  disabled. Binary SHA-256 `bfb51eb54a3c7bd4fbe615261247d7a8cdb5cc9e35bc007c0eaece6b0dcc4f46`.
  DAP used a private Unix socket, instruction breakpoints and reads only.
  Each probe's first 16 bytes matched the disc DOL. This is not a whole
  binary match. Controller inputs, not guest memory writes, drove play.
- `tick` is the scene counter at `0x80390CFC`, not the VS clock or an
  animation key. `seq` orders stops within a run. Read fighter motion,
  animation, speed, command timer and script counter at offsets `0x10`,
  `0x894`, `0x89C`, `0x3E4`, `0x3E8`. At
  [collision entry](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftcoll.c#L1639-L1668)
  `0x80078C70`, inspect the **other** fighter's four capsules at `0x914`,
  stride `0x138`. `hits` holds ID, state, base, effective damage; `geom`
  holds ID, group, radius, X, Y, Z. Positions are rounded to 4 decimals,
  geometry to 5. No facing field was captured. The test applies Console's
  conversion to measured counters; these are not recorded Slippi packets.
- Trace entry `8013A764` separately from carried `8013A648`; dispatch
  `80073240`, create `8007121C`, relative wait `8000594C`, clear `800717D8`,
  disable `8007AFF8`, position `8007AE80` and late `8006DA4C`. For the
  [collision call sites](https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftcoll.c#L1866-L1896),
  pair `8000805C` and `80076ED8` with returns `80079104` and `80079138`;
  record slot identities on entry and `r3` on return.
- Offline Versus, P1 Link and P2 Zelda, stage-select byte 18, starts at
  X −40/+40. Tick 150 is the standing input origin. Below, numbers are
  **absolute scene ticks** for controller requests. `N` releases all.
  Stick values are normalized requests. Match the observed action entries
  before comparing counters; do not assume identical pipe latency.

| Run | P1 | P2 |
| --- | --- | --- |
| distant1 | 150 up+B, 153 N | 230 X, 239 up+B, 242 N |
| nearL1 | 150 right, 171 N, 220 up+B, 223 N | 188 left, 213 N |
| nearZ1 | 204 X, 212 N | 150 X, 159 up+B, 162 N, 188 stick (0.03125, 0.5), 197 N |
| link-a | 150 right, 166 left, 172 N, 220 up+B, 223 N | 198 left, 223 N |
| link-id3-b | 150 right, 166 N, 220 up+B, 223 N | 203 left, 228 N |
| zelda-c | 202 X, 210 N | 150 X, 159 up+B, 162 N, 188 stick (0.05625, 0.5), 197 N |

Given the original private logs, run
`python scripts/extract-collision-witnesses.py "$TRACE_DIR" | cmp - test_artifacts/collision_passes.jsonl`.
For the [controlled fixture](../../test_artifacts/controlled_passes.jsonl), run
`python scripts/extract-collision-witnesses.py --controlled "$TRACE_DIR/controlled" | cmp - test_artifacts/controlled_passes.jsonl`.
The reducer retains successful or forced tests, any reappearance tests,
and selected adjacent passes. The original three controlled runs logged
301, 335 and 22 capsule tests respectively, all unforced. Repeats of
`link-a` and `zelda-c` reproduced the same numerical observations.
The reducer reads existing logs, not a live emulator. SHA-256:

| JSONL | SHA-256 |
| --- | --- |
| distant1 | `a211324dcc226455646dcff261205989471939840ea0f99987ebd2c57b88545a` |
| nearL1 | `5e543cd14062d242486f7f8920d45ab5465a1373fdd6b68ebb2e7e4186f739e7` |
| nearZ1 | `06e8877f318de084af8973a36844458833a59df7259bee053b568d289cb07408` |
| link-a | `9095c578a19374fab1c794f115c122c159e7715cbcfcc324f124650096b04d22` |
| link-id3-b | `8aa181c05428eedade6fce7ba69d30b8abb0260f333117d21b8a42eb0b4e8ee9` |
| zelda-c | `2e7091b6b819ea4424b920cbfc0be5160e9bc278b999a2acd7b59aee1191f8b9` |
| controlled_passes | `6f484c4ad75ead6c61bdb6b50a519756afd4c7a3103c5071405246ce5792e5ee` |
