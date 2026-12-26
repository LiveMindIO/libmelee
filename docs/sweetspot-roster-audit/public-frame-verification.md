# Public frame verification

Follow-up to [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61),
based on [PR #50](https://git.jacoby6000.com/LiveMindIO/libmelee/pulls/50)
at `4c040a37445c3b3a37e49e81f9447a1a2bd5b2db`. The checks below verify
source preservation and reviewed conversions. The [collision witnesses](collision-witnesses.md)
cover two specific entry paths, not roster-wide live timing.

## Verified

- Regenerated the catalog from NTSC-U 1.02 with the clean `d255abe` extractor
  and the packaged historical CSV. The result is byte-identical:
  SHA-256 `ad1c7a27d10da8c0ad0b4fd3d558ba104dabca634e5353077d84a8fb998a6940`.
  This covers 790 catalog actions and the same nine explicit pose failures.
- Compared all 3,916 public phases, 17,330 pose samples and 620 source-key
  label signatures with the packaged JSON and CSV. **41** pairs change
  coordinates: [Marth jab 2](timing-conflicts.md), [16 follow-ups each
  for Marth and Roy](branch-frame-origins.md) and [eight grabs and jabs](branch-frame-origins.md#grabs-and-follow-up-jabs).
  These cover 250 phases and 777 poses. All four dance openers stay at 6–8.
  Tests derive expected shifts independently of `actiondata.csv` and the runtime map.
- Checked all 64,717 historical CSV rows across 1,592 pairs. Parsed rows use
  the last observation at a duplicate key (49 repeats, six changed values).
  All 41 shifted pairs lack parsed frame 1. A range or contact query cannot
  restore the lost movement. The [recorder and IASA limits](branch-frame-origins.md#limits-of-the-first-row-and-iasa)
  apply even when active poses match.
- Checked both edges, gaps and recorded adjacent inactive samples for 53
  actions. Synthetic Console counters exercise the conversion, including
  nested Nana. Prediction places the defender at the selected first or last
  pose one tick ahead. It checks the returned **key**. Movement over missing
  samples, native entry, live geometry, priority and contact need separate evidence.

## Grab and jab checks

Between `684d8d0` and `1f38bea`, only the eight reviewed pairs changed in
the paired report. Their 22 phases and 53 poses move one frame later.
The same boundary test against `684d8d0` failed for exactly these eight pairs.

| Fighter:action | DAT create → clear (exclusive) | Public active (inclusive) |
| --- | --- | --- |
| Marth `18:212`, DK `3:212` | 6 → 8, 7 → 9 | 7–8, 8–9 |
| Marth `18:214`, DK `3:214` | 9 → 11 | 10–11 |
| Fox `1:45`, Falco `22:45` | 2 → 4 | 3–4 |
| Falcon `2:45` | 4 → 7 | 5–7 |
| Falcon `2:46` | 5 → replace at 9 → clear at 12 | 6–9, 10–12 |

Fox jab 1 (`1:44`) also creates at 2 and clears at 4. Its entry advances
immediately, so public frames remain 2–3. Falcon jab 3 retains all four
Gentleman signatures at source keys 5–8 and 9–11. Its last recorded row is
public 12. The clear at public 13 supplies no CSV row; prediction must leave
that key absent.

### Grab to pull

Compared with `1f38bea`, the paired and disc-free reports each add just
`3:213`, `3:215`, `18:213` and `18:215` to `console_supplements`. All
1,592 packaged pairs and the 41 projections are unchanged. The paired
report from source matches the one from the installed wheel byte-for-byte.

The report lists raw transitions and nonpositive public counters. To check
positive values separately, we compared both wheels' accepted snapshots
in replay order by frame, port, follower, fighter and action. All 2,076
samples in `test_game_1.slp` matched. Exactly four of 7,678 changed in
`test_game_2.slp`, each on the pull tick:

| Frames | Grab → pull → wait | Raw | Public at `1f38bea` | Public at `4c040a3` |
| --- | --- | --- | --- | --- |
| 146–148 | Marth 212→213→216 | 6→7→0 | 7→7→1 | 7→8→1 |
| 913–915 | DK 214→215→216 | 9→10→0 | 10→10→1 | 10→11→1 |
| 1117–1119 | DK 212→213→216 | 7→8→0 | 8→8→1 | 8→9→1 |
| 2817–2819 | Marth 214→215→216 | 9→10→0 | 10→10→1 | 10→11→1 |

The [pinned callbacks and motion table](../hitbox-phases.md#grab-to-pull)
carry grab time into pull. Wait starts at zero. Keep Samus `13:213=False`,
the only explicit pull entry. Neither fixture covers Yoshi's standing
remap, item-dependent tether pulls or another fighter's pull origin.

## Script and entry controls

Times below are for the pinned static script. The [native timer](timing-conflicts.md#native-timer-branch-check)
continues dispatch while the timer is nonpositive. An expired absolute wait
therefore need not produce a visible frame. Common aerial entry advances
immediately. These controls do not establish the order of every collision pass.

| Fighter:action | Evidence and retained decision |
| --- | --- |
| Peach `9:45` | Script 2–3. Generator already adds one; catalog, CSV and parsed results stay 3–4. Console converts raw 0 to 1 independently. |
| Yoshi `14:65` | [Relative wait 4](timing-conflicts.md#yoshi-1465-relative-wait-is-decisive) gives 3–6 and 7–33. No shift. |
| Popo/Nana `10:66`, `11:66` | DAT 69, create 19, clear 23. Both stay 19–22. Separate follower counter; no recorded follower hit is implied. |
| Kirby `4:65` | DAT `0x8890` creates 12% at 10; absolute 8 at `0x88b4` has expired. `0x88b8` changes damage to 10% in the same invocation. Retain 10–17, 18–29, 30–34; no separate 12% frame. |
| Falcon `2:68` | Relative waits 5 and 3 after 6 reach 11 and 14. The 8%/6% creates at 14 precede expired absolute 13 at `0x5088` and clear at `0x508c`. Only 6–10 and 11–13 survive. |
| Link `6:356` | Create IDs 0–3 at 8. Relative wait 6 at DAT `0x3a34` recreates only 0–2 at 14. Absolute 42 clears all. Keep 8–13/14–41 and ID 3 continuously 8–41; do not substitute external 15/16. |
| Zelda `19:354` | Create at time 0/local 1, clear at 2. CSV starts at 2. [Travel and reappearance](zelda-teleport-followup.md) use different entries; the first sample is not evidence of a live hit. |

## Timing still unresolved

| Console origin entry | Same CSV/catalog activity keys | Different activity keys |
| --- | ---: | ---: |
| `True` | 115 | 19 |
| `False` | 622 | 21 |
| Missing | 11 | 2 |

These counts inventory evidence, not conversions. Equal activity keys are
insufficient: both sources can share a raw origin. Different activity keys
can reflect missing samples, conditional ownership or runtime behavior
rather than a uniform offset. The 21 CSV pairs missing Console metadata
**include** the 13 catalog pairs. Of the 134 `True` catalog entries, 41 are
projected and 93 retain their keys. Among the latter, three have generator
adjustments. Do not apply another offset based on this partition.

The generator adds one for `9:45,212,214`, `12:354,357`, `19:212,214,342`
and subtracts one for `13:66`, `16:48,342`. Of 1,592 pairs, only Yoshi
GuardHold `14:342` lacks a DAT record. Its inactive `-1` is not a timed
sample. Nineteen pairs have CSV hitbox activity but no phases beyond the
nine explicit extraction failures. Ten have phases but no active CSV slots.
Seventeen catalog actions loop their animation, nine use an animation timer,
eight loop the script and two (`4:354,372`) reach the extraction frame guard.
These sets overlap. Use the report for exact membership.

The Fox fixture has no public zero. In the DK/Marth fixture, 33 raw-zero
entries establish fresh starts for [14 pairs](../hitbox-phases.md#replay-counter-witnesses)
outside `actiondata.csv`. The 19 Console supplements also include four
pull continuations and DK 227, which shares DK 224's clock but is absent
from the fixture. Twelve public zeros remain: eight action-91 wraps
across DK and Marth, and four fractional throw entries (`18:219,221`,
`3:239,241`). Both fixtures contain negative counters outside the catalog.
Neither records nonpositive public counters on observed catalog actions.
Neither observes Link or Roy or records enabled hitboxes. An action change
is not necessarily a fresh start; a repeated action can also restart.

For example, Marth `212/214` start at raw zero on replay frames 140/2808;
DK `212/214` at 1110/904. DK's second 212 at 2980 is interrupted. These
are entry witnesses, not evidence that a specific grab capsule was live.
At a capture transition the post-frame action can already be 213/215.

Closing #61 still requires per-action evidence for the remaining identity
and correction decisions, and runtime traces where entry, re-entry, timer
or callback behavior is ambiguous. The [live checks](collision-witnesses.md)
confirm grounded Link's transition at 14 and the fresh airborne Zelda clear
before collision. Do not extend them to untested paths. For further checks,
record the build, fighter and entry path, simulation tick, script
timer and command order, animation rate, raw float, public counter and each
capsule's state/damage at collision evaluation. Include adjacent ticks, a
whiff and an overlapping target. Separate enablement from intersection and
accepted damage. Exclude Zelda's carried re-entry when testing fresh 353→354.

## Reproduce

From this checkout, use a clean extractor worktree at
`d255abefd162cfb63aabe875fb99aec4b62726ef` and a local NTSC-U 1.02 disc.
Set `EXTRACTOR` and `ISO` to their paths. For a disc-free run omit the
first command and the `--disc-report` argument.

```sh
PYTHONPATH="$EXTRACTOR" python scripts/audit-disc-frame-origins.py \
  "$ISO" melee/framedata.csv > disc-report.json
PYTHONPATH="$PWD" python scripts/audit-frame-origins.py \
  --disc-report disc-report.json --replay test_artifacts/test_game_1.slp \
  --replay test_artifacts/test_game_2.slp > origins.json
python -m unittest test_hitbox_phases test_collision_witnesses
python -m unittest test.PostFrameParsingTests.test_grab_pull_origin_is_limited_to_reviewed_continuations \
  test.SLPFile.test_replay_animation_origins_preserve_rate_freeze_wrap_and_fraction
```

`contexts["fighter:action"]` joins source and public active keys, first
observed sample, historical IASA flag, Console metadata and optional disc
record. `events` rows are `[local frame, animation time, change, ID, DAT
offset, create damage or raw edit value]`; `waits` rows are `[dispatch
frame, DAT offset, mode, argument]`. The replay section separates raw
consecutive post-frame packet transitions from accepted Console snapshots.
The paired audit rejects mismatched extractor, build, CSV digest, context set
or eligible activity after generator offsets (except explicit pose failures).

Reference SHA-256, using the commands and replay order above:

- `disc-report.json`: `16dcdf471d2cb802f92f26fc83506016a8ada8bc8515443e042ba7d57dd404b8`
- `origins.json`: `b18c793a038aa13dbf648feefce6dcefb294fcef51cf8f2988211c41a250aa77`
- `origins.json` without `--disc-report`: `6c2225648be54b1b3343aa9aeba90a5b7bbce4a0ca5c86b319a5bdb49adbe445`

For catalog regeneration, follow [the pinned extractor procedure](../hitbox-phases.md#regeneration)
with a temporary output path, then `cmp` against the checked-in JSON.
Neither verification writes to the disc, recorded replay or packaged data.
