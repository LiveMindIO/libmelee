# Collision-pass witnesses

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
script evidence. Historical CSV key 2 supplies [movement at public 1](zelda-clocks.md#reappearance-movement),
not an enabled slot. Neither source reports the two-dispatch sequence.
Grounded, carried, interrupted and forced entries remain outside this result.

## Loop, landing and tether runs

The [counter fixture](../../test_artifacts/counter_passes.jsonl) contains
600 rapid-jab passes, 43 landing passes, 70 tether passes and eight
article or clear events. The tests apply Console conversion to measured
counters; they do not infer contact from slot activity.

- The [five absolute-wait loops](../hitbox-phases.md#rapid-jab-loops)
  use public keys within the loop. Fox, Falcon, Kirby and Sheik wrapped
  after 36, 40, 20 and 36 ticks. All 600 sets of (ID, base damage)
  match the catalog at raw + 1, including Kirby's public 2. Comparing
  at raw or raw + 2 instead gives 204 or 208 mismatches respectively.
  Kirby's CSV retained inactive raw 0 at key 1 and omitted raw 1. Its first
  predictable active sample is public 3. Falco has script and historical evidence only.
- Landing speed changes **after** raw-zero entry. The table lists
  public keys at collision passes with slots enabled, including repeats.
  Each trace retains all passes before animation time 7. These are
  observations, not a rule that every key is sampled exactly once.

| Motion | Ordinary lag → enabled | L-cancel lag → enabled |
| --- | --- | --- |
| Peach `9:71` | 25 → none | 12 → none |
| Kirby `4:74` | 20 → 1, 2 | 10 → 1 |
| Pikachu `12:72` | 30 → 1 | 15 → 1 |
| Pikachu `12:74` | 40 → 1, 1 | 20 → 1 |

- At `0x802B7C18` and `0x802A2BA4` the grapple and hook callbacks
  ran at Samus raw 1 and Link raw 5. Link's script cleared both slots
  at raw 18 before the hook disable. Samus's grapple disabled both
  at raw 26 (return address `0x802BA9E8`); the script cleared an empty
  set at 28. The [recorded slots](../hitbox-phases.md#tether-aerials)
  are not a guaranteed duration.
- At tick 169, Samus's root X was 40 and ID 0 was at X=30.93037.
  Its X offset is already negative in the CSV. Starting from tick 168
  at public 9, model a left-facing airborne attacker with zero horizontal
  speed and vertical speed equal to the observed delta plus gravity.
  Place a stationary airborne Fox's sphere at the measured XY. Legacy
  `in_range` returns 0 there and 10 at the reflected X=49.06963.
  The fixture has no facing field; this test supplies the left-facing
  setup explicitly. It characterizes a [direction error](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/63),
  not a new offset, an engine hit or a reason to rewrite geometry.

Use the setup below. Requests use absolute scene ticks. `A×41` means
press A at 150, 154, …, 310 and release two ticks after each press.
For all four landing runs, both ports request X at 150 and neutral at 152.
Release each C-stick request after three ticks and each L after two.

| Run | P1 | P2 |
| --- | --- | --- |
| rapid2 | Fox A×41 | Falcon A×41 |
| sheik3 | Kirby A×41 | Sheik A×41 |
| landing3 / landing5 | Peach 168 C-right; only in landing5: 193 L | Kirby 165 C-down; only in landing5: 187 L |
| pikaland4 / pikaland5 | Pikachu 165 C-left; only in pikaland5: 182 L | Pikachu 165 C-down; only in pikaland5: 180 L |
| tether4 | Link 150 X, 159 Z, 162 N | Samus 150 X, 159 Z, 162 N |

Reproduce from the seven complete logs with
`python scripts/extract-collision-witnesses.py --counters "$TRACE_DIR/counters" | cmp - test_artifacts/counter_passes.jsonl`.
Reduced SHA-256: `71931f0af17e85ac30840aae443f46db386a5922eb1e5697a6d6a10cea93ff86`.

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
