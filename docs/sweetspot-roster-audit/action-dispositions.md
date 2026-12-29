# Action dispositions for [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61)

**Open.** This ledger covers all 1,592 historical CSV contexts at
[c7bb870](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/c7bb870f03cfbc0837d03aefb92e7d9725749805).
Each row records the package decision and the evidence still needed.
Links point to review families or the [inventory](public-frame-verification.md#remaining-inventory).
They do not certify a live path. Preserve raw keys, signatures and sampled poses.

bone139: 9, differ: 37, equal: 743, neither: 773, poses: 10, slots: 19, untimed: 1.

## How to triage a row

`Disposition` selects one review priority; read it alongside all limits.
`sentinel` excludes a timed claim. `provisional` needs recorder provenance.
`history` requires entry or traversal state to distinguish slot histories.
`copy only` cannot establish recruitment. `sampled` marks selected
[entry](normal-frame-origins.md#collision-witnesses) and
[collision](collision-witnesses.md) controls only: Yoshi neutral air,
grounded Link, fresh airborne Zelda, Samus forward air, Falcon activation,
Peach jab 2 and Peach/Zelda grabs. Check other paths independently.
`fresh model` limits the claim to the normal-window fixture. `one source`
requires the missing activity evidence. `inventory` makes no fighter-slot
claim. `compare` retains the packaged decision pending path-specific review.
This conservative classification does not count all available witnesses.

- `equal` and `differ` compare public active key sets. Check fresh entry,
  command order and adjacent inactive ticks independently. Equal sets can
  share the same error. For differences inspect missing rows, activation
  ownership, rate and transfer before considering a shift.
- `poses` lacks recorded active fighter slots. `slots` lacks catalog poses.
  Check the missing side independently. `bone139` records an explicit
  [tether extraction failure](public-frame-verification.md#tether-aerials).
  `neither` has no active fighter slots or poses; movement, projectile or
  IASA data may still exist. Leave timing open without entry evidence.
  `untimed` is Yoshi GuardHold: retain raw -1 outside timed segments.
- `DAT/gen` gives the DAT action index and extractor offset already applied
  to the catalog. A = animation loop, T = animation timer, S = script loop,
  G = extraction frame guard. Check repeated visits separately.
- `Console` is the historical increment (1 or 0; ? absent, defaults to 0).
  `>1` or `>0` overrides it. `Raw` is the first raw counter only for the
  [581 fresh unit-rate paths](../../test_artifacts/normal_windows.csv).
  Never clamp wraps, negative sentinels or fractional throw counters.
- `CSV/first` gives historical min:max and first positive public sample.
  `Δ row/pose` gives independent CSV and catalog translations; +0 preserves
  keys. `gap2` overrides CSV key 1 to public 1 and omits 2 (83 contexts).
  `first?` leaves CSV 1 at public 2 provisionally (47); `second?` leaves
  full-charge CSV 2 at public 3 provisionally (two). Seek historical
  [recorder evidence](public-frame-verification.md#provisional-first-rows).
- Slots and poses list inclusive public keys. A dash means absent here.
  Missing rows cannot prove a clear. The [26 prediction exceptions](public-frame-verification.md#remaining-inventory)
  comprise `entry` (10 without poses past 1), `no-row` (12 without movement
  at any future pose), `package` (three copied follower probes) and 16:48.
  `frozen` marks five synthetic next-key probes. `copy` marks Nana's
  [copied rows](climber-clocks.md); recruited 359/360 need separate traces.
  `history` requires [traversal state](rapid-loop-timers.md): Mewtwo 16:48
  predicts 5 from 4 but opens at 6 fresh or 7 resumed. `carry?` marks
  [Zelda re-entry](zelda-clocks.md) without a carried collision trace. `geometry` flags the
  [Samus pose discrepancy](normal-frame-origins.md#aerial-clocks-and-the-samus-pose-discrepancy).
  Tags overlap and are selective. Untagged rows still require path review.

Keep [offline prediction](public-frame-verification.md#remaining-inventory),
collision enablement, accepted damage and
[#325 consumer verification](https://git.jacoby6000.com/LiveMindIO/super-slop-bots/issues/325)
separate. Console-only contexts outside the CSV are excluded.

## Reproduce

Build [paired origins.json](public-frame-verification.md#reproduce) with the disc report.
The [renderer](../../scripts/action_dispositions.py) pins the sorted contexts and
CSV-scoped Console overrides (SHA-256 `2a0b68f1a885595a2fe4dc6ea27dd76343951954ea47ad5306d9809b0ce1ac7f`).
Review changed inputs before updating the pin. Replay lists do not enter it.

```sh
python scripts/action_dispositions.py origins.json | cmp - docs/sweetspot-roster-audit/action-dispositions.md
python -m unittest test_action_dispositions
```

## Fighter:motion (internal IDs)

| Context | Activity | DAT/gen | Console | Raw | CSV/first | Δ row/pose | Slots | Poses | Disposition | Limits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [0:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:15/1 | +0/+0 | 2-3 | 2-3 | fresh model | - |
| [0:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:17/2 | +1/+1 | 3-4 | 3-4 | provisional | first? |
| [0:46](normal-frame-origins.md) | equal | 48/+0 | 1 | 0 | 1:21/2 | +1/+1 | 5-9 | 5-9 | provisional | first? |
| [0:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:32/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [0:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:32/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [0:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:32/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [0:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:30/1 | +0/+0 | 4-12 | 4-12 | fresh model | - |
| [0:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:34/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [0:58](normal-frame-origins.md) | equal | 60/+0 | 0 | 1 | 1:41/1 | +0/+0 | 12-16 | 12-16 | fresh model | - |
| [0:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:41/1 | +0/+0 | 12-16 | 12-16 | fresh model | - |
| [0:62](normal-frame-origins.md) | equal | 64/+0 | 0 | 1 | 1:41/1 | +0/+0 | 12-16 | 12-16 | fresh model | - |
| [0:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:39/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [0:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:37/1 | +0/+0 | 5-6,14 | 5-6,14 | fresh model | - |
| [0:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:45/1 | +0/+0 | 3-32 | 3-32 | fresh model | - |
| [0:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:74/1 | +0/+0 | 18-22 | 18-22 | fresh model | - |
| [0:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:28/1 | +0/+0 | 6-17 | 6-17 | fresh model | - |
| [0:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:33/1 | +0/+0 | 4-9 | 4-9 | fresh model | - |
| [0:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:38/1 | +0/+0 | 10-11,13-14,16-17,19-20,22-23,25-26,28-29 | 10-11,13-14,16-17,19-20,22-23,25-26,28-29 | fresh model | - |
| [0:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [0:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [0:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,24-25 | 20-21,24-25 | fresh model | - |
| [0:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [0:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [0:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [0:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,25-26 | 19-20,25-26 | fresh model | - |
| [0:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [0:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [0:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [0:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [0:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [0:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:56/1 | +0/+0 | - | - | inventory | - |
| [0:208](public-frame-verification.md) | neither | 289/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [0:210](public-frame-verification.md) | neither | 291/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [0:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:119/1 | +0/+0 | - | - | inventory | - |
| [0:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [0:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-12 | 11-12 | fresh model | gap2 |
| [0:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [0:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [0:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [0:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [0:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [0:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 40-44 | 40-44 | fresh model | - |
| [0:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 24-36 | 24-36 | fresh model | - |
| [0:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [0:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [0:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:179/1 | +0/+0 | - | - | inventory | - |
| [0:343](public-frame-verification.md) | neither | 295/+0 | 0 | - | 1:43/1 | +0/+0 | - | - | inventory | - |
| [0:344](public-frame-verification.md) | neither | 296/+0 | 0 | - | 1:43/1 | +0/+0 | - | - | inventory | - |
| [0:345](plumber-clocks.md) | equal | 297/+0 | 0 | - | 1:35/1 | +0/+0 | 12-14 | 12-14 | compare | - |
| [0:346](plumber-clocks.md) | equal | 298/+0 | 0 | - | 1:35/1 | +0/+0 | 12-14 | 12-14 | compare | - |
| [0:347](plumber-clocks.md) | equal | 299/+0 | 0 | - | 1:37/1 | +0/+0 | 3-24 | 3-24 | compare | - |
| [0:348](plumber-clocks.md) | equal | 300/+0 | 0 | - | 1:37/1 | +0/+0 | 3-24 | 3-24 | compare | - |
| [0:349](plumber-clocks.md) | differ | 301/+0 | 0 | - | 10:79/10 | +0/+0 | 12-13,15-16,18-19,21-22,24-25,27-28,38-39 | 8-9,12-13,15-16,18-19,21-22,24-25,27-28,38-39 | compare | - |
| [0:350](plumber-clocks.md) | equal | 302/+0 | 0 | - | 1:79/1 | +0/+0 | 8-9,12-13,15-16,18-19,21-22,24-25,27-28,38-39 | 8-9,12-13,15-16,18-19,21-22,24-25,27-28,38-39 | compare | - |
| [1:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:17/1 | +0/+0 | 2-3 | 2-3 | fresh model | - |
| [1:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:19/1 | +1/+1 | 3-4 | 3-4 | fresh model | gap2 |
| [1:48](rapid-loop-timers.md) | equal | 50/+0AT | 1 | - | 1:35/1 | +1/+1 | 3-4,10-11,17-18,24-25,31-32 | 3-4,10-11,17-18,24-25,31-32 | compare | gap2 |
| [1:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:39/1 | +0/+0 | 4-17 | 4-17 | fresh model | - |
| [1:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:26/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [1:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:26/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [1:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:26/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [1:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:23/1 | +0/+0 | 5-11 | 5-11 | fresh model | - |
| [1:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:29/1 | +0/+0 | 7-9 | 7-9 | fresh model | - |
| [1:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:39/1 | +0/+0 | 12-22 | 12-22 | fresh model | - |
| [1:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:41/1 | +0/+0 | 7-17 | 7-17 | fresh model | - |
| [1:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-10 | 6-10 | fresh model | - |
| [1:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 4-31 | 4-31 | fresh model | - |
| [1:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:59/1 | +0/+0 | 6-8,16-18,24-26,33-35,43-45 | 6-8,16-18,24-26,33-35,43-45 | fresh model | - |
| [1:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 4-19 | 4-19 | fresh model | - |
| [1:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 8-9,11-14 | 8-9,11-14 | fresh model | - |
| [1:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:49/1 | +0/+0 | 5-6,8-9,11-12,14-15,17-18,20-21,23-24 | 5-6,8-9,11-12,14-15,17-18,20-21,23-24 | fresh model | - |
| [1:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [1:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [1:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 17-19,24-26 | 17-19,24-26 | fresh model | - |
| [1:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [1:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [1:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [1:194](public-frame-verification.md) | neither | 194/+0 | ?>1 | - | 1:30/1 | +0/+0 | - | - | inventory | - |
| [1:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,25-26 | 19-20,25-26 | fresh model | - |
| [1:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [1:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [1:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [1:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [1:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [1:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [1:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [1:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [1:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/1 | +1/+1 | 7-8 | 7-8 | fresh model | gap2 |
| [1:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 12-13 | 12-13 | fresh model | gap2 |
| [1:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [1:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [1:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [1:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [1:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [1:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 57-59 | 57-59 | fresh model | - |
| [1:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 25-34 | 25-34 | fresh model | - |
| [1:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [1:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [1:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:109/1 | +0/+0 | - | - | inventory | - |
| [1:341](public-frame-verification.md) | neither | 295/+0 | 0 | - | 1:6/1 | +0/+0 | - | - | inventory | - |
| [1:342](public-frame-verification.md) | neither | 296/+0 | 1 | - | 1:10/1 | +0/+0 | - | - | inventory | - |
| [1:343](public-frame-verification.md) | neither | 297/+0 | 1 | - | 1:24/1 | +0/+0 | - | - | inventory | - |
| [1:344](public-frame-verification.md) | neither | 298/+0 | 0 | - | 1:4/1 | +0/+0 | - | - | inventory | - |
| [1:345](public-frame-verification.md) | neither | 299/+0 | 1 | - | 1:10/1 | +0/+0 | - | - | inventory | - |
| [1:346](public-frame-verification.md) | neither | 300/+0 | 1 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [1:347](public-frame-verification.md) | neither | 301/+0 | 0 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [1:348](public-frame-verification.md) | slots | 302/+0 | 1 | - | 1:4/1 | +0/+0 | 3-4 | - | one source | - |
| [1:349](public-frame-verification.md) | slots | 303/+0 | 1 | - | 1:40/1 | +0/+0 | 1-2 | - | one source | - |
| [1:350](public-frame-verification.md) | neither | 304/+0 | 0 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [1:351](public-frame-verification.md) | slots | 305/+0 | 1 | - | 1:4/1 | +0/+0 | 3-4 | - | one source | - |
| [1:352](public-frame-verification.md) | slots | 306/+0 | 1 | - | 1:40/1 | +0/+0 | 1-2 | - | one source | - |
| [1:353](space-animal-clocks.md) | equal | 307/+0 | 0 | - | 1:42/1 | +0/+0 | 20,22,24,26,28,30,32 | 20,22,24,26,28,30,32 | compare | - |
| [1:354](space-animal-clocks.md) | equal | 308/+0 | 0 | - | 1:42/1 | +0/+0 | 20,22,24,26,28,30,32 | 20,22,24,26,28,30,32 | compare | - |
| [1:356](space-animal-clocks.md) | differ | 309/+0T | 1 | - | 1:29/1 | +1/+1 | 1,3-30 | 2-30 | compare | gap2 |
| [1:360](space-animal-clocks.md) | equal | 313/+0 | 0 | - | 1:3/1 | +0/+0 | 1 | 1 | compare | entry |
| [1:365](space-animal-clocks.md) | equal | 317/+0 | 0 | - | 1:3/1 | +0/+0 | 1 | 1 | compare | entry |
| [2:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:21/1 | +0/+0 | 3-5 | 3-5 | fresh model | - |
| [2:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:19/1 | +1/+1 | 5-7 | 5-7 | fresh model | gap2 |
| [2:46](normal-frame-origins.md) | equal | 48/+0 | 1 | 0 | 1:11/1 | +1/+1 | 6-12 | 6-12 | fresh model | gap2 |
| [2:48](rapid-loop-timers.md) | equal | 50/+0AT | 1 | - | 1:39/1 | +1/+1 | 5-6,13-14,21-22,29-30,36-37 | 5-6,13-14,21-22,29-30,36-37 | compare | gap2 |
| [2:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:39/1 | +0/+0 | 7-16 | 7-16 | fresh model | - |
| [2:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [2:52](normal-frame-origins.md) | equal | 54/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [2:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [2:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [2:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:39/1 | +0/+0 | 17-21 | 17-21 | fresh model | - |
| [2:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:35/1 | +0/+0 | 10-15 | 10-15 | fresh model | - |
| [2:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:64/1 | +0/+0 | 18-21 | 18-21 | fresh model | - |
| [2:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:54/1 | +0/+0 | 21-22,27-28 | 21-22,27-28 | fresh model | - |
| [2:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-22,29-32 | 19-22,29-32 | fresh model | - |
| [2:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:44/1 | +0/+0 | 7-12,20-29 | 7-12,20-29 | fresh model | - |
| [2:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:39/1 | +0/+0 | 14-30 | 14-30 | fresh model | - |
| [2:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:35/1 | +0/+0 | 10-17 | 10-17 | fresh model | - |
| [2:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:33/1 | +0/+0 | 6-13 | 6-13 | fresh model | - |
| [2:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:44/1 | +0/+0 | 16-20 | 16-20 | fresh model | - |
| [2:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [2:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [2:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,28-29 | 19-20,28-29 | fresh model | - |
| [2:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [2:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [2:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,26-27 | 20-21,26-27 | fresh model | - |
| [2:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [2:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [2:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [2:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [2:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [2:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:42/1 | +0/+0 | - | - | inventory | - |
| [2:208](public-frame-verification.md) | neither | 289/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [2:210](public-frame-verification.md) | neither | 291/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [2:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/1 | +1/+1 | 7-8 | 7-8 | fresh model | gap2 |
| [2:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-12 | 11-12 | fresh model | gap2 |
| [2:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [2:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [2:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [2:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:58/1 | +0/+0 | - | - | inventory | - |
| [2:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [2:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:68/1 | +0/+0 | 37-40 | 37-40 | fresh model | - |
| [2:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 24-29 | 24-29 | fresh model | - |
| [2:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:78/1 | +0/+0 | - | - | inventory | - |
| [2:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:48/1 | +0/+0 | - | - | inventory | - |
| [2:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [2:265](public-frame-verification.md) | neither | 240/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [2:347](falcon-clocks.md) | equal | 301/+0 | 0 | - | 1:99/1 | +0/+0 | 52-56 | 52-56 | compare | - |
| [2:348](falcon-clocks.md) | equal | 302/+0 | 0 | - | 1:99/1 | +0/+0 | 52-56 | 52-56 | compare | - |
| [2:349](falcon-clocks.md) | differ | 303/+0 | 0 | - | 1:79/1 | +0/+0 | 15-34 | 15-79 | compare | - |
| [2:350](branch-frame-origins.md) | equal | 304/+0 | ?>1 | - | 1:24/1 | +1/+1 | 4-8 | 4-8 | sampled | gap2 |
| [2:351](falcon-clocks.md) | differ | 305/+0 | 0 | - | 1:74/1 | +0/+0 | 18-74 | 18-79 | compare | - |
| [2:353](falcon-clocks.md) | equal | 307/+0 | 0 | - | 1:64/1 | +0/+0 | 13-33 | 13-33 | compare | - |
| [2:354](falcon-clocks.md) | equal | 308/+0 | 0 | - | 1:64/1 | +0/+0 | 13-33 | 13-33 | compare | - |
| [2:357](falcon-clocks.md) | equal | 311/+0 | 0 | - | 1:39/1 | +0/+0 | 14-32 | 14-32 | compare | - |
| [2:359](falcon-clocks.md) | equal | 313/+0 | 0 | - | 1:29/1 | +0/+0 | 15-29 | 15-29 | compare | - |
| [3:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:24/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [3:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:33/2 | +1/+1 | 5-11 | 5-11 | provisional | first? |
| [3:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:33/1 | +0/+0 | 8-11 | 8-11 | fresh model | - |
| [3:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:33/1 | +0/+0 | 8-11 | 8-11 | fresh model | - |
| [3:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:33/1 | +0/+0 | 8-11 | 8-11 | fresh model | - |
| [3:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:39/1 | +0/+0 | 6-11 | 6-11 | fresh model | - |
| [3:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:22/1 | +0/+0 | 6-9 | 6-9 | fresh model | - |
| [3:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:54/1 | +0/+0 | 22-23 | 22-23 | fresh model | - |
| [3:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:53/1 | +0/+0 | 14-16 | 14-16 | fresh model | - |
| [3:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:55/1 | +0/+0 | 10-13 | 10-13 | fresh model | - |
| [3:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:43/1 | +0/+0 | 10-26 | 10-26 | fresh model | - |
| [3:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:59/1 | +0/+0 | 25-29 | 25-29 | fresh model | - |
| [3:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 7-15 | 7-15 | fresh model | - |
| [3:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:44/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [3:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:54/1 | +0/+0 | 18-23 | 18-23 | fresh model | - |
| [3:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [3:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [3:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-7,18-19 | 6-7,18-19 | fresh model | - |
| [3:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [3:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [3:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [3:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,24-25 | 19-20,24-25 | fresh model | - |
| [3:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [3:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [3:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [3:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [3:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [3:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:51/1 | +0/+0 | - | - | inventory | - |
| [3:208](public-frame-verification.md) | neither | 289/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [3:210](public-frame-verification.md) | neither | 291/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [3:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:159/1 | +0/+0 | - | - | inventory | - |
| [3:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 8-9 | 8-9 | provisional | first? |
| [3:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:49/1 | +1/+1 | 10-11 | 10-11 | fresh model | gap2 |
| [3:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [3:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [3:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [3:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [3:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [3:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 37-49 | 37-49 | fresh model | - |
| [3:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 9-16 | 9-16 | fresh model | - |
| [3:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [3:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [3:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [3:369](special-witnesses.md) | neither | 319/+0 | ? | - | 1:7/1 | +0/+0 | - | - | inventory | - |
| [3:370](special-witnesses.md) | neither | 320/+0AT | ?>1 | - | 1:11/1 | +0/+0 | - | - | inventory | - |
| [3:372](dk-clocks.md) | equal | 322/+0 | ? | - | 1:44/1 | +0/+0 | 17-21 | 17-21 | compare | - |
| [3:373](dk-clocks.md) | equal | 323/+0 | ? | - | 1:44/1 | +0/+0 | 17-21 | 17-21 | compare | - |
| [3:374](special-witnesses.md) | neither | 324/+0 | ? | - | 1:7/1 | +0/+0 | - | - | inventory | - |
| [3:375](special-witnesses.md) | neither | 325/+0AT | ?>1 | - | 1:11/1 | +1/+0 | - | - | inventory | gap2 |
| [3:377](dk-clocks.md) | equal | 327/+0 | ? | - | 1:43/1 | +0/+0 | 17-21 | 17-21 | compare | - |
| [3:378](dk-clocks.md) | equal | 328/+0 | ? | - | 1:44/1 | +0/+0 | 17-21 | 17-21 | compare | - |
| [3:379](dk-clocks.md) | equal | 329/+0 | 0 | - | 1:59/1 | +0/+0 | 20-21 | 20-21 | compare | - |
| [3:380](dk-clocks.md) | equal | 330/+0 | 0 | - | 1:59/1 | +0/+0 | 20-21 | 20-21 | compare | - |
| [3:381](dk-clocks.md) | equal | 331/+0 | 0 | - | 1:84/1 | +0/+0 | 3-5,19-58 | 3-5,19-58 | compare | - |
| [3:382](dk-clocks.md) | differ | 332/+0 | 0 | - | 1:81/1 | +0/+0 | 2-5,11-66 | 3-5,11-66 | compare | - |
| [3:383](public-frame-verification.md) | neither | 333/+0 | 0 | - | 1:13/1 | +0/+0 | - | - | inventory | - |
| [3:384](hand-slap-witnesses.md) | equal | 334/+0 | 1 | - | 1:26/2 | +1/+1 | 6-7,17-18 | 6-7,17-18 | provisional | first? |
| [3:385](public-frame-verification.md) | neither | 335/+0 | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [4:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:17/1 | +0/+0 | 3-4 | 3-4 | fresh model | - |
| [4:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:19/2 | +1/+1 | 3-4 | 3-4 | provisional | first? |
| [4:48](rapid-loop-timers.md) | differ | 50/+0AT | 1 | - | 1:19/1 | +1/+1 | 3,6-7,10-11,14-15,18-19 | 2-3,6-7,10-11,14-15,18-19 | compare | gap2 |
| [4:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:27/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [4:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:27/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [4:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:32/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [4:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:23/1 | +0/+0 | 4-7 | 4-7 | fresh model | - |
| [4:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:29/1 | +0/+0 | 4-7 | 4-7 | fresh model | - |
| [4:58](normal-frame-origins.md) | equal | 60/+0 | 0 | 1 | 1:49/1 | +0/+0 | 13-21 | 13-21 | fresh model | - |
| [4:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:49/1 | +0/+0 | 13-21 | 13-21 | fresh model | - |
| [4:62](normal-frame-origins.md) | equal | 64/+0 | 0 | 1 | 1:49/1 | +0/+0 | 13-21 | 13-21 | fresh model | - |
| [4:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:49/1 | +0/+0 | 13-23 | 13-23 | fresh model | - |
| [4:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:55/1 | +0/+0 | 7-22 | 7-22 | fresh model | - |
| [4:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:74/1 | +0/+0 | 10-34 | 10-34 | fresh model | - |
| [4:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:49/1 | +0/+0 | 10-11,17-18,25-26 | 10-11,17-18,25-26 | fresh model | - |
| [4:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:43/1 | +0/+0 | 6-20 | 6-20 | fresh model | - |
| [4:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 11-13 | 11-13 | fresh model | - |
| [4:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:59/1 | +0/+0 | 18-19,21-22,24-25,27-28,30-31,33-34 | 18-19,21-22,24-25,27-28,30-31,33-34 | fresh model | - |
| [4:74](landing-clocks.md) | differ | 77/+0 | 1 | - | 1:28/1 | +0/+0 | 1 | 1-2 | compare | no-row |
| [4:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [4:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [4:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,24-25 | 19-20,24-25 | fresh model | - |
| [4:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [4:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [4:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [4:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,24,26-27 | 20-21,24,26-27 | fresh model | - |
| [4:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [4:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [4:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [4:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [4:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [4:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:64/1 | +0/+0 | - | - | inventory | - |
| [4:208](public-frame-verification.md) | neither | 289/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [4:210](public-frame-verification.md) | neither | 291/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [4:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [4:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [4:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-12 | 11-12 | fresh model | gap2 |
| [4:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [4:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [4:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [4:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [4:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:33/1 | +0/+0 | - | - | inventory | - |
| [4:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 43-59 | 43-59 | fresh model | - |
| [4:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 19-23 | 19-23 | fresh model | - |
| [4:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [4:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [4:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [4:265](public-frame-verification.md) | neither | 240/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [4:341](public-frame-verification.md) | neither | 295/+0 | 1 | - | 1:40/1 | +0/+0 | - | - | inventory | - |
| [4:342](public-frame-verification.md) | neither | 296/+0 | 1 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [4:343](public-frame-verification.md) | neither | 297/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [4:344](public-frame-verification.md) | neither | 298/+0 | 1 | - | 1:21/1 | +0/+0 | - | - | inventory | - |
| [4:351](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:63/1 | +0/+0 | 9-43 | 9-43 | fresh model | - |
| [4:353](inhale-clocks.md) | equal | 305/+0 | 0 | - | 1:19/1 | +0/+0 | 17-19 | 17-19 | compare | - |
| [4:354](inhale-clocks.md) | differ | 306/+0AG | 1 | - | 1:17/1 | +1/+1 | 1,3-18 | 2-18 | history | gap2 |
| [4:355](public-frame-verification.md) | neither | 307/+0 | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [4:356](public-frame-verification.md) | neither | 308/+0A | 1 | - | 1:17/1 | +0/+0 | - | - | inventory | - |
| [4:358](public-frame-verification.md) | neither | 309/+0 | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [4:359](public-frame-verification.md) | neither | 310/+0A | 0 | - | 1:42/1 | +0/+0 | - | - | inventory | - |
| [4:367](public-frame-verification.md) | neither | 318/+0 | 0 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [4:371](inhale-clocks.md) | equal | 320/+0 | 0 | - | 1:19/1 | +0/+0 | 17-19 | 17-19 | compare | - |
| [4:372](inhale-clocks.md) | differ | 321/+0AG | 1 | - | 1:17/1 | +1/+1 | 1,3-18 | 2-18 | history | gap2 |
| [4:373](public-frame-verification.md) | neither | 307/+0 | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [4:388](special-witnesses.md) | neither | 327/+0 | ?>1 | - | 1:33/1 | +0/+0 | - | - | inventory | - |
| [4:389](special-witnesses.md) | neither | 328/+0 | ? | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [4:390](special-witnesses.md) | differ | 329/+0 | ?>1 | - | 1:33/1 | +1/+1 | 1,25-34 | 2,25-34 | compare | gap2 |
| [4:396](special-witnesses.md) | neither | 335/+0 | ? | - | 2:28/2 | +0/+0 | - | - | inventory | - |
| [4:397](special-witnesses.md) | differ | 336/+0 | ?>1 | - | 1:2/1 | +0/+0 | 1-2 | 1-30 | compare | frozen |
| [5:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:24/1 | +0/+0 | 7-9 | 7-9 | fresh model | - |
| [5:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:29/2 | +1/+1 | 9-11 | 9-11 | provisional | first? |
| [5:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:47/1 | +0/+0 | 12-16 | 12-16 | fresh model | - |
| [5:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:36/1 | +0/+0 | 12-16 | 12-16 | fresh model | - |
| [5:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:47/1 | +0/+0 | 12-16 | 12-16 | fresh model | - |
| [5:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:54/1 | +0/+0 | 7-10 | 7-10 | fresh model | - |
| [5:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:59/1 | +0/+0 | 14-18,27-31 | 14-18,27-31 | fresh model | - |
| [5:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:69/1 | +0/+0 | 29-33 | 29-33 | fresh model | - |
| [5:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:59/1 | +0/+0 | 16-21,30 | 16-21,30 | fresh model | - |
| [5:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:69/1 | +0/+0 | 14-15,17-18,20-21,23-24,26-27,29-30,32 | 14-15,17-18,20-21,23-24,26-27,29-30,32 | fresh model | - |
| [5:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 8-23 | 8-23 | fresh model | - |
| [5:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:44/1 | +0/+0 | 8-11 | 8-11 | fresh model | - |
| [5:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:49/1 | +0/+0 | 9-17 | 9-17 | fresh model | - |
| [5:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:47/1 | +0/+0 | 22-25 | 22-25 | fresh model | - |
| [5:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:79/1 | +0/+0 | 14-15,17-18,20-21,23-24,26-27,29-30,32-33,35-36,38-39 | 14-15,17-18,20-21,23-24,26-27,29-30,32-33,35-36,38-39 | fresh model | - |
| [5:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [5:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [5:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 18-19,25-26 | 18-19,25-26 | fresh model | - |
| [5:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [5:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [5:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [5:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 10-11,26-27 | 10-11,26-27 | fresh model | - |
| [5:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [5:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [5:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [5:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [5:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [5:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:55/1 | +0/+0 | - | - | inventory | - |
| [5:208](public-frame-verification.md) | neither | 289/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [5:210](public-frame-verification.md) | neither | 291/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [5:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [5:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:39/2 | +1/+1 | 9-10 | 9-10 | provisional | first? |
| [5:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:49/1 | +1/+1 | 10-12 | 10-12 | fresh model | gap2 |
| [5:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [5:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [5:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:42/1 | +0/+0 | - | - | inventory | - |
| [5:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [5:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [5:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 44-48 | 44-48 | fresh model | - |
| [5:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 7-34 | 7-34 | fresh model | - |
| [5:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [5:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [5:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:139/1 | +0/+0 | - | - | inventory | - |
| [5:341](public-frame-verification.md) | neither | 295/+0 | 1 | - | 1:21/1 | +0/+0 | - | - | inventory | - |
| [5:342](public-frame-verification.md) | neither | 296/+0A | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [5:343](public-frame-verification.md) | neither | 297/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [5:344](public-frame-verification.md) | neither | 298/+0 | 1 | - | 1:21/1 | +0/+0 | - | - | inventory | - |
| [5:345](public-frame-verification.md) | neither | 299/+0A | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [5:346](public-frame-verification.md) | neither | 300/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [5:347](bowser-clocks.md) | equal | 301/+0 | 0 | - | 1:59/1 | +0/+0 | 16-18 | 16-18 | compare | - |
| [5:353](bowser-clocks.md) | equal | 306/+0 | 0 | - | 1:59/1 | +0/+0 | 16-18 | 16-18 | compare | - |
| [5:359](bowser-clocks.md) | equal | 311/+0 | 0 | - | 1:79/1 | +0/+0 | 5-46 | 5-46 | compare | - |
| [5:360](bowser-clocks.md) | equal | 312/+0 | 0 | - | 1:49/1 | +0/+0 | 5-46 | 5-46 | compare | - |
| [5:361](public-frame-verification.md) | neither | 313/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [5:362](bowser-clocks.md) | equal | 314/+0 | 0 | - | 1:32/1 | +0/+0 | 32 | 32 | compare | - |
| [5:363](bowser-clocks.md) | equal | 315/+0 | 1 | - | 1:59/1 | +0/+0 | 1 | 1 | compare | entry |
| [6:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:24/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [6:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:21/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [6:46](normal-frame-origins.md) | equal | 48/+0 | 1 | 0 | 1:49/2 | +1/+1 | 7-11 | 7-11 | provisional | first? |
| [6:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:53/1 | +0/+0 | 7-12 | 7-12 | fresh model | - |
| [6:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:39/1 | +0/+0 | 16-19 | 16-19 | fresh model | - |
| [6:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-15 | 9-15 | fresh model | - |
| [6:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:39/1 | +0/+0 | 14-16 | 14-16 | fresh model | - |
| [6:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:49/1 | +0/+0 | 15-18 | 15-18 | fresh model | - |
| [6:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:60/1 | +0/+0 | 11-15,26-28,41-43 | 11-15,26-28,41-43 | fresh model | - |
| [6:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:49/1 | +0/+0 | 9-11,21-23 | 9-11,21-23 | fresh model | - |
| [6:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:39/1 | +0/+0 | 4-39 | 4-39 | fresh model | - |
| [6:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:55/1 | +0/+0 | 14-16,30-33 | 14-16,30-33 | fresh model | - |
| [6:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 6-9,18-23 | 6-9,18-23 | fresh model | - |
| [6:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:69/1 | +0/+0 | 5-49 | 5-49 | fresh model | - |
| [6:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:86/1 | +0/+0 | 13-64 | 13-64 | fresh model | - |
| [6:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [6:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [6:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,28-29 | 19-20,28-29 | fresh model | - |
| [6:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [6:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [6:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [6:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 15-16,24-26 | 15-16,24-26 | fresh model | - |
| [6:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [6:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [6:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [6:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [6:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [6:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [6:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [6:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [6:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [6:212](public-frame-verification.md) | bone139 | 242/+0 | 1 | - | 1:84/2 | +1/+0 | 11-17 | - | provisional | first? |
| [6:214](public-frame-verification.md) | bone139 | 243/+0 | 1 | - | 1:94/1 | +1/+0 | 12-17 | - | one source | gap2 |
| [6:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [6:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [6:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [6:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [6:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [6:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 50-55 | 50-55 | fresh model | - |
| [6:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 27-29 | 27-29 | fresh model | - |
| [6:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [6:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:48/1 | +0/+0 | - | - | inventory | - |
| [6:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [6:265](public-frame-verification.md) | neither | 240/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [6:341](normal-frame-origins.md) | equal | 295/+0 | 0 | 1 | 1:59/1 | +0/+0 | 10-13 | 10-13 | fresh model | - |
| [6:344](public-frame-verification.md) | neither | 296/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [6:345](public-frame-verification.md) | neither | 297/+0AS | 0 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [6:346](public-frame-verification.md) | neither | 298/+0 | 1 | - | 1:24/1 | +0/+0 | - | - | inventory | - |
| [6:350](public-frame-verification.md) | neither | 302/+0 | 0 | - | 1:45/1 | +0/+0 | - | - | inventory | - |
| [6:351](public-frame-verification.md) | neither | 303/+0 | 0 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [6:353](public-frame-verification.md) | neither | 305/+0 | 0 | - | 1:45/1 | +0/+0 | - | - | inventory | - |
| [6:356](link-clocks.md) | equal | 308/+0 | 0 | - | 1:79/1 | +0/+0 | 8-41 | 8-41 | sampled | - |
| [6:357](link-clocks.md) | equal | 309/+0 | 0 | - | 1:79/1 | +0/+0 | 8-13,16-20,22-27,31-37,46-50 | 8-13,16-20,22-27,31-37,46-50 | compare | - |
| [6:358](public-frame-verification.md) | neither | 310/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [6:359](public-frame-verification.md) | neither | 311/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [6:360](public-frame-verification.md) | bone139 | 312/+0 | 1 | - | 1:59/2 | +1/+0 | 11-18 | - | provisional | first? |
| [6:361](public-frame-verification.md) | neither | 313/+0 | 1 | - | 1:14/1 | +0/+0 | - | - | inventory | - |
| [7:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:17/1 | +0/+0 | 2-3 | 2-3 | fresh model | - |
| [7:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:17/1 | +1/+1 | 3-5 | 3-5 | fresh model | gap2 |
| [7:48](rapid-loop-timers.md) | equal | 50/+0AT | 1 | - | 1:35/1 | +1/+1 | 3-4,9-10,15-16,21-22,27-28,33-34 | 3-4,9-10,15-16,21-22,27-28,33-34 | compare | gap2 |
| [7:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:35/1 | +0/+0 | 6-12 | 6-12 | fresh model | - |
| [7:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:26/1 | +0/+0 | 5-10 | 5-10 | fresh model | - |
| [7:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:33/1 | +0/+0 | 5-10,19-24 | 5-10,19-24 | fresh model | - |
| [7:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:29/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [7:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:50/1 | +0/+0 | 12,27-29 | 12,27-29 | fresh model | - |
| [7:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:47/1 | +0/+0 | 12,14-16 | 12,14-16 | fresh model | - |
| [7:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:49/1 | +0/+0 | 5-9,16-19,22-24 | 5-9,16-19,22-24 | fresh model | - |
| [7:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:48/1 | +0/+0 | 3-30 | 3-30 | fresh model | - |
| [7:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:33/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [7:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:37/1 | +0/+0 | 4-19 | 4-19 | fresh model | - |
| [7:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 5-20 | 5-20 | fresh model | - |
| [7:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:48/1 | +0/+0 | 15-33 | 15-33 | fresh model | - |
| [7:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [7:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [7:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 17-19,24-26 | 17-19,24-26 | fresh model | - |
| [7:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [7:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [7:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [7:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 16-17,20-21 | 16-17,20-21 | fresh model | - |
| [7:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [7:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [7:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [7:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [7:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [7:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/1 | +1/+1 | 7-8 | 7-8 | fresh model | gap2 |
| [7:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 8-9 | 8-9 | fresh model | gap2 |
| [7:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [7:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [7:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [7:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [7:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [7:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 57-59 | 57-59 | fresh model | - |
| [7:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 25-34 | 25-34 | fresh model | - |
| [7:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [7:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [7:341](public-frame-verification.md) | neither | 295/+0 | 0 | - | 1:7/1 | +0/+0 | - | - | inventory | - |
| [7:342](public-frame-verification.md) | neither | 296/+0A | 1 | - | 1:17/1 | +0/+0 | - | - | inventory | - |
| [7:344](public-frame-verification.md) | neither | 298/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [7:345](public-frame-verification.md) | neither | 299/+0 | 0 | - | 1:7/1 | +0/+0 | - | - | inventory | - |
| [7:346](public-frame-verification.md) | neither | 300/+0A | 1 | - | 1:12/1 | +0/+0 | - | - | inventory | - |
| [7:348](public-frame-verification.md) | neither | 302/+0 | 1 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [7:349](sheik-clocks.md) | differ | 303/+0 | 0 | - | 1:25/1 | +0/+0 | 22-25 | 22-24 | history | - |
| [7:350](public-frame-verification.md) | slots | 305/+0 | 1 | - | 1:30/1 | +0/+0 | 1,5-11 | - | one source | - |
| [7:351](public-frame-verification.md) | slots | 304/+0 | 1 | - | 1:39/1 | +0/+0 | 4-5,17-29 | - | one source | - |
| [7:352](sheik-clocks.md) | differ | 306/+0 | 0 | - | 1:25/1 | +0/+0 | 22-25 | 22-24 | history | - |
| [7:353](public-frame-verification.md) | slots | 308/+0 | 1 | - | 1:24/1 | +0/+0 | 1-24 | - | one source | - |
| [7:354](public-frame-verification.md) | slots | 307/+0 | 1 | - | 1:2/1 | +0/+0 | 1-2 | - | one source | - |
| [7:355](public-frame-verification.md) | slots | 309/+0 | 0 | - | 1:35/1 | +0/+0 | 35 | - | one source | - |
| [7:358](public-frame-verification.md) | slots | 311/+0 | 0 | - | 1:35/1 | +0/+0 | 35 | - | one source | - |
| [7:359](public-frame-verification.md) | slots | 311/+0 | 0 | - | 36:36/36 | +0/+0 | 36 | - | one source | - |
| [7:360](public-frame-verification.md) | neither | 312/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [7:361](public-frame-verification.md) | neither | 313/+0 | 0 | - | 1:36/1 | +0/+0 | - | - | inventory | - |
| [8:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:19/1 | +0/+0 | 3-4 | 3-4 | fresh model | - |
| [8:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:19/2 | +1/+1 | 4-5 | 4-5 | provisional | first? |
| [8:46](normal-frame-origins.md) | equal | 48/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-10 | 7-10 | provisional | first? |
| [8:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:39/1 | +0/+0 | 8,15,22 | 8,15,22 | fresh model | - |
| [8:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:34/1 | +0/+0 | 7-11 | 7-11 | fresh model | - |
| [8:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:34/1 | +0/+0 | 7-11 | 7-11 | fresh model | - |
| [8:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:34/1 | +0/+0 | 7-11 | 7-11 | fresh model | - |
| [8:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:39/1 | +0/+0 | 5-9 | 5-9 | fresh model | - |
| [8:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:13/1 | +0/+0 | 3-5 | 3-5 | fresh model | - |
| [8:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:39/1 | +0/+0 | 5-23 | 5-23 | fresh model | - |
| [8:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:41/1 | +0/+0 | 8-21 | 8-21 | fresh model | - |
| [8:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 10-19 | 10-19 | fresh model | - |
| [8:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:45/1 | +0/+0 | 8-11 | 8-11 | fresh model | - |
| [8:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:59/1 | +0/+0 | 20-28 | 20-28 | fresh model | - |
| [8:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [8:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [8:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,24-25 | 20-21,24-25 | fresh model | - |
| [8:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [8:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [8:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [8:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,25-26 | 19-20,25-26 | fresh model | - |
| [8:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [8:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [8:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [8:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [8:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [8:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [8:206](public-frame-verification.md) | neither | 287/+0A | 1 | - | 1:2/1 | +0/+0 | - | - | inventory | - |
| [8:208](public-frame-verification.md) | neither | 289/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [8:210](public-frame-verification.md) | neither | 291/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [8:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:119/1 | +0/+0 | - | - | inventory | - |
| [8:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 8-9 | 8-9 | provisional | first? |
| [8:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 10-11 | 10-11 | fresh model | gap2 |
| [8:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [8:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [8:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [8:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [8:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 39-41 | 39-41 | fresh model | - |
| [8:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 24-36 | 24-36 | fresh model | - |
| [8:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [8:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [8:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [8:265](public-frame-verification.md) | neither | 240/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [8:341](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:49/1 | +0/+0 | 16-17 | 16-17 | fresh model | - |
| [8:342](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:49/1 | +0/+0 | 12-31 | 12-31 | fresh model | - |
| [8:345](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:61/1 | +0/+0 | 12-31 | 12-31 | fresh model | - |
| [8:356](public-frame-verification.md) | neither | 307/+0 | 0 | - | 1:69/1 | +0/+0 | - | - | inventory | - |
| [8:357](public-frame-verification.md) | neither | 308/+0 | 0 | - | 1:69/1 | +0/+0 | - | - | inventory | - |
| [8:358](public-frame-verification.md) | neither | 309/+0 | 0 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [8:359](public-frame-verification.md) | neither | 310/+0AS | 1 | - | 1:9/1 | +0/+0 | - | - | inventory | - |
| [8:360](public-frame-verification.md) | neither | 311/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [8:362](public-frame-verification.md) | neither | 313/+0 | 0 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [8:363](public-frame-verification.md) | neither | 314/+0AS | 1 | - | 1:9/1 | +0/+0 | - | - | inventory | - |
| [8:364](public-frame-verification.md) | neither | 315/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [8:365](ness-clocks.md) | differ | 316/+0 | 1 | - | 1:69/1 | +1/+0 | 1,3-36 | 1-36 | compare | gap2 |
| [8:367](public-frame-verification.md) | neither | 318/+0 | 0 | - | 1:9/1 | +0/+0 | - | - | inventory | - |
| [8:368](public-frame-verification.md) | neither | 319/+0AS | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [8:370](public-frame-verification.md) | neither | 321/+0 | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [8:372](public-frame-verification.md) | neither | 322/+0 | 0 | - | 1:9/1 | +0/+0 | - | - | inventory | - |
| [8:373](public-frame-verification.md) | neither | 323/+0AS | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [8:375](public-frame-verification.md) | neither | 325/+0 | 1 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [9:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:19/1 | +0/+0 | 2-3 | 2-3 | fresh model | - |
| [9:45](normal-frame-origins.md) | equal | 47/+1 | 1 | 0 | 1:20/1 | +0/+0 | 3-4 | 3-4 | sampled | - |
| [9:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:37/1 | +0/+0 | 6-20 | 6-20 | fresh model | - |
| [9:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:38/1 | +0/+0 | 6-13 | 6-13 | fresh model | - |
| [9:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:39/1 | +0/+0 | 9-13 | 9-13 | fresh model | - |
| [9:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:27/1 | +0/+0 | 12-13 | 12-13 | fresh model | - |
| [9:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:44/1 | +0/+0 | 13-22 | 13-22 | fresh model | - |
| [9:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:39/1 | +0/+0 | 5-6,9-10,13-14,17-18,21-22 | 5-6,9-10,13-14,17-18,21-22 | fresh model | - |
| [9:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 3-23 | 3-23 | fresh model | - |
| [9:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:50/1 | +0/+0 | 16-20 | 16-20 | fresh model | - |
| [9:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:42/1 | +0/+0 | 6-22 | 6-22 | fresh model | - |
| [9:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:35/1 | +0/+0 | 7-11 | 7-11 | fresh model | - |
| [9:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:39/1 | +0/+0 | 12-13,18-19,24-25,30-31 | 12-13,18-19,24-25,30-31 | fresh model | - |
| [9:183](public-frame-verification.md) | neither | 183/+0 | 0>1 | - | 1:26/1 | +0/+0 | - | - | inventory | - |
| [9:186](public-frame-verification.md) | neither | 186/+0 | 0>1 | - | 1:30/1 | +0/+0 | - | - | inventory | - |
| [9:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 17-19,25-27 | 17-19,25-27 | fresh model | - |
| [9:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [9:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [9:191](public-frame-verification.md) | neither | 191/+0 | 0>1 | - | 1:26/1 | +0/+0 | - | - | inventory | - |
| [9:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 17-18,25-26 | 17-18,25-26 | fresh model | - |
| [9:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [9:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [9:199](public-frame-verification.md) | neither | 199/+0 | 0 | - | 1:26/1 | +0/+0 | - | - | inventory | - |
| [9:200](public-frame-verification.md) | neither | 200/+0 | 0 | - | 1:40/1 | +0/+0 | - | - | inventory | - |
| [9:201](public-frame-verification.md) | neither | 201/+0 | 0 | - | 1:40/1 | +0/+0 | - | - | inventory | - |
| [9:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [9:206](public-frame-verification.md) | neither | 287/+0A | 0 | - | 1:7/1 | +0/+0 | - | - | inventory | - |
| [9:208](public-frame-verification.md) | neither | 289/+0 | 0 | - | 1:26/1 | +0/+0 | - | - | inventory | - |
| [9:210](public-frame-verification.md) | neither | 291/+0 | 0 | - | 1:30/1 | +0/+0 | - | - | inventory | - |
| [9:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:102/1 | +0/+0 | - | - | inventory | - |
| [9:212](normal-frame-origins.md) | equal | 242/+1 | 0>1 | 0 | 1:30/1 | +0/+0 | 7-8 | 7-8 | sampled | - |
| [9:214](normal-frame-origins.md) | equal | 243/+1 | 0>1 | 0 | 1:40/1 | +0/+0 | 7-8 | 7-8 | sampled | - |
| [9:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [9:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [9:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [9:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [9:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [9:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 44-47 | 44-47 | fresh model | - |
| [9:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 10-14 | 10-14 | fresh model | - |
| [9:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [9:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:50/1 | +0/+0 | - | - | inventory | - |
| [9:344](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 3-23 | 3-23 | fresh model | - |
| [9:345](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:54/1 | +0/+0 | 16-20 | 16-20 | fresh model | - |
| [9:346](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:44/1 | +0/+0 | 6-22 | 6-22 | fresh model | - |
| [9:347](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:35/1 | +0/+0 | 7-11 | 7-11 | fresh model | - |
| [9:348](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:39/1 | +0/+0 | 12-13,18-19,24-25,30-31 | 12-13,18-19,24-25,30-31 | fresh model | - |
| [9:349](normal-frame-origins.md) | equal | 298/+0 | 0 | 1 | 1:47/1 | +0/+0 | 15-18 | 15-18 | fresh model | - |
| [9:350](normal-frame-origins.md) | equal | 299/+0 | 0 | 1 | 1:47/1 | +0/+0 | 15-18 | 15-18 | fresh model | - |
| [9:351](normal-frame-origins.md) | equal | 300/+0 | 0 | 1 | 1:47/1 | +0/+0 | 15-18 | 15-18 | fresh model | - |
| [9:352](public-frame-verification.md) | neither | 301/+0 | 0 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [9:354](public-frame-verification.md) | neither | 302/+0 | 0 | - | 1:21/1 | +0/+0 | - | - | inventory | - |
| [9:355](public-frame-verification.md) | neither | 303/+0 | 0 | - | 1:33/1 | +0/+0 | - | - | inventory | - |
| [9:357](public-frame-verification.md) | neither | 305/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [9:358](public-frame-verification.md) | neither | 306/+0 | 0 | - | 1:13/1 | +0/+0 | - | - | inventory | - |
| [9:360](peach-clocks.md) | differ | 304/+0 | 0>1 | - | 1:25/1 | +0/+1 | 1-10 | 2-10 | compare | - |
| [9:361](peach-clocks.md) | equal | 308/+0 | 0 | - | 1:40/1 | +0/+0 | 6-29 | 6-29 | compare | - |
| [9:363](peach-clocks.md) | equal | 310/+0 | 0 | - | 1:40/1 | +0/+0 | 6-29 | 6-29 | compare | - |
| [9:365](public-frame-verification.md) | neither | 312/+0 | 0 | - | 1:64/1 | +0/+0 | - | - | inventory | - |
| [9:367](public-frame-verification.md) | neither | 314/+0 | 0 | - | 1:64/1 | +0/+0 | - | - | inventory | - |
| [9:369](peach-clocks.md) | equal | 316/+0 | 0 | - | 1:15/1 | +0/+0 | 10-15 | 10-15 | compare | - |
| [9:370](public-frame-verification.md) | slots | 317/+0A | 1 | - | 1:100/1 | +0/+0 | 1-100 | - | one source | - |
| [10:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:29/1 | +0/+0 | 4-7 | 4-7 | fresh model | - |
| [10:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:29/2 | +1/+1 | 5-7 | 5-7 | provisional | first? |
| [10:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:37/1 | +0/+0 | 11-12 | 11-12 | fresh model | - |
| [10:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:27/1 | +0/+0 | 6-9 | 6-9 | fresh model | - |
| [10:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:27/1 | +0/+0 | 6-9 | 6-9 | fresh model | - |
| [10:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:31/1 | +0/+0 | 6-9 | 6-9 | fresh model | - |
| [10:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:49/1 | +0/+0 | 8-9,11-12,14-15,17-18,20-21,23-24,26 | 8-9,11-12,14-15,17-18,20-21,23-24,26 | fresh model | - |
| [10:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:34/1 | +0/+0 | 8-11 | 8-11 | fresh model | - |
| [10:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:47/1 | +0/+0 | 13-14 | 13-14 | fresh model | - |
| [10:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:49/1 | +0/+0 | 14-18 | 14-18 | fresh model | - |
| [10:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:39/1 | +0/+0 | 6-11 | 6-11 | fresh model | - |
| [10:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-23 | 6-23 | fresh model | - |
| [10:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:59/1 | +0/+0 | 19-22 | 19-22 | fresh model | - |
| [10:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 8-11 | 8-11 | fresh model | - |
| [10:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 6-23 | 6-23 | fresh model | - |
| [10:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:65/1 | +0/+0 | 3-52 | 3-52 | fresh model | - |
| [10:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [10:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [10:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-11,21-26 | 6-11,21-26 | fresh model | - |
| [10:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [10:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [10:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [10:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,25-26 | 19-20,25-26 | fresh model | - |
| [10:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [10:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [10:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [10:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [10:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [10:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:55/1 | +0/+0 | - | - | inventory | - |
| [10:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [10:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [10:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:119/1 | +0/+0 | - | - | inventory | - |
| [10:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [10:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 7-8 | 7-8 | fresh model | gap2 |
| [10:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [10:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [10:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [10:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [10:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [10:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 39-42 | 39-42 | fresh model | - |
| [10:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 27-30 | 27-30 | fresh model | - |
| [10:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [10:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [10:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [10:341](climber-clocks.md) | equal | 295/+0 | 0 | - | 1:59/1 | +0/+0 | 15-20 | 15-20 | compare | - |
| [10:342](climber-clocks.md) | equal | 296/+0 | 0 | - | 1:50/1 | +0/+0 | 15-20 | 15-20 | compare | - |
| [10:343](climber-clocks.md) | poses | 297/+0 | 0 | - | 79:89/79 | +0/+0 | - | 12,14,17,20,23,27,31,35,41,47,55 | one source | no-row |
| [10:344](climber-clocks.md) | equal | 298/+0 | 0 | - | 1:69/1 | +0/+0 | 10,14,18,23,28,34,41,52 | 10,14,18,23,28,34,41,52 | compare | - |
| [10:345](climber-clocks.md) | equal | 299/+0 | 0 | - | 1:78/1 | +0/+0 | 12,14,17,20,23,27,31,35,41,47,55 | 12,14,17,20,23,27,31,35,41,47,55 | compare | - |
| [10:346](climber-clocks.md) | equal | 300/+0 | 0 | - | 1:69/1 | +0/+0 | 10,14,18,23,28,35,42,52 | 10,14,18,23,28,35,42,52 | compare | - |
| [10:347](public-frame-verification.md) | neither | 301/+0 | 0 | - | 1:16/1 | +0/+0 | - | - | inventory | - |
| [10:348](public-frame-verification.md) | neither | 302/+0 | 1 | - | 1:11/1 | +0/+0 | - | - | inventory | - |
| [10:352](public-frame-verification.md) | neither | 306/+0 | 0 | - | 1:16/1 | +0/+0 | - | - | inventory | - |
| [10:353](public-frame-verification.md) | neither | 307/+0 | 1 | - | 1:11/1 | +0/+0 | - | - | inventory | - |
| [10:354](public-frame-verification.md) | neither | 308/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [10:355](public-frame-verification.md) | neither | 309/+0 | 0 | - | 5:16/5 | +0/+0 | - | - | inventory | - |
| [10:356](public-frame-verification.md) | neither | 310/+0 | 1 | - | 1:42/1 | +0/+0 | - | - | inventory | - |
| [10:357](public-frame-verification.md) | neither | 311/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [10:358](public-frame-verification.md) | neither | 312/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [11:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:29/1 | +0/+0 | 4-7 | 4-7 | fresh model | copy |
| [11:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:29/2 | +1/+1 | 5-7 | 5-7 | provisional | copy, first? |
| [11:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:37/1 | +0/+0 | 11-12 | 11-12 | fresh model | copy |
| [11:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:27/1 | +0/+0 | 6-9 | 6-9 | fresh model | copy |
| [11:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:27/1 | +0/+0 | 6-9 | 6-9 | fresh model | copy |
| [11:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:31/1 | +0/+0 | 6-9 | 6-9 | fresh model | copy |
| [11:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:49/1 | +0/+0 | 8-9,11-12,14-15,17-18,20-21,23-24,26 | 8-9,11-12,14-15,17-18,20-21,23-24,26 | fresh model | copy |
| [11:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:34/1 | +0/+0 | 8-11 | 8-11 | fresh model | copy |
| [11:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:47/1 | +0/+0 | 13-14 | 13-14 | fresh model | copy |
| [11:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:49/1 | +0/+0 | 14-18 | 14-18 | fresh model | copy |
| [11:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:39/1 | +0/+0 | 6-11 | 6-11 | fresh model | copy |
| [11:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-23 | 6-23 | fresh model | copy |
| [11:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:59/1 | +0/+0 | 19-22 | 19-22 | fresh model | copy |
| [11:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 8-11 | 8-11 | fresh model | copy |
| [11:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 6-23 | 6-23 | fresh model | copy |
| [11:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:65/1 | +0/+0 | 3-52 | 3-52 | fresh model | copy |
| [11:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | copy |
| [11:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | copy |
| [11:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-11,21-26 | 6-11,21-26 | fresh model | copy |
| [11:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | copy |
| [11:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | copy |
| [11:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | copy |
| [11:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,25-26 | 19-20,25-26 | fresh model | copy |
| [11:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | copy |
| [11:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | copy |
| [11:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | copy |
| [11:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | copy |
| [11:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | copy |
| [11:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:55/1 | +0/+0 | - | - | inventory | copy |
| [11:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | copy |
| [11:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | copy |
| [11:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:119/1 | +0/+0 | - | - | inventory | copy |
| [11:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | copy, first? |
| [11:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 7-8 | 7-8 | fresh model | copy, gap2 |
| [11:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | copy |
| [11:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | copy |
| [11:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:27/1 | +0/+0 | - | - | inventory | copy |
| [11:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | copy |
| [11:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | copy |
| [11:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 39-42 | 39-42 | fresh model | copy |
| [11:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 27-30 | 27-30 | fresh model | copy |
| [11:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | copy |
| [11:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | copy |
| [11:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | copy |
| [11:341](climber-clocks.md) | equal | 295/+0 | 0 | - | 1:59/1 | +0/+0 | 15-20 | 15-20 | compare | copy |
| [11:342](climber-clocks.md) | equal | 296/+0 | 0 | - | 1:50/1 | +0/+0 | 15-20 | 15-20 | compare | copy |
| [11:343](climber-clocks.md) | poses | 297/+0 | 0 | - | 79:89/79 | +0/+0 | - | 12,14,17,20,23,27,31,35,41,47,55 | copy only | copy, no-row |
| [11:344](climber-clocks.md) | equal | 298/+0 | 0 | - | 1:69/1 | +0/+0 | 10,14,18,23,28,34,41,52 | 10,14,18,23,28,34,41,52 | copy only | copy, package |
| [11:345](climber-clocks.md) | equal | 299/+0 | 0 | - | 1:78/1 | +0/+0 | 12,14,17,20,23,27,31,35,41,47,55 | 12,14,17,20,23,27,31,35,41,47,55 | copy only | copy, package |
| [11:346](climber-clocks.md) | equal | 300/+0 | 0 | - | 1:69/1 | +0/+0 | 10,14,18,23,28,35,42,52 | 10,14,18,23,28,35,42,52 | copy only | copy, package |
| [11:347](public-frame-verification.md) | neither | 301/+0 | 0 | - | 1:16/1 | +0/+0 | - | - | inventory | copy |
| [11:348](public-frame-verification.md) | neither | 302/+0 | 1 | - | 1:11/1 | +0/+0 | - | - | inventory | copy |
| [11:352](public-frame-verification.md) | neither | 306/+0 | 0 | - | 1:16/1 | +0/+0 | - | - | inventory | copy |
| [11:353](public-frame-verification.md) | neither | 307/+0 | 1 | - | 1:11/1 | +0/+0 | - | - | inventory | copy |
| [11:354](public-frame-verification.md) | neither | 308/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | copy |
| [11:355](public-frame-verification.md) | neither | 309/+0 | 0 | - | 5:16/5 | +0/+0 | - | - | inventory | copy |
| [11:356](public-frame-verification.md) | neither | 310/+0 | 1 | - | 1:42/1 | +0/+0 | - | - | inventory | copy |
| [11:357](public-frame-verification.md) | neither | 311/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | copy |
| [11:358](public-frame-verification.md) | neither | 312/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | copy |
| [12:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:21/1 | +0/+0 | 2-3 | 2-3 | fresh model | - |
| [12:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:49/1 | +0/+0 | 5-16 | 5-16 | fresh model | - |
| [12:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:29/1 | +0/+0 | 5-14 | 5-14 | fresh model | - |
| [12:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:29/1 | +0/+0 | 5-14 | 5-14 | fresh model | - |
| [12:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:29/1 | +0/+0 | 5-14 | 5-14 | fresh model | - |
| [12:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:23/1 | +0/+0 | 7-14 | 7-14 | fresh model | - |
| [12:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:21/1 | +0/+0 | 7-9 | 7-9 | fresh model | - |
| [12:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:49/1 | +0/+0 | 16-23 | 16-23 | fresh model | - |
| [12:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:43/1 | +0/+0 | 8-17 | 8-17 | fresh model | - |
| [12:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:54/1 | +0/+0 | 7-8,10-11,13-14,16-17,19-20,22-23,25 | 7-8,10-11,13-14,16-17,19-20,22-23,25 | fresh model | - |
| [12:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:39/1 | +0/+0 | 3-28 | 3-28 | fresh model | - |
| [12:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:39/1 | +0/+0 | 10-12,14-16,18-20,22-24 | 10-12,14-16,18-20,22-24 | fresh model | - |
| [12:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:59/1 | +0/+0 | 4-37 | 4-37 | fresh model | - |
| [12:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:27/1 | +0/+0 | 3-8 | 3-8 | fresh model | - |
| [12:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:57/1 | +0/+0 | 14-26 | 14-26 | fresh model | - |
| [12:72](landing-clocks.md) | equal | 75/+0 | 1 | - | 1:29/1 | +0/+0 | 1 | 1 | compare | entry |
| [12:74](landing-clocks.md) | differ | 77/+0 | 1 | - | 1:29/1 | +0/+0 | 1-2 | 1 | compare | entry |
| [12:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [12:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 13-14,18-19 | 13-14,18-19 | fresh model | - |
| [12:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [12:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [12:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [12:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:50/1 | +0/+0 | 17-18,23-24 | 17-18,23-24 | fresh model | - |
| [12:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:36/1 | +0/+0 | - | - | inventory | - |
| [12:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [12:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [12:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [12:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [12:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [12:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [12:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [12:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/1 | +1/+1 | 7-8 | 7-8 | fresh model | gap2 |
| [12:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-12 | 11-12 | fresh model | gap2 |
| [12:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [12:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [12:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [12:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [12:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [12:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 54-59 | 54-59 | fresh model | - |
| [12:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:53/1 | +0/+0 | 22-24 | 22-24 | fresh model | - |
| [12:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [12:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [12:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [12:265](public-frame-verification.md) | neither | 240/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [12:346](public-frame-verification.md) | neither | 301/+0 | 1 | - | 1:45/1 | +0/+0 | - | - | inventory | - |
| [12:350](pikachu-witnesses.md) | slots | 300/+0 | 0>1 | - | 4:39/5 | +1/+0 | 5-40 | - | one source | - |
| [12:353](pikachu-witnesses.md) | equal | 306/+0 | 0 | - | 1:13/1 | +0/+0 | 13 | 13 | compare | - |
| [12:354](pikachu-witnesses.md) | equal | 307/+1 | 0 | - | 14:14/14 | +0/+0 | 14 | 14 | compare | frozen |
| [12:356](pikachu-witnesses.md) | equal | 309/+0 | 0 | - | 1:13/1 | +0/+0 | 13 | 13 | compare | - |
| [12:357](pikachu-witnesses.md) | equal | 310/+1 | 0 | - | 14:14/14 | +0/+0 | 14 | 14 | compare | frozen |
| [12:361](pikachu-witnesses.md) | differ | 314/+0A | 1 | - | 1:9/1 | +1/+0 | 1,3-9 | 1-9 | compare | gap2 |
| [12:364](public-frame-verification.md) | neither | 317/+0A | 1 | - | 1:10/1 | +0/+0 | - | - | inventory | - |
| [12:365](pikachu-witnesses.md) | differ | 318/+0A | 1 | - | 1:9/1 | +1/+0 | 1,3-9 | 1-9 | compare | gap2 |
| [12:366](public-frame-verification.md) | neither | 319/+0 | 1 | - | 1:36/1 | +0/+0 | - | - | inventory | - |
| [13:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:17/1 | +0/+0 | 3-4 | 3-4 | fresh model | - |
| [13:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:29/1 | +1/+1 | 5-7 | 5-7 | fresh model | gap2 |
| [13:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:37/1 | +0/+0 | 7-16 | 7-16 | fresh model | - |
| [13:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:31/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [13:52](normal-frame-origins.md) | equal | 54/+0 | 0 | 1 | 1:29/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [13:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:31/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [13:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:31/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [13:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:39/1 | +0/+0 | 14-17 | 14-17 | fresh model | - |
| [13:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:39/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [13:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:43/1 | +0/+0 | 10-13 | 10-13 | fresh model | - |
| [13:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:59/1 | +0/+0 | 12-14,16-18,20-22,24-26,28-29 | 12-14,16-18,20-22,24-26,28-29 | fresh model | - |
| [13:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:48/1 | +0/+0 | 6-8,14-16 | 6-8,14-16 | fresh model | - |
| [13:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:48/1 | +0/+0 | 5-29 | 5-29 | fresh model | - |
| [13:66](normal-frame-origins.md) | equal | 69/-1 | 0 | 1 | 1:55/1 | +0/+0 | 4-5,11-12,18-19,25-26,30-31 | 4-5,11-12,18-19,25-26,30-31 | sampled | geometry |
| [13:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 9-12 | 9-12 | fresh model | - |
| [13:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 5-6,8-9,11-12,14-15,17-18,20-21 | 5-6,8-9,11-12,14-15,17-18,20-21 | fresh model | - |
| [13:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:51/1 | +0/+0 | 18-22 | 18-22 | fresh model | - |
| [13:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [13:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [13:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,28-29 | 19-20,28-29 | fresh model | - |
| [13:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [13:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [13:191](public-frame-verification.md) | neither | 191/+0 | 0>1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [13:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,25-27 | 19-20,25-27 | fresh model | - |
| [13:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [13:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [13:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [13:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [13:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [13:212](public-frame-verification.md) | bone139 | 242/+0 | 1 | - | 1:93/1 | +1/+0 | 18-37 | - | one source | gap2 |
| [13:214](public-frame-verification.md) | bone139 | 243/+0 | 1 | - | 1:73/1 | +1/+0 | 18-28,30-33 | - | one source | gap2 |
| [13:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:44/1 | +0/+0 | - | - | inventory | - |
| [13:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:44/1 | +0/+0 | - | - | inventory | - |
| [13:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [13:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:58/1 | +0/+0 | - | - | inventory | - |
| [13:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [13:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:68/1 | +0/+0 | 38-40 | 38-40 | fresh model | - |
| [13:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 24-27 | 24-27 | fresh model | - |
| [13:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:78/1 | +0/+0 | - | - | inventory | - |
| [13:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:48/1 | +0/+0 | - | - | inventory | - |
| [13:342](public-frame-verification.md) | neither | 296/+0 | 0 | - | 1:53/1 | +0/+0 | - | - | inventory | - |
| [13:343](public-frame-verification.md) | neither | 297/+0 | 0 | - | 1:13/1 | +0/+0 | - | - | inventory | - |
| [13:344](public-frame-verification.md) | neither | 298/+0A | 1 | - | 1:9/1 | +0/+0 | - | - | inventory | - |
| [13:345](public-frame-verification.md) | neither | 299/+0 | 1 | - | 1:7/1 | +0/+0 | - | - | inventory | - |
| [13:346](public-frame-verification.md) | neither | 300/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [13:347](public-frame-verification.md) | neither | 301/+0 | 0 | - | 1:13/1 | +0/+0 | - | - | inventory | - |
| [13:348](public-frame-verification.md) | neither | 302/+0 | 1 | - | 1:28/1 | +0/+0 | - | - | inventory | - |
| [13:349](public-frame-verification.md) | neither | 303/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [13:350](public-frame-verification.md) | neither | 304/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [13:351](public-frame-verification.md) | neither | 305/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [13:352](public-frame-verification.md) | neither | 306/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [13:353](samus-clocks.md) | equal | 307/+0 | 0 | - | 1:49/1 | +0/+0 | 4-29 | 4-29 | compare | - |
| [13:354](samus-clocks.md) | equal | 308/+0 | 0 | - | 1:47/1 | +0/+0 | 4-27 | 4-27 | compare | - |
| [13:355](public-frame-verification.md) | neither | 309/+0 | 0 | - | 1:53/1 | +0/+0 | - | - | inventory | - |
| [13:356](public-frame-verification.md) | neither | 310/+0 | 0 | - | 1:53/1 | +0/+0 | - | - | inventory | - |
| [13:357](public-frame-verification.md) | bone139 | 311/+0 | 1 | - | 1:56/1 | +1/+0 | 10-28 | - | one source | gap2 |
| [14:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:17/1 | +0/+0 | 3-5 | 3-5 | fresh model | - |
| [14:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:19/2 | +1/+1 | 4-6 | 4-6 | provisional | first? |
| [14:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:29/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [14:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:29/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [14:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:29/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [14:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:29/1 | +0/+0 | 8-12 | 8-12 | fresh model | - |
| [14:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:23/1 | +0/+0 | 8-10 | 8-10 | fresh model | - |
| [14:58](normal-frame-origins.md) | equal | 60/+0 | 0 | 1 | 1:47/1 | +0/+0 | 14-16 | 14-16 | fresh model | - |
| [14:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:47/1 | +0/+0 | 14-16 | 14-16 | fresh model | - |
| [14:62](normal-frame-origins.md) | equal | 64/+0 | 0 | 1 | 1:47/1 | +0/+0 | 14-16 | 14-16 | fresh model | - |
| [14:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:43/1 | +0/+0 | 11-15 | 11-15 | fresh model | - |
| [14:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-8,21-22 | 6-8,21-22 | fresh model | - |
| [14:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:47/1 | +0/+0 | 3-33 | 3-33 | sampled | - |
| [14:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-21 | 19-21 | fresh model | - |
| [14:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 10-12,16-18,23-25,28-30 | 10-12,16-18,23-25,28-30 | fresh model | - |
| [14:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 5-6 | 5-6 | fresh model | - |
| [14:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:59/1 | +0/+0 | 18,20,22,24,26,28,30,32,34,36,38,40,42,44 | 18,20,22,24,26,28,30,32,34,36,38,40,42,44 | fresh model | - |
| [14:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [14:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [14:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 13-14,19-20 | 13-14,19-20 | fresh model | - |
| [14:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [14:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [14:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [14:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 14-15,25-26 | 14-15,25-26 | fresh model | - |
| [14:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [14:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [14:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [14:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [14:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [14:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [14:208](public-frame-verification.md) | neither | 289/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [14:210](public-frame-verification.md) | neither | 291/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [14:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [14:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:78/2 | +1/+1 | 18-23 | 18-23 | provisional | first? |
| [14:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:69/1 | +1/+1 | 11-16 | 11-16 | fresh model | gap2 |
| [14:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [14:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [14:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [14:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [14:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:33/1 | +0/+0 | - | - | inventory | - |
| [14:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 33-37 | 33-37 | fresh model | - |
| [14:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 19-23 | 19-23 | fresh model | - |
| [14:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [14:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [14:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [14:341](public-frame-verification.md) | neither | 37/+0 | 0 | - | 1:6/1 | +0/+0 | - | - | inventory | - |
| [14:342](public-frame-verification.md) | untimed | - | 0 | - | -1:-1/- | +0/+0 | - | - | sentinel | - |
| [14:343](public-frame-verification.md) | neither | 39/+0 | 1 | - | 1:15/1 | +0/+0 | - | - | inventory | - |
| [14:345](public-frame-verification.md) | neither | 37/+0 | 0 | - | 1:6/1 | +0/+0 | - | - | inventory | - |
| [14:346](yoshi-clocks.md) | equal | 295/+0 | 0 | - | 1:39/1 | +0/+0 | 17-21 | 17-21 | compare | - |
| [14:347](public-frame-verification.md) | neither | 296/+0 | 0 | - | 17:19/17 | +0/+0 | - | - | inventory | - |
| [14:349](public-frame-verification.md) | neither | 297/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [14:351](yoshi-clocks.md) | equal | 298/+0 | 0 | - | 1:39/1 | +0/+0 | 17-21 | 17-21 | compare | - |
| [14:357](yoshi-clocks.md) | differ | 302/+0S | 1 | - | 1:2/1 | +0/+0 | 1-2 | 1-59 | compare | frozen |
| [14:358](public-frame-verification.md) | neither | 303/+0 | 1 | - | 1:2/1 | +0/+0 | - | - | inventory | - |
| [14:359](public-frame-verification.md) | neither | 304/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [14:360](public-frame-verification.md) | neither | 305/+0 | 0 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [14:361](public-frame-verification.md) | neither | 306/+0 | 1 | - | 1:2/1 | +0/+0 | - | - | inventory | - |
| [14:362](yoshi-clocks.md) | differ | 307/+0S | 1 | - | 1:2/1 | +0/+0 | 1-2 | 1-59 | compare | frozen |
| [14:364](public-frame-verification.md) | neither | 309/+0 | 0 | - | 1:54/1 | +0/+0 | - | - | inventory | - |
| [14:365](public-frame-verification.md) | neither | 310/+0 | 0 | - | 1:54/1 | +0/+0 | - | - | inventory | - |
| [14:366](yoshi-clocks.md) | equal | 311/+0 | 0 | - | 1:27/1 | +0/+0 | 27 | 27 | compare | - |
| [14:367](public-frame-verification.md) | neither | 312/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [14:368](yoshi-clocks.md) | differ | 313/+0 | 0 | - | 1:20/1 | +0/+0 | 19-20 | 19 | compare | - |
| [15:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:17/1 | +0/+0 | 5-6 | 5-6 | fresh model | - |
| [15:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:19/1 | +1/+1 | 6-7 | 6-7 | fresh model | gap2 |
| [15:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:27/1 | +0/+0 | 6-9 | 6-9 | fresh model | - |
| [15:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:27/1 | +0/+0 | 6-9 | 6-9 | fresh model | - |
| [15:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:27/1 | +0/+0 | 6-9 | 6-9 | fresh model | - |
| [15:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:23/1 | +0/+0 | 8-14 | 8-14 | fresh model | - |
| [15:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:39/1 | +0/+0 | 10-12 | 10-12 | fresh model | - |
| [15:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:44/1 | +0/+0 | 12-20 | 12-20 | fresh model | - |
| [15:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:54/1 | +0/+0 | 7-10 | 7-10 | fresh model | - |
| [15:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:54/1 | +0/+0 | 9-10 | 9-10 | fresh model | - |
| [15:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-28 | 6-28 | fresh model | - |
| [15:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:39/1 | +0/+0 | 7-22 | 7-22 | fresh model | - |
| [15:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 9-12 | 9-12 | fresh model | - |
| [15:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 9-12 | 9-12 | fresh model | - |
| [15:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:49/1 | +0/+0 | 5-6,8-9,11-12,14-15,17-18,20-21,23-24,26-27 | 5-6,8-9,11-12,14-15,17-18,20-21,23-24,26-27 | fresh model | - |
| [15:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [15:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,24-25 | 19-20,24-25 | fresh model | - |
| [15:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [15:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [15:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [15:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,24-26 | 20-21,24-26 | fresh model | - |
| [15:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [15:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [15:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [15:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [15:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [15:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:20/1 | +0/+0 | - | - | inventory | - |
| [15:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/1 | +1/+1 | 7-8 | 7-8 | fresh model | gap2 |
| [15:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-12 | 11-12 | fresh model | gap2 |
| [15:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [15:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [15:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [15:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [15:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:33/1 | +0/+0 | - | - | inventory | - |
| [15:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 43-59 | 43-59 | fresh model | - |
| [15:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 19-23 | 19-23 | fresh model | - |
| [15:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [15:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [15:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [15:265](public-frame-verification.md) | neither | 240/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [15:350](puff-clocks.md) | differ | 304/+0S | 0>1 | - | 1:1/1 | +0/+0 | 1 | 1-59 | compare | no-row |
| [15:358](puff-clocks.md) | differ | 312/+0S | 0>1 | - | 2:2/1 | -1/+0 | 1 | 1-59 | compare | no-row |
| [15:363](puff-clocks.md) | equal | 317/+0 | 0 | - | 1:45/1 | +0/+0 | 12-27 | 12-27 | compare | - |
| [15:364](puff-clocks.md) | equal | 318/+0 | 0 | - | 1:45/1 | +0/+0 | 12-27 | 12-27 | compare | - |
| [15:365](sing-clocks.md) | equal | 319/+0 | ? | - | 1:179/1 | +0/+0 | 28-125 | 28-125 | compare | - |
| [15:366](sing-clocks.md) | differ | 320/+0 | ? | - | 1:97/1 | +0/+0 | 28-97 | 28-125 | compare | - |
| [15:367](puff-clocks.md) | equal | 321/+0 | 0 | - | 1:179/1 | +0/+0 | 28-125 | 28-125 | compare | - |
| [15:368](puff-clocks.md) | differ | 322/+0 | 0 | - | 1:97/1 | +0/+0 | 28-97 | 28-125 | compare | - |
| [15:371](puff-clocks.md) | equal | 325/+0 | 0 | - | 1:249/1 | +0/+0 | 1 | 1 | compare | entry |
| [16:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:29/1 | +0/+0 | 8 | 8 | fresh model | - |
| [16:48](rapid-loop-timers.md) | equal | 50/-1AT | 1 | - | 1:50/1 | +0/+0 | 5,12,19,26,33,40,47 | 5,12,19,26,33,40,47 | history | history |
| [16:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:37/1 | +0/+0 | 10-29 | 10-29 | fresh model | - |
| [16:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:31/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [16:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:28/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [16:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:31/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [16:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:31/1 | +0/+0 | 6-11 | 6-11 | fresh model | - |
| [16:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:29/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [16:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:59/1 | +0/+0 | 18-19 | 18-19 | fresh model | - |
| [16:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:79/1 | +0/+0 | 9-10,13-14,17-18,21-22,25-26,29-30,33-34 | 9-10,13-14,17-18,21-22,25-26,29-30,33-34 | fresh model | - |
| [16:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:59/1 | +0/+0 | 20-21 | 20-21 | fresh model | - |
| [16:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:54/1 | +0/+0 | 5-6,9-10,13-14,17-18,21-22,25-26,29-30,33-34,37-38 | 5-6,9-10,13-14,17-18,21-22,25-26,29-30,33-34,37-38 | fresh model | - |
| [16:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:39/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [16:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:31/1 | +0/+0 | 12-15 | 12-15 | fresh model | - |
| [16:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:37/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [16:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:57/1 | +0/+0 | 18-21 | 18-21 | fresh model | - |
| [16:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [16:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [16:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 18-31 | 18-31 | fresh model | - |
| [16:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [16:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [16:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [16:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-35 | 20-35 | fresh model | - |
| [16:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [16:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [16:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [16:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [16:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [16:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [16:206](public-frame-verification.md) | neither | 287/+0A | 1 | - | 1:1/1 | +0/+0 | - | - | inventory | - |
| [16:208](public-frame-verification.md) | neither | 289/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [16:210](public-frame-verification.md) | neither | 291/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [16:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:139/1 | +0/+0 | - | - | inventory | - |
| [16:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [16:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 9-10 | 9-10 | fresh model | gap2 |
| [16:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [16:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [16:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [16:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [16:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:33/1 | +0/+0 | - | - | inventory | - |
| [16:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 50-52 | 50-52 | fresh model | - |
| [16:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 26-30 | 26-30 | fresh model | - |
| [16:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [16:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [16:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:119/1 | +0/+0 | - | - | inventory | - |
| [16:341](public-frame-verification.md) | neither | 295/+0 | 0 | - | 1:17/1 | +0/+0 | - | - | inventory | - |
| [16:342](mewtwo-clocks.md) | differ | 296/-1AS | 1 | - | 1:7/1 | +1/+0 | 1,5-7 | 1,4-6 | compare | gap2 |
| [16:343](mewtwo-clocks.md) | differ | 297/+0AS | 0>1 | - | 1:7/2 | +1/+0 | 2,4,7 | 1-2,5-7 | provisional | second? |
| [16:344](public-frame-verification.md) | neither | 298/+0 | 1 | - | 1:7/1 | +0/+0 | - | - | inventory | - |
| [16:345](public-frame-verification.md) | neither | 299/+0 | 1 | - | 1:23/1 | +0/+0 | - | - | inventory | - |
| [16:346](public-frame-verification.md) | neither | 300/+0 | 0 | - | 1:17/1 | +0/+0 | - | - | inventory | - |
| [16:347](mewtwo-clocks.md) | differ | 301/+0AS | 1 | - | 1:7/1 | +1/+0 | 1,5-7 | 1-2,5-7 | compare | gap2 |
| [16:348](mewtwo-clocks.md) | differ | 302/+0AS | 0>1 | - | 1:7/2 | +1/+0 | 2,4,7 | 1-2,5-7 | provisional | second? |
| [16:350](public-frame-verification.md) | neither | 304/+0 | 1 | - | 1:23/1 | +0/+0 | - | - | inventory | - |
| [16:351](mewtwo-clocks.md) | equal | 305/+0 | 0 | - | 1:55/1 | +0/+0 | 12-15 | 12-15 | compare | - |
| [16:352](mewtwo-clocks.md) | equal | 306/+0 | 0 | - | 1:55/1 | +0/+0 | 12-15 | 12-15 | compare | - |
| [16:353](public-frame-verification.md) | neither | 307/+0 | 0 | - | 1:7/1 | +0/+0 | - | - | inventory | - |
| [16:356](public-frame-verification.md) | neither | 310/+0 | 0 | - | 1:7/1 | +0/+0 | - | - | inventory | - |
| [16:357](public-frame-verification.md) | neither | 309/+0 | 0 | - | 34:34/34 | +0/+0 | - | - | inventory | - |
| [16:358](public-frame-verification.md) | neither | 311/+0 | 0 | - | 1:15/1 | +0/+0 | - | - | inventory | - |
| [16:359](public-frame-verification.md) | neither | 312/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [16:360](public-frame-verification.md) | neither | 313/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [17:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:15/1 | +0/+0 | 2-3 | 2-3 | fresh model | - |
| [17:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:17/2 | +1/+1 | 3-4 | 3-4 | provisional | first? |
| [17:46](normal-frame-origins.md) | equal | 48/+0 | 1 | 0 | 1:29/2 | +1/+1 | 5-6 | 5-6 | provisional | first? |
| [17:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:32/1 | +0/+0 | 4-8 | 4-8 | fresh model | - |
| [17:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:31/1 | +0/+0 | 4-8 | 4-8 | fresh model | - |
| [17:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:31/1 | +0/+0 | 4-8 | 4-8 | fresh model | - |
| [17:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:29/1 | +0/+0 | 4-12 | 4-12 | fresh model | - |
| [17:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:34/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [17:58](normal-frame-origins.md) | equal | 60/+0 | 0 | 1 | 1:41/1 | +0/+0 | 12-13 | 12-13 | fresh model | - |
| [17:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:41/1 | +0/+0 | 12-13 | 12-13 | fresh model | - |
| [17:62](normal-frame-origins.md) | equal | 64/+0 | 0 | 1 | 1:41/1 | +0/+0 | 12-13 | 12-13 | fresh model | - |
| [17:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:39/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [17:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:37/1 | +0/+0 | 5-6,14-15 | 5-6,14-15 | fresh model | - |
| [17:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:45/1 | +0/+0 | 3-31 | 3-31 | fresh model | - |
| [17:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:34/1 | +0/+0 | 7-10 | 7-10 | fresh model | - |
| [17:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:28/1 | +0/+0 | 6-17 | 6-17 | fresh model | - |
| [17:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:33/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [17:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:32/1 | +0/+0 | 10-14 | 10-14 | fresh model | - |
| [17:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [17:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [17:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,24-25 | 20-21,24-25 | fresh model | - |
| [17:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [17:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [17:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [17:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,25-26 | 19-20,25-26 | fresh model | - |
| [17:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [17:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [17:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [17:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [17:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [17:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [17:206](public-frame-verification.md) | neither | 287/+0A | 1 | - | 1:13/1 | +0/+0 | - | - | inventory | - |
| [17:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [17:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [17:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:119/1 | +0/+0 | - | - | inventory | - |
| [17:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [17:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-12 | 11-12 | fresh model | gap2 |
| [17:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [17:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [17:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [17:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [17:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [17:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 40-44 | 40-44 | fresh model | - |
| [17:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 24-36 | 24-36 | fresh model | - |
| [17:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [17:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [17:264](branch-frame-origins.md) | equal | 239/+0 | 1 | - | 1:69/2 | +1/+1 | 46 | 46 | provisional | first? |
| [17:341](public-frame-verification.md) | neither | 295/+0 | 0 | - | 1:46/1 | +0/+0 | - | - | inventory | - |
| [17:342](public-frame-verification.md) | neither | 296/+0 | 0 | - | 1:46/1 | +0/+0 | - | - | inventory | - |
| [17:343](public-frame-verification.md) | neither | 297/+0 | 0 | - | 1:17/1 | +0/+0 | - | - | inventory | - |
| [17:346](public-frame-verification.md) | neither | 302/+0 | 1 | - | 1:40/1 | +0/+0 | - | - | inventory | - |
| [17:347](luigi-clocks.md) | poses | 299/+0 | 1 | - | 1:3/1 | +0/+1 | - | 5-44 | one source | no-row |
| [17:348](luigi-clocks.md) | poses | 300/+0 | 1 | - | 1:3/1 | +0/+1 | - | 5-44 | one source | no-row |
| [17:349](public-frame-verification.md) | neither | 303/+0 | 0 | - | 1:17/1 | +0/+0 | - | - | inventory | - |
| [17:351](luigi-clocks.md) | slots | 301/+0 | 0>1 | - | 4:43/5 | +1/+0 | 5-44 | - | one source | - |
| [17:352](public-frame-verification.md) | neither | 307/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [17:353](luigi-clocks.md) | poses | 305/+0 | 1 | - | 1:3/1 | +0/+1 | - | 5-44 | one source | no-row |
| [17:354](luigi-clocks.md) | poses | 306/+0 | 1 | - | 1:3/1 | +0/+1 | - | 5-44 | one source | no-row |
| [17:355](luigi-clocks.md) | equal | 308/+0 | 0 | - | 1:39/1 | +0/+0 | 5-23 | 5-23 | compare | - |
| [17:356](luigi-clocks.md) | equal | 309/+0 | 0 | - | 1:39/1 | +0/+0 | 5-23 | 5-23 | compare | - |
| [17:357](luigi-clocks.md) | equal | 310/+0 | 0 | - | 1:79/1 | +0/+0 | 6-29,43 | 6-29,43 | compare | - |
| [17:358](luigi-clocks.md) | equal | 311/+0 | 0 | - | 1:79/1 | +0/+0 | 6-29,43 | 6-29,43 | compare | - |
| [18:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:27/1 | +0/+0 | 4-7 | 4-7 | fresh model | - |
| [18:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:27/1 | +1/+1 | 5-9 | 5-9 | fresh model | gap2 |
| [18:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:49/1 | +0/+0 | 12-15 | 12-15 | fresh model | - |
| [18:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:35/1 | +0/+0 | 7-10 | 7-10 | fresh model | - |
| [18:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:39/1 | +0/+0 | 6-12 | 6-12 | fresh model | - |
| [18:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:49/1 | +0/+0 | 7-9 | 7-9 | fresh model | - |
| [18:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:49/1 | +0/+0 | 10-13 | 10-13 | fresh model | - |
| [18:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:54/1 | +0/+0 | 13-16 | 13-16 | fresh model | - |
| [18:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:64/1 | +0/+0 | 5-7,20-22 | 5-7,20-22 | fresh model | - |
| [18:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-7,15-21 | 6-7,15-21 | fresh model | - |
| [18:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:33/1 | +0/+0 | 4-7 | 4-7 | fresh model | - |
| [18:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 7-11 | 7-11 | fresh model | - |
| [18:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:45/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [18:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:59/1 | +0/+0 | 6-9 | 6-9 | fresh model | - |
| [18:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [18:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [18:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-23,30-31 | 20-23,30-31 | fresh model | - |
| [18:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [18:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [18:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [18:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 22-23,27-28 | 22-23,27-28 | fresh model | - |
| [18:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [18:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [18:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [18:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [18:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [18:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [18:206](public-frame-verification.md) | neither | 287/+0A | 1 | - | 1:2/1 | +0/+0 | - | - | inventory | - |
| [18:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [18:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [18:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/1 | +1/+1 | 7-8 | 7-8 | fresh model | gap2 |
| [18:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 10-11 | 10-11 | fresh model | gap2 |
| [18:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [18:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [18:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [18:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:58/1 | +0/+0 | - | - | inventory | - |
| [18:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [18:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 24-27 | 24-27 | fresh model | - |
| [18:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:78/1 | +0/+0 | - | - | inventory | - |
| [18:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:48/1 | +0/+0 | - | - | inventory | - |
| [18:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:92/1 | +0/+0 | - | - | inventory | - |
| [18:343](sword-special-clocks.md) | equal | 297/+0 | 0 | - | 1:33/1 | +0/+0 | 5-10 | 5-10 | compare | - |
| [18:344](sword-special-clocks.md) | equal | 298/+0 | 0 | - | 1:33/1 | +0/+0 | 5-10 | 5-10 | compare | - |
| [18:347](sword-special-clocks.md) | equal | 301/+0 | 0 | - | 1:33/1 | +0/+0 | 5-10 | 5-10 | compare | - |
| [18:349](branch-frame-origins.md) | equal | 303/+0 | 0 | - | 1:29/1 | +0/+0 | 6-8 | 6-8 | compare | - |
| [18:350](branch-frame-origins.md) | equal | 304/+0 | 1 | - | 1:39/1 | +1/+1 | 12-15 | 12-15 | compare | gap2 |
| [18:351](branch-frame-origins.md) | equal | 305/+0 | 1 | - | 1:39/1 | +1/+1 | 14-16 | 14-16 | compare | gap2 |
| [18:352](branch-frame-origins.md) | equal | 306/+0 | 1 | - | 1:45/1 | +1/+1 | 13-17 | 13-17 | compare | gap2 |
| [18:353](branch-frame-origins.md) | equal | 307/+0 | 1 | - | 1:45/1 | +1/+1 | 11-14 | 11-14 | compare | gap2 |
| [18:354](branch-frame-origins.md) | equal | 308/+0 | 1 | - | 1:45/1 | +1/+1 | 15-18 | 15-18 | compare | gap2 |
| [18:355](branch-frame-origins.md) | equal | 309/+0 | 1 | - | 1:49/1 | +1/+1 | 20-25 | 20-25 | compare | gap2 |
| [18:356](branch-frame-origins.md) | equal | 310/+0 | 1 | - | 1:49/1 | +1/+1 | 23-26 | 23-26 | compare | gap2 |
| [18:357](branch-frame-origins.md) | equal | 311/+0 | 1 | - | 1:59/1 | +1/+1 | 13-15,19-21,25-27,31-33,37-38 | 13-15,19-21,25-27,31-33,37-38 | compare | gap2 |
| [18:358](branch-frame-origins.md) | equal | 312/+0 | 0 | - | 1:29/1 | +0/+0 | 6-8 | 6-8 | compare | - |
| [18:359](branch-frame-origins.md) | equal | 313/+0 | 1 | - | 1:39/1 | +1/+1 | 12-15 | 12-15 | compare | gap2 |
| [18:360](branch-frame-origins.md) | equal | 314/+0 | 1 | - | 1:39/1 | +1/+1 | 14-16 | 14-16 | compare | gap2 |
| [18:361](branch-frame-origins.md) | equal | 315/+0 | 1 | - | 1:45/1 | +1/+1 | 13-17 | 13-17 | compare | gap2 |
| [18:362](branch-frame-origins.md) | equal | 316/+0 | 1 | - | 1:45/1 | +1/+1 | 11-14 | 11-14 | compare | gap2 |
| [18:363](branch-frame-origins.md) | equal | 317/+0 | 1 | - | 1:45/1 | +1/+1 | 15-18 | 15-18 | compare | gap2 |
| [18:364](branch-frame-origins.md) | equal | 318/+0 | 1 | - | 1:49/1 | +1/+1 | 20-25 | 20-25 | compare | gap2 |
| [18:365](branch-frame-origins.md) | equal | 319/+0 | 1 | - | 1:49/1 | +1/+1 | 23-26 | 23-26 | compare | gap2 |
| [18:366](branch-frame-origins.md) | equal | 320/+0 | 1 | - | 1:59/1 | +1/+1 | 13-15,19-21,25-27,31-33,37-38 | 13-15,19-21,25-27,31-33,37-38 | compare | gap2 |
| [18:367](sword-special-clocks.md) | equal | 321/+0 | 0 | - | 1:39/1 | +0/+0 | 5-10 | 5-10 | compare | - |
| [18:368](sword-special-clocks.md) | equal | 322/+0 | 0 | - | 1:39/1 | +0/+0 | 5-10 | 5-10 | compare | - |
| [18:369](public-frame-verification.md) | neither | 323/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [18:371](public-frame-verification.md) | neither | 325/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [19:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:29/1 | +0/+0 | 11,13,15 | 11,13,15 | fresh model | - |
| [19:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:37/1 | +0/+0 | 6-13 | 6-13 | fresh model | - |
| [19:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:36/1 | +0/+0 | 12-14 | 12-14 | fresh model | - |
| [19:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:36/1 | +0/+0 | 12-14 | 12-14 | fresh model | - |
| [19:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:36/1 | +0/+0 | 12-14 | 12-14 | fresh model | - |
| [19:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:43/1 | +0/+0 | 10-24 | 10-24 | fresh model | - |
| [19:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:31/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [19:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:39/1 | +0/+0 | 16,18,20,22,24 | 16,18,20,22,24 | fresh model | - |
| [19:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:56/1 | +0/+0 | 5,7,9,11,13,15,24,26,28,30,32,34 | 5,7,9,11,13,15,24,26,28,30,32,34 | fresh model | - |
| [19:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:39/1 | +0/+0 | 4-7,13-16 | 4-7,13-16 | fresh model | - |
| [19:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-7,10-11,14-15,18-19,22-23,26-27 | 6-7,10-11,14-15,18-19,22-23,26-27 | fresh model | - |
| [19:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:39/1 | +0/+0 | 8-11 | 8-11 | fresh model | - |
| [19:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:35/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [19:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:53/1 | +0/+0 | 14-16 | 14-16 | fresh model | - |
| [19:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:43/1 | +0/+0 | 14-17 | 14-17 | fresh model | - |
| [19:183](public-frame-verification.md) | neither | 183/+0 | 0>1 | - | 1:26/1 | +0/+0 | - | - | inventory | - |
| [19:186](public-frame-verification.md) | neither | 186/+0 | 0>1 | - | 1:30/1 | +0/+0 | - | - | inventory | - |
| [19:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 17-19,25-27 | 17-19,25-27 | fresh model | - |
| [19:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [19:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [19:191](public-frame-verification.md) | neither | 191/+0 | 0>1 | - | 1:26/1 | +0/+0 | - | - | inventory | - |
| [19:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 17-18,25-26 | 17-18,25-26 | fresh model | - |
| [19:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [19:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [19:199](public-frame-verification.md) | neither | 199/+0 | 0 | - | 1:26/1 | +0/+0 | - | - | inventory | - |
| [19:200](public-frame-verification.md) | neither | 200/+0 | 0 | - | 1:40/1 | +0/+0 | - | - | inventory | - |
| [19:201](public-frame-verification.md) | neither | 201/+0 | 0 | - | 1:40/1 | +0/+0 | - | - | inventory | - |
| [19:212](normal-frame-origins.md) | equal | 242/+1 | 0>1 | 0 | 1:30/1 | +0/+0 | 12-13 | 12-13 | sampled | - |
| [19:214](normal-frame-origins.md) | equal | 243/+1 | 0>1 | 0 | 1:40/1 | +0/+0 | 12-13 | 12-13 | sampled | - |
| [19:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [19:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [19:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [19:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [19:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [19:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 34-39 | 34-39 | fresh model | - |
| [19:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:53/1 | +0/+0 | 27-30 | 27-30 | fresh model | - |
| [19:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [19:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:50/1 | +0/+0 | - | - | inventory | - |
| [19:341](zelda-clocks.md) | equal | 295/+0 | 0 | - | 1:59/1 | +0/+0 | 12,15,18,21,24,27 | 12,15,18,21,24,27 | compare | - |
| [19:342](zelda-clocks.md) | equal | 296/+1 | 0 | - | 2:60/1 | -1/-1 | 12,15,18,21,24,27 | 12,15,18,21,24,27 | compare | - |
| [19:343](public-frame-verification.md) | neither | 297/+0 | 0 | - | 1:24/1 | +0/+0 | - | - | inventory | - |
| [19:344](public-frame-verification.md) | neither | 298/+0A | 0 | - | 1:15/1 | +0/+0 | - | - | inventory | - |
| [19:345](public-frame-verification.md) | neither | 299/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [19:346](public-frame-verification.md) | neither | 300/+0 | 0 | - | 2:25/2 | +0/+0 | - | - | inventory | - |
| [19:347](public-frame-verification.md) | neither | 301/+0A | 1 | - | 1:12/1 | +0/+0 | - | - | inventory | - |
| [19:348](public-frame-verification.md) | neither | 302/+0 | 0 | - | 1:40/1 | +0/+0 | - | - | inventory | - |
| [19:349](zelda-clocks.md) | equal | 303/+0 | 0 | - | 1:33/1 | +0/+0 | 10-11 | 10-11 | compare | - |
| [19:352](zelda-clocks.md) | equal | 305/+0 | 0 | - | 1:33/1 | +0/+0 | 10-11 | 10-11 | compare | - |
| [19:353](zelda-clocks.md) | poses | 305/+0 | 0 | - | 35:54/35 | +0/+0 | - | 10-11 | one source | no-row |
| [19:354](zelda-clocks.md) | poses | 306/+0 | 0 | - | 2:62/1 | -1/+0 | - | 1 | sampled | entry, carry? |
| [19:355](public-frame-verification.md) | neither | 307/+0 | 0 | - | 1:43/1 | +0/+0 | - | - | inventory | - |
| [20:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:23/1 | +0/+0 | 6-8 | 6-8 | fresh model | - |
| [20:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:21/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [20:46](normal-frame-origins.md) | equal | 48/+0 | 1 | 0 | 1:49/2 | +1/+1 | 7-11 | 7-11 | provisional | first? |
| [20:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:53/1 | +0/+0 | 7-12 | 7-12 | fresh model | - |
| [20:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:33/1 | +0/+0 | 11-13 | 11-13 | fresh model | - |
| [20:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-15 | 9-15 | fresh model | - |
| [20:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:39/1 | +0/+0 | 14-16 | 14-16 | fresh model | - |
| [20:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:49/1 | +0/+0 | 15-17 | 15-17 | fresh model | - |
| [20:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:60/1 | +0/+0 | 11-14,26-28,40-44 | 11-14,26-28,40-44 | fresh model | - |
| [20:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:49/1 | +0/+0 | 9-11,21-23 | 9-11,21-23 | fresh model | - |
| [20:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:39/1 | +0/+0 | 4-27 | 4-27 | fresh model | - |
| [20:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:55/1 | +0/+0 | 14-33 | 14-33 | fresh model | - |
| [20:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 6-9,18-23 | 6-9,18-23 | fresh model | - |
| [20:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:69/1 | +0/+0 | 5-49 | 5-49 | fresh model | - |
| [20:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:89/1 | +0/+0 | 13-64 | 13-64 | fresh model | - |
| [20:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [20:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [20:187](normal-frame-origins.md) | equal | 187/+0 | ? | 1 | 1:49/1 | +0/+0 | 19-20,28-29 | 19-20,28-29 | fresh model | - |
| [20:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [20:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [20:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [20:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 15-16,24-26 | 15-16,24-26 | fresh model | - |
| [20:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [20:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [20:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [20:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [20:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [20:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [20:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [20:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [20:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [20:212](public-frame-verification.md) | bone139 | 242/+0 | 1 | - | 1:84/2 | +1/+0 | 11-14 | - | provisional | first? |
| [20:214](public-frame-verification.md) | bone139 | 243/+0 | 1 | - | 1:94/1 | +1/+0 | 14-17 | - | one source | gap2 |
| [20:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [20:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:37/1 | +0/+0 | - | - | inventory | - |
| [20:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [20:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [20:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [20:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 50-55 | 50-55 | fresh model | - |
| [20:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 27-29 | 27-29 | fresh model | - |
| [20:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [20:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:48/1 | +0/+0 | - | - | inventory | - |
| [20:341](normal-frame-origins.md) | equal | 295/+0 | 0 | 1 | 1:39/1 | +0/+0 | 10-13 | 10-13 | fresh model | - |
| [20:342](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:199/1 | +0/+0 | - | - | inventory | - |
| [20:343](public-frame-verification.md) | neither | 240/+0 | 1 | - | 1:199/1 | +0/+0 | - | - | inventory | - |
| [20:344](public-frame-verification.md) | neither | 296/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [20:345](public-frame-verification.md) | neither | 297/+0AS | 0 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [20:346](public-frame-verification.md) | neither | 298/+0 | 1 | - | 1:24/1 | +0/+0 | - | - | inventory | - |
| [20:347](public-frame-verification.md) | neither | 299/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [20:348](public-frame-verification.md) | neither | 300/+0AS | 0 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [20:349](public-frame-verification.md) | neither | 301/+0 | 1 | - | 1:24/1 | +0/+0 | - | - | inventory | - |
| [20:350](public-frame-verification.md) | neither | 302/+0 | 0 | - | 1:45/1 | +0/+0 | - | - | inventory | - |
| [20:351](public-frame-verification.md) | neither | 303/+0 | 0 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [20:353](public-frame-verification.md) | neither | 305/+0 | 0 | - | 1:45/1 | +0/+0 | - | - | inventory | - |
| [20:354](public-frame-verification.md) | neither | 306/+0 | 0 | - | 1:19/1 | +0/+0 | - | - | inventory | - |
| [20:356](link-clocks.md) | equal | 308/+0 | 0 | - | 1:79/1 | +0/+0 | 8-44 | 8-44 | compare | - |
| [20:357](link-clocks.md) | equal | 309/+0 | 0 | - | 1:79/1 | +0/+0 | 8-13,16-20,22-27,31-37,46-50 | 8-13,16-20,22-27,31-37,46-50 | compare | - |
| [20:358](public-frame-verification.md) | neither | 310/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [20:359](public-frame-verification.md) | neither | 311/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [20:360](public-frame-verification.md) | bone139 | 312/+0 | 1 | - | 1:59/2 | +1/+0 | 11-15 | - | provisional | first? |
| [21:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:15/1 | +0/+0 | 2-3 | 2-3 | fresh model | - |
| [21:50](normal-frame-origins.md) | equal | 52/+0 | ? | 1 | 1:43/1 | +0/+0 | 6-25 | 6-25 | fresh model | - |
| [21:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:29/1 | +0/+0 | 4-8 | 4-8 | fresh model | - |
| [21:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:29/1 | +0/+0 | 4-8 | 4-8 | fresh model | - |
| [21:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:30/1 | +0/+0 | 4-13 | 4-13 | fresh model | - |
| [21:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:34/1 | +0/+0 | 5-8 | 5-8 | fresh model | - |
| [21:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:41/1 | +0/+0 | 12-16 | 12-16 | fresh model | - |
| [21:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:39/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [21:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:37/1 | +0/+0 | 5-6,14-15 | 5-6,14-15 | fresh model | - |
| [21:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:44/1 | +0/+0 | 3-31 | 3-31 | fresh model | - |
| [21:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:53/1 | +0/+0 | 18-22 | 18-22 | fresh model | - |
| [21:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:28/1 | +0/+0 | 6-16 | 6-16 | fresh model | - |
| [21:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:33/1 | +0/+0 | 4-9 | 4-9 | fresh model | - |
| [21:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:38/1 | +0/+0 | 10-11,13-14,16-17,19-20,22-23,25-26,28-29 | 10-11,13-14,16-17,19-20,22-23,25-26,28-29 | fresh model | - |
| [21:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [21:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [21:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,24-25 | 20-21,24-25 | fresh model | - |
| [21:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [21:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [21:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [21:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,25-26 | 19-20,25-26 | fresh model | - |
| [21:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [21:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [21:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [21:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [21:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [21:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [21:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-12 | 11-12 | fresh model | gap2 |
| [21:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [21:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [21:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 40-44 | 40-44 | fresh model | - |
| [21:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 24-36 | 24-36 | fresh model | - |
| [21:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [21:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [21:341](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:84/1 | +0/+0 | - | - | inventory | - |
| [21:343](public-frame-verification.md) | neither | 295/+0 | 0 | - | 1:43/1 | +0/+0 | - | - | inventory | - |
| [21:344](public-frame-verification.md) | neither | 296/+0 | 0 | - | 1:43/1 | +0/+0 | - | - | inventory | - |
| [21:345](plumber-clocks.md) | equal | 297/+0 | 0 | - | 1:35/1 | +0/+0 | 12-14 | 12-14 | compare | - |
| [21:346](plumber-clocks.md) | equal | 298/+0 | 0 | - | 1:35/1 | +0/+0 | 12-14 | 12-14 | compare | - |
| [21:347](plumber-clocks.md) | equal | 299/+0 | 0 | - | 1:37/1 | +0/+0 | 3-21 | 3-21 | compare | - |
| [21:348](plumber-clocks.md) | equal | 300/+0 | 0 | - | 1:37/1 | +0/+0 | 3-21 | 3-21 | compare | - |
| [21:349](plumber-clocks.md) | differ | 301/+0 | 0 | - | 10:79/10 | +0/+0 | 14,21,28-29,38-39 | 8,14,21,28-29,38-39 | compare | - |
| [21:350](plumber-clocks.md) | equal | 302/+0 | 0 | - | 1:79/1 | +0/+0 | 8,14,21,28-29,38-39 | 8,14,21,28-29,38-39 | compare | - |
| [22:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:17/1 | +0/+0 | 2-3 | 2-3 | fresh model | - |
| [22:45](normal-frame-origins.md) | equal | 47/+0 | 1 | 0 | 1:19/1 | +1/+1 | 3-4 | 3-4 | fresh model | gap2 |
| [22:48](rapid-loop-timers.md) | equal | 50/+0AT | 1 | - | 1:35/1 | +1/+1 | 3-4,10-11,17-18,24-25,31-32 | 3-4,10-11,17-18,24-25,31-32 | compare | gap2 |
| [22:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:39/1 | +0/+0 | 4-17 | 4-17 | fresh model | - |
| [22:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:26/1 | +0/+0 | 5-9 | 5-9 | fresh model | - |
| [22:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:26/1 | +0/+0 | 5-9 | 5-9 | fresh model | - |
| [22:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:26/1 | +0/+0 | 5-9 | 5-9 | fresh model | - |
| [22:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:23/1 | +0/+0 | 5-11 | 5-11 | fresh model | - |
| [22:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:29/1 | +0/+0 | 7-9 | 7-9 | fresh model | - |
| [22:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:39/1 | +0/+0 | 12-21 | 12-21 | fresh model | - |
| [22:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:43/1 | +0/+0 | 7-15 | 7-15 | fresh model | - |
| [22:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:49/1 | +0/+0 | 6-10 | 6-10 | fresh model | - |
| [22:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:49/1 | +0/+0 | 4-31 | 4-31 | fresh model | - |
| [22:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:59/1 | +0/+0 | 6-8,16-18,24-26,33-35,43-45 | 6-8,16-18,24-26,33-35,43-45 | fresh model | - |
| [22:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 4-19 | 4-19 | fresh model | - |
| [22:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 8-9,11-14 | 8-9,11-14 | fresh model | - |
| [22:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:49/1 | +0/+0 | 5-24 | 5-24 | fresh model | - |
| [22:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [22:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [22:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 17-19,24-26 | 17-19,24-26 | fresh model | - |
| [22:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [22:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [22:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [22:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,25-26 | 19-20,25-26 | fresh model | - |
| [22:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [22:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [22:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [22:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [22:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [22:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [22:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [22:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [22:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/1 | +1/+1 | 7-8 | 7-8 | fresh model | gap2 |
| [22:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 12-13 | 12-13 | fresh model | gap2 |
| [22:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [22:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [22:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [22:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [22:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [22:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 57-59 | 57-59 | fresh model | - |
| [22:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 25-34 | 25-34 | fresh model | - |
| [22:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [22:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [22:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:114/1 | +0/+0 | - | - | inventory | - |
| [22:341](public-frame-verification.md) | neither | 295/+0 | 0 | - | 1:6/1 | +0/+0 | - | - | inventory | - |
| [22:342](public-frame-verification.md) | neither | 296/+0 | 1 | - | 1:24/1 | +0/+0 | - | - | inventory | - |
| [22:343](public-frame-verification.md) | neither | 297/+0 | 1 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [22:344](public-frame-verification.md) | neither | 298/+0 | 0 | - | 1:4/1 | +0/+0 | - | - | inventory | - |
| [22:345](public-frame-verification.md) | neither | 299/+0 | 1 | - | 1:16/1 | +0/+0 | - | - | inventory | - |
| [22:346](public-frame-verification.md) | neither | 300/+0 | 1 | - | 1:21/1 | +0/+0 | - | - | inventory | - |
| [22:347](public-frame-verification.md) | neither | 301/+0 | 0 | - | 1:15/1 | +0/+0 | - | - | inventory | - |
| [22:348](public-frame-verification.md) | slots | 302/+0 | 1 | - | 1:4/1 | +0/+0 | 3-4 | - | one source | - |
| [22:349](public-frame-verification.md) | slots | 303/+0 | 1 | - | 1:40/1 | +0/+0 | 1-2 | - | one source | - |
| [22:350](public-frame-verification.md) | neither | 304/+0 | 0 | - | 1:15/1 | +0/+0 | - | - | inventory | - |
| [22:351](public-frame-verification.md) | slots | 305/+0 | 1 | - | 1:4/1 | +0/+0 | 3-4 | - | one source | - |
| [22:352](public-frame-verification.md) | slots | 306/+0 | 1 | - | 1:40/1 | +0/+0 | 1-2 | - | one source | - |
| [22:353](public-frame-verification.md) | neither | 307/+0 | 0 | - | 1:42/1 | +0/+0 | - | - | inventory | - |
| [22:354](public-frame-verification.md) | neither | 308/+0 | 0 | - | 1:42/1 | +0/+0 | - | - | inventory | - |
| [22:356](space-animal-clocks.md) | differ | 309/+0T | 1 | - | 1:22/1 | +0/+1 | 1-22 | 2-30 | compare | - |
| [22:358](public-frame-verification.md) | neither | 311/+0 | 1 | - | 1:20/1 | +0/+0 | - | - | inventory | - |
| [22:360](space-animal-clocks.md) | equal | 313/+0 | 0 | - | 1:3/1 | +0/+0 | 1 | 1 | compare | entry |
| [22:365](space-animal-clocks.md) | equal | 317/+0 | 0 | - | 1:3/1 | +0/+0 | 1 | 1 | compare | entry |
| [23:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:21/1 | +0/+0 | 2-3 | 2-3 | fresh model | - |
| [23:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:49/1 | +0/+0 | 5-16 | 5-16 | fresh model | - |
| [23:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:29/1 | +0/+0 | 5-14 | 5-14 | fresh model | - |
| [23:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:29/1 | +0/+0 | 5-14 | 5-14 | fresh model | - |
| [23:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:29/1 | +0/+0 | 5-14 | 5-14 | fresh model | - |
| [23:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:23/1 | +0/+0 | 7-14 | 7-14 | fresh model | - |
| [23:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:21/1 | +0/+0 | 7-9 | 7-9 | fresh model | - |
| [23:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:49/1 | +0/+0 | 16-33 | 16-33 | fresh model | - |
| [23:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:43/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [23:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:54/1 | +0/+0 | 7-13 | 7-13 | fresh model | - |
| [23:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:39/1 | +0/+0 | 3-28 | 3-28 | fresh model | - |
| [23:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:39/1 | +0/+0 | 10-12,14-16,18-20,22-24 | 10-12,14-16,18-20,22-24 | fresh model | - |
| [23:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:52/1 | +0/+0 | 4-37 | 4-37 | fresh model | - |
| [23:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:27/1 | +0/+0 | 4-9 | 4-9 | fresh model | - |
| [23:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:51/1 | +0/+0 | 14-26 | 14-26 | fresh model | - |
| [23:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [23:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [23:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 13-14,18-19 | 13-14,18-19 | fresh model | - |
| [23:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [23:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [23:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [23:194](public-frame-verification.md) | neither | 194/+0 | 1 | - | 1:30/1 | +0/+0 | - | - | inventory | - |
| [23:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:50/1 | +0/+0 | 17-18,23-24 | 17-18,23-24 | fresh model | - |
| [23:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:36/1 | +0/+0 | - | - | inventory | - |
| [23:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [23:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [23:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [23:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [23:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [23:206](public-frame-verification.md) | neither | 287/+0A | 1 | - | 1:9/1 | +0/+0 | - | - | inventory | - |
| [23:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [23:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [23:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:119/1 | +0/+0 | - | - | inventory | - |
| [23:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [23:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-12 | 11-12 | fresh model | gap2 |
| [23:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [23:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [23:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:22/1 | +0/+0 | - | - | inventory | - |
| [23:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [23:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [23:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 54-59 | 54-59 | fresh model | - |
| [23:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:53/1 | +0/+0 | 22-24 | 22-24 | fresh model | - |
| [23:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [23:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [23:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [23:265](public-frame-verification.md) | neither | 240/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [23:341](public-frame-verification.md) | neither | 295/+0 | 0 | - | 1:57/1 | +0/+0 | - | - | inventory | - |
| [23:342](public-frame-verification.md) | neither | 296/+0 | 0 | - | 1:57/1 | +0/+0 | - | - | inventory | - |
| [23:343](public-frame-verification.md) | neither | 297/+0 | 0 | - | 1:13/1 | +0/+0 | - | - | inventory | - |
| [23:344](public-frame-verification.md) | neither | 298/+0AS | 1 | - | 1:5/1 | +0/+0 | - | - | inventory | - |
| [23:346](public-frame-verification.md) | neither | 301/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [23:347](pikachu-witnesses.md) | poses | 299/+0 | 1 | - | 1:3/1 | +0/+1 | - | 5-40 | one source | no-row |
| [23:348](public-frame-verification.md) | neither | 302/+0 | 0 | - | 1:13/1 | +0/+0 | - | - | inventory | - |
| [23:349](public-frame-verification.md) | neither | 303/+0AS | 1 | - | 1:5/1 | +0/+0 | - | - | inventory | - |
| [23:350](pikachu-witnesses.md) | slots | 300/+0 | 0>1 | - | 4:39/5 | +1/+0 | 5-40 | - | one source | - |
| [23:351](public-frame-verification.md) | neither | 305/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [23:352](pikachu-witnesses.md) | poses | 304/+0 | 1 | - | 1:3/1 | +0/+1 | - | 5-40 | one source | no-row |
| [23:353](public-frame-verification.md) | neither | 306/+0 | 0 | - | 1:13/1 | +0/+0 | - | - | inventory | - |
| [23:356](public-frame-verification.md) | neither | 309/+0 | 0 | - | 1:13/1 | +0/+0 | - | - | inventory | - |
| [23:357](public-frame-verification.md) | neither | 310/+0 | 0 | - | 14:14/14 | +0/+0 | - | - | inventory | - |
| [23:358](public-frame-verification.md) | neither | 311/+0 | 1 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [23:359](public-frame-verification.md) | neither | 312/+0 | 0 | - | 1:17/1 | +0/+0 | - | - | inventory | - |
| [23:360](public-frame-verification.md) | neither | 313/+0A | 1 | - | 1:9/1 | +0/+0 | - | - | inventory | - |
| [23:361](pikachu-witnesses.md) | differ | 314/+0A | 1 | - | 1:9/1 | +1/+0 | 1,3-9 | 1-9 | compare | gap2 |
| [23:362](public-frame-verification.md) | neither | 315/+0 | 1 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [23:363](public-frame-verification.md) | neither | 316/+0 | 0 | - | 1:17/1 | +0/+0 | - | - | inventory | - |
| [23:364](public-frame-verification.md) | neither | 317/+0A | 1 | - | 1:9/1 | +0/+0 | - | - | inventory | - |
| [23:365](pikachu-witnesses.md) | differ | 318/+0A | 1 | - | 1:9/1 | +1/+0 | 1,3-9 | 1-9 | compare | gap2 |
| [23:366](public-frame-verification.md) | neither | 319/+0 | 1 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [24:50](normal-frame-origins.md) | equal | 52/+0 | 0 | 1 | 1:37/1 | +0/+0 | 6-29 | 6-29 | fresh model | - |
| [24:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:44/1 | +0/+0 | 13-30 | 13-30 | fresh model | - |
| [24:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-29 | 9-29 | fresh model | - |
| [24:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:44/1 | +0/+0 | 24-28 | 24-28 | fresh model | - |
| [24:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:34/1 | +0/+0 | 15-19 | 15-19 | fresh model | - |
| [24:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:44/1 | +0/+0 | 10-32 | 10-32 | fresh model | - |
| [24:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:49/1 | +0/+0 | 12-38 | 12-38 | fresh model | - |
| [24:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [24:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [24:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,33-34 | 20-21,33-34 | fresh model | - |
| [24:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [24:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [24:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [24:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,32-33 | 20-21,32-33 | fresh model | - |
| [24:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [24:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [24:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [24:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:55/1 | +0/+0 | - | - | inventory | - |
| [24:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [24:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [24:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:119/1 | +0/+0 | - | - | inventory | - |
| [24:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [24:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-12 | 11-12 | fresh model | gap2 |
| [24:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [24:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [24:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [24:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [24:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:34/1 | +0/+0 | - | - | inventory | - |
| [24:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:69/1 | +0/+0 | 55-59 | 55-59 | fresh model | - |
| [24:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:55/1 | +0/+0 | 42-47 | 42-47 | fresh model | - |
| [24:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:79/1 | +0/+0 | - | - | inventory | - |
| [24:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [24:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [24:341](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:17/1 | +0/+0 | 4-6 | 4-6 | fresh model | - |
| [24:342](public-frame-verification.md) | neither | 49/+0 | 0 | - | 1:3/1 | +0/+0 | - | - | inventory | - |
| [24:343](rapid-loop-timers.md) | differ | 50/+0AT | 1 | - | 1:11/1 | +0/+0 | 5-7 | 6-8,15-17,24-26,33-35,42-44,51-53,60-62 | history | history |
| [24:344](public-frame-verification.md) | neither | 51/+0 | 1 | - | 1:8/1 | +0/+0 | - | - | inventory | - |
| [24:345](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:29/1 | +0/+0 | 6-13 | 6-13 | fresh model | - |
| [24:346](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:44/1 | +0/+0 | 13-33 | 13-33 | fresh model | - |
| [24:347](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:44/1 | +0/+0 | 20-29 | 20-29 | fresh model | - |
| [24:348](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:39/1 | +0/+0 | 10-21 | 10-21 | fresh model | - |
| [24:349](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:39/1 | +0/+0 | 7-16,21-22 | 7-16,21-22 | fresh model | - |
| [24:351](landing-clocks.md) | equal | 75/+0 | 1 | - | 1:28/1 | +0/+0 | 1 | 1 | compare | entry |
| [24:353](game-watch-clocks.md) | equal | 295/+0 | 0 | - | 1:49/1 | +0/+0 | 18-21 | 18-21 | compare | - |
| [24:354](game-watch-clocks.md) | equal | 296/+0 | 0 | - | 1:27/1 | +0/+0 | 18-21 | 18-21 | compare | - |
| [24:355](game-watch-clocks.md) | equal | 297/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:356](game-watch-clocks.md) | equal | 298/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:357](game-watch-clocks.md) | equal | 299/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:358](game-watch-clocks.md) | equal | 300/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:359](game-watch-clocks.md) | equal | 301/+0 | 0 | - | 1:49/1 | +0/+0 | 16-27 | 16-27 | compare | - |
| [24:360](game-watch-clocks.md) | equal | 302/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:361](game-watch-clocks.md) | equal | 303/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:362](game-watch-clocks.md) | equal | 304/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:363](game-watch-clocks.md) | equal | 305/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:364](game-watch-clocks.md) | equal | 306/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:365](game-watch-clocks.md) | equal | 307/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:366](game-watch-clocks.md) | equal | 308/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:367](game-watch-clocks.md) | equal | 309/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:368](game-watch-clocks.md) | equal | 310/+0 | 0 | - | 1:49/1 | +0/+0 | 16-27 | 16-27 | compare | - |
| [24:369](game-watch-clocks.md) | equal | 311/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:370](game-watch-clocks.md) | equal | 312/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:371](game-watch-clocks.md) | equal | 313/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:372](game-watch-clocks.md) | equal | 314/+0 | 0 | - | 1:49/1 | +0/+0 | 16-29 | 16-29 | compare | - |
| [24:373](game-watch-clocks.md) | equal | 315/+0 | 0 | - | 1:39/1 | +0/+0 | 1-37 | 1-37 | compare | - |
| [24:374](game-watch-clocks.md) | equal | 316/+0 | 0 | - | 1:39/1 | +0/+0 | 1-37 | 1-37 | compare | - |
| [24:375](public-frame-verification.md) | neither | 317/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [24:378](public-frame-verification.md) | neither | 320/+0 | 0 | - | 1:49/1 | +0/+0 | - | - | inventory | - |
| [25:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:21/1 | +0/+0 | 3-5 | 3-5 | fresh model | - |
| [25:50](normal-frame-origins.md) | equal | 52/+0 | ? | 1 | 1:39/1 | +0/+0 | 7-16 | 7-16 | fresh model | - |
| [25:51](normal-frame-origins.md) | equal | 53/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [25:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [25:55](normal-frame-origins.md) | equal | 57/+0 | 0 | 1 | 1:29/1 | +0/+0 | 9-11 | 9-11 | fresh model | - |
| [25:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:114/1 | +0/+0 | 81-83 | 81-83 | fresh model | - |
| [25:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:35/1 | +0/+0 | 10-12 | 10-12 | fresh model | - |
| [25:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:66/1 | +0/+0 | 20-24 | 20-24 | fresh model | - |
| [25:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:54/1 | +0/+0 | 21-23,26-29 | 21-23,26-29 | fresh model | - |
| [25:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-22,29-32 | 19-22,29-32 | fresh model | - |
| [25:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:44/1 | +0/+0 | 7-8,20-21 | 7-8,20-21 | fresh model | - |
| [25:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:44/1 | +0/+0 | 14-19 | 14-19 | fresh model | - |
| [25:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:35/1 | +0/+0 | 10-15 | 10-15 | fresh model | - |
| [25:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:33/1 | +0/+0 | 6-16 | 6-16 | fresh model | - |
| [25:69](normal-frame-origins.md) | equal | 72/+0 | 0 | 1 | 1:44/1 | +0/+0 | 16-20 | 16-20 | fresh model | - |
| [25:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [25:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [25:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 19-20,28-29 | 19-20,28-29 | fresh model | - |
| [25:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [25:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [25:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [25:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-21,26-27 | 20-21,26-27 | fresh model | - |
| [25:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [25:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [25:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [25:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [25:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [25:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:56/1 | +0/+0 | - | - | inventory | - |
| [25:208](public-frame-verification.md) | neither | 289/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [25:210](public-frame-verification.md) | neither | 291/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [25:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [25:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [25:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 11-13 | 11-13 | fresh model | gap2 |
| [25:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [25:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:31/1 | +0/+0 | - | - | inventory | - |
| [25:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [25:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:58/1 | +0/+0 | - | - | inventory | - |
| [25:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:33/1 | +0/+0 | - | - | inventory | - |
| [25:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:68/1 | +0/+0 | 37-40 | 37-40 | fresh model | - |
| [25:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 24-29 | 24-29 | fresh model | - |
| [25:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:78/1 | +0/+0 | - | - | inventory | - |
| [25:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:48/1 | +0/+0 | - | - | inventory | - |
| [25:264](public-frame-verification.md) | neither | 239/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [25:265](public-frame-verification.md) | neither | 240/+0 | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [25:347](falcon-clocks.md) | equal | 301/+0 | 0 | - | 1:119/1 | +0/+0 | 70-72 | 70-72 | compare | - |
| [25:348](falcon-clocks.md) | equal | 302/+0 | 0 | - | 1:113/1 | +0/+0 | 70-72 | 70-72 | compare | - |
| [25:349](falcon-clocks.md) | differ | 303/+0 | 0 | - | 1:79/1 | +0/+0 | 15-34 | 15-79 | compare | - |
| [25:350](branch-frame-origins.md) | equal | 304/+0 | ?>1 | - | 1:24/1 | +1/+1 | 4-8 | 4-8 | compare | gap2 |
| [25:351](falcon-clocks.md) | differ | 305/+0 | 0 | - | 1:75/1 | +0/+0 | 18-75 | 18-79 | compare | - |
| [25:353](falcon-clocks.md) | equal | 307/+0 | 0 | - | 1:64/1 | +0/+0 | 13-33 | 13-33 | compare | - |
| [25:354](falcon-clocks.md) | equal | 308/+0 | 0 | - | 1:64/1 | +0/+0 | 13-33 | 13-33 | compare | - |
| [25:357](falcon-clocks.md) | equal | 311/+0 | 0 | - | 1:39/1 | +0/+0 | 14-34 | 14-34 | compare | - |
| [25:358](public-frame-verification.md) | neither | 312/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [25:359](falcon-clocks.md) | equal | 313/+0 | 0 | - | 1:29/1 | +0/+0 | 15-29 | 15-29 | compare | - |
| [25:361](public-frame-verification.md) | neither | 316/+0 | 1 | - | 1:28/1 | +0/+0 | - | - | inventory | - |
| [26:44](normal-frame-origins.md) | equal | 46/+0 | 0 | 1 | 1:31/1 | +0/+0 | 4-7 | 4-7 | fresh model | - |
| [26:53](normal-frame-origins.md) | equal | 55/+0 | 0 | 1 | 1:39/1 | +0/+0 | 9-13 | 9-13 | fresh model | - |
| [26:56](normal-frame-origins.md) | equal | 58/+0 | 0 | 1 | 1:45/1 | +0/+0 | 7-13 | 7-13 | fresh model | - |
| [26:57](normal-frame-origins.md) | equal | 59/+0 | 0 | 1 | 1:57/1 | +0/+0 | 8-10 | 8-10 | fresh model | - |
| [26:60](normal-frame-origins.md) | equal | 62/+0 | 0 | 1 | 1:57/1 | +0/+0 | 12-14 | 12-14 | fresh model | - |
| [26:63](normal-frame-origins.md) | equal | 66/+0 | 0 | 1 | 1:62/1 | +0/+0 | 15-24 | 15-24 | fresh model | - |
| [26:64](normal-frame-origins.md) | equal | 67/+0 | 0 | 1 | 1:74/1 | +0/+0 | 6-8,23-25 | 6-8,23-25 | fresh model | - |
| [26:65](normal-frame-origins.md) | equal | 68/+0 | 0 | 1 | 1:47/1 | +0/+0 | 7-8,17-20 | 7-8,17-20 | fresh model | - |
| [26:66](normal-frame-origins.md) | equal | 69/+0 | 0 | 1 | 1:34/1 | +0/+0 | 5-7 | 5-7 | fresh model | - |
| [26:67](normal-frame-origins.md) | equal | 70/+0 | 0 | 1 | 1:44/1 | +0/+0 | 8-10 | 8-10 | fresh model | - |
| [26:68](normal-frame-origins.md) | equal | 71/+0 | 0 | 1 | 1:46/1 | +0/+0 | 5-10 | 5-10 | fresh model | - |
| [26:183](public-frame-verification.md) | neither | 183/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [26:186](public-frame-verification.md) | neither | 186/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [26:187](normal-frame-origins.md) | equal | 187/+0 | 0 | 1 | 1:49/1 | +0/+0 | 20-23,30-31 | 20-23,30-31 | fresh model | - |
| [26:188](public-frame-verification.md) | neither | 188/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [26:189](public-frame-verification.md) | neither | 189/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [26:191](public-frame-verification.md) | neither | 191/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [26:195](normal-frame-origins.md) | equal | 195/+0 | 0 | 1 | 1:49/1 | +0/+0 | 22-23,27-28 | 22-23,27-28 | fresh model | - |
| [26:196](public-frame-verification.md) | neither | 196/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [26:197](public-frame-verification.md) | neither | 197/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [26:199](public-frame-verification.md) | neither | 199/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [26:200](public-frame-verification.md) | neither | 200/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [26:201](public-frame-verification.md) | neither | 201/+0 | 1 | - | 1:39/1 | +0/+0 | - | - | inventory | - |
| [26:205](public-frame-verification.md) | neither | 286/+0 | 0 | - | 1:45/1 | +0/+0 | - | - | inventory | - |
| [26:207](public-frame-verification.md) | neither | 288/+0 | 1 | - | 1:25/1 | +0/+0 | - | - | inventory | - |
| [26:209](public-frame-verification.md) | neither | 290/+0 | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [26:211](public-frame-verification.md) | neither | 205/+0AT | 1 | - | 1:99/1 | +0/+0 | - | - | inventory | - |
| [26:212](normal-frame-origins.md) | equal | 242/+0 | 1 | 0 | 1:29/2 | +1/+1 | 7-8 | 7-8 | provisional | first? |
| [26:214](normal-frame-origins.md) | equal | 243/+0 | 1 | 0 | 1:39/1 | +1/+1 | 10-11 | 10-11 | fresh model | gap2 |
| [26:233](public-frame-verification.md) | neither | 42/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [26:234](public-frame-verification.md) | neither | 43/+0 | 0 | - | 1:35/1 | +0/+0 | - | - | inventory | - |
| [26:235](public-frame-verification.md) | neither | 41/+0 | 0 | - | 1:27/1 | +0/+0 | - | - | inventory | - |
| [26:254](public-frame-verification.md) | neither | 219/+0 | 0 | - | 1:58/1 | +0/+0 | - | - | inventory | - |
| [26:255](public-frame-verification.md) | neither | 220/+0 | 0 | - | 1:32/1 | +0/+0 | - | - | inventory | - |
| [26:256](normal-frame-origins.md) | equal | 221/+0 | 0 | 1 | 1:68/1 | +0/+0 | 38-41 | 38-41 | fresh model | - |
| [26:257](normal-frame-origins.md) | equal | 222/+0 | 0 | 1 | 1:54/1 | +0/+0 | 24-27 | 24-27 | fresh model | - |
| [26:258](public-frame-verification.md) | neither | 223/+0 | 0 | - | 1:78/1 | +0/+0 | - | - | inventory | - |
| [26:259](public-frame-verification.md) | neither | 224/+0 | 0 | - | 1:48/1 | +0/+0 | - | - | inventory | - |
| [26:341](public-frame-verification.md) | neither | 295/+0 | 0 | - | 1:11/1 | +0/+0 | - | - | inventory | - |
| [26:342](public-frame-verification.md) | neither | 296/+0AS | 1 | - | 1:29/1 | +0/+0 | - | - | inventory | - |
| [26:343](sword-special-clocks.md) | differ | 297/+0 | 0 | - | 9:33/9 | +0/+0 | 9-10 | 5-10 | compare | - |
| [26:344](sword-special-clocks.md) | equal | 298/+0 | 0 | - | 1:33/1 | +0/+0 | 9 | 9 | compare | - |
| [26:345](public-frame-verification.md) | neither | 299/+0 | 0 | - | 1:11/1 | +0/+0 | - | - | inventory | - |
| [26:346](public-frame-verification.md) | neither | 300/+0AS | 1 | - | 1:10/1 | +0/+0 | - | - | inventory | - |
| [26:347](sword-special-clocks.md) | equal | 301/+0 | 0 | - | 1:29/1 | +0/+0 | 5-10 | 5-10 | compare | - |
| [26:349](branch-frame-origins.md) | equal | 303/+0 | 0 | - | 1:29/1 | +0/+0 | 6-8 | 6-8 | compare | - |
| [26:350](branch-frame-origins.md) | equal | 304/+0 | 1 | - | 1:39/2 | +1/+1 | 12-15 | 12-15 | provisional | first? |
| [26:351](branch-frame-origins.md) | equal | 305/+0 | 1 | - | 1:39/2 | +1/+1 | 14-16 | 14-16 | provisional | first? |
| [26:352](branch-frame-origins.md) | equal | 306/+0 | 1 | - | 1:45/1 | +1/+1 | 13-17 | 13-17 | compare | gap2 |
| [26:353](branch-frame-origins.md) | equal | 307/+0 | 1 | - | 1:45/1 | +1/+1 | 11-14 | 11-14 | compare | gap2 |
| [26:354](branch-frame-origins.md) | equal | 308/+0 | 1 | - | 1:45/1 | +1/+1 | 16,18,20,22 | 16,18,20,22 | compare | gap2 |
| [26:355](branch-frame-origins.md) | equal | 309/+0 | 1 | - | 1:49/1 | +1/+1 | 20-25 | 20-25 | compare | gap2 |
| [26:356](branch-frame-origins.md) | equal | 310/+0 | 1 | - | 1:49/1 | +1/+1 | 23-26 | 23-26 | compare | gap2 |
| [26:357](branch-frame-origins.md) | equal | 311/+0 | 1 | - | 1:59/1 | +1/+1 | 13-15,19-21,25-27,31-33,37-38 | 13-15,19-21,25-27,31-33,37-38 | compare | gap2 |
| [26:358](branch-frame-origins.md) | equal | 312/+0 | 0 | - | 1:29/1 | +0/+0 | 6-8 | 6-8 | compare | - |
| [26:359](branch-frame-origins.md) | equal | 313/+0 | 1 | - | 1:18/2 | +1/+1 | 12-15 | 12-15 | provisional | first? |
| [26:360](branch-frame-origins.md) | equal | 314/+0 | 1 | - | 1:21/2 | +1/+1 | 14-16 | 14-16 | provisional | first? |
| [26:361](branch-frame-origins.md) | equal | 315/+0 | 1 | - | 1:27/2 | +1/+1 | 13-17 | 13-17 | provisional | first? |
| [26:362](branch-frame-origins.md) | equal | 316/+0 | 1 | - | 1:22/2 | +1/+1 | 11-14 | 11-14 | provisional | first? |
| [26:363](branch-frame-origins.md) | equal | 317/+0 | 1 | - | 1:25/2 | +1/+1 | 16,18,20,22 | 16,18,20,22 | provisional | first? |
| [26:364](branch-frame-origins.md) | equal | 318/+0 | 1 | - | 1:49/2 | +1/+1 | 20-25 | 20-25 | provisional | first? |
| [26:365](branch-frame-origins.md) | equal | 319/+0 | 1 | - | 1:49/2 | +1/+1 | 23-26 | 23-26 | provisional | first? |
| [26:366](branch-frame-origins.md) | equal | 320/+0 | 1 | - | 1:59/2 | +1/+1 | 13-15,19-21,25-27,31-33,37-38 | 13-15,19-21,25-27,31-33,37-38 | provisional | first? |
| [26:367](sword-special-clocks.md) | equal | 321/+0 | 0 | - | 1:48/1 | +0/+0 | 9-21 | 9-21 | compare | - |
| [26:368](sword-special-clocks.md) | equal | 322/+0 | 0 | - | 1:48/1 | +0/+0 | 9-21 | 9-21 | compare | - |
| [26:369](public-frame-verification.md) | neither | 323/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
| [26:371](public-frame-verification.md) | neither | 325/+0 | 0 | - | 1:59/1 | +0/+0 | - | - | inventory | - |
