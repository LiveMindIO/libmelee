# Full-roster sweetspot audit

Frame 1 is the public action origin. Inventory sign-off does not verify public
timing: [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61) owns the
remaining merge gate. See [the frame-origin contract](../hitbox-phases.md#frame-origins)
for source signatures versus public frame keys and
[branch frame origins](branch-frame-origins.md) for dance follow-ups, grabs,
jabs and Link's Spin Attack.
The [public frame verification](public-frame-verification.md) records catalog
regeneration, roster-wide projection checks and remaining replay gaps.
See [respawns](public-frame-verification.md#respawn-recordings) for halo
restarts and [jump recordings](public-frame-verification.md#jump-recordings)
for landing inputs, jump squat, takeoff and fall.
See [Pikachu](pikachu-witnesses.md) for frozen travel, Thunder loops and
carried flight, [Fox and Falco](space-animal-clocks.md) for launch clocks,
and [Zelda](zelda-clocks.md) for extra recording ticks and carried reappearance.
See [Spin Attack](link-clocks.md), [Screw Attack](samus-clocks.md) and
[Sing](sing-clocks.md) for repeated or resized slots, ground/air switches
and the distinction between recorded movement and active phases.
The [five whiff traces](special-witnesses.md) cover Kirby, DK, Samus and
Link. [Bowser](bowser-clocks.md) separates fresh starts, seeks and landing.
[Ness](ness-clocks.md) compares PK Thunder 2 movement with the launch clock.
[Yoshi](yoshi-clocks.md) separates Egg Lay and Yoshi Bomb from frozen Egg Roll.
[Peach](peach-clocks.md) distinguishes Bomber's recorded opener from
its first static pose and Parasol's early projectile marker from fighter slots.
[Inhale](inhale-clocks.md) wraps without recreating slots.
[Chain](sheik-clocks.md) changes slot activity at a fixed counter.
[Relative jabs](rapid-loop-timers.md#native-whiffs) start one tick later
on script resumption, not on every animation wrap.
See [Pound, Sing, Rest and Rollout](puff-clocks.md), [Shadow Ball and
Confusion](mewtwo-clocks.md) and [landing attacks](landing-clocks.md)
for entry-only, carried and rate-dependent prediction limits.
The [live collision witnesses](collision-witnesses.md) separate Link's
replacement at 14 from Zelda's create-and-clear within one tick.
The [counter runs](collision-witnesses.md#loop-landing-and-tether-runs)
cover rapid-jab wraps, landing rates and article-driven tether disables.
The [ground grab witnesses](grab-witnesses.md) separate accepted grab scans
from later collision passes, pull clocks and pummel hitlag.
The [Hand Slap witnesses](hand-slap-witnesses.md) cover two loops and
floor placement. See [Mario and Dr. Mario](plumber-clocks.md),
[Marth and Roy](sword-special-clocks.md) and [Game & Watch](game-watch-clocks.md)
for 44 special-move clocks that retain their keys, including sparse prefixes
and Chef's early rewind.
The [rapid-jab timer replay](rapid-loop-timers.md) compares fresh entry
with script resumption for all seven loops.
The [normal attack audit](normal-frame-origins.md) covers 581 entry clocks,
including fresh grab, jab and aerial captures. It also documents Falcon's
grounded detection transition and Samus's pose discrepancy.

## Independent accounting review: November 16

The inventory/checker review at `fedfa6d7` found no actionable correctness,
reuse or complexity defects. It independently reconciled all counts below,
35 local Git-byte citations and the boundary partitions; six built-in and
24 additional malformed-inventory controls were rejected. All 47 phase tests
passed. Reviewed-scope manifest SHA-256:
`3e7569a58f56c6d1f79e6deb4a1522c4dd423b2ef020dcf2471565aa56a861e8`.
The manifest orders the checker, this README's reviewed version, paired group
A–G JSON/Markdown files, then boundaries JSON/Markdown, hashing concatenated
`path + NUL + file-sha256 + newline` records.

The 569 baseline rows remain an identical prefix of the later 620-label CSV.
All 51 additions match exact catalog signatures; current annotations cover
144 actions. Historical dispositions/proposals remain unchanged snapshots,
not authority for later annotations. Source records total 491 across 469 URL
strings; those counts are not interchangeable.

**Inventory accounting is complete; semantic coverage is not.** This review
did not refetch every external source, independently decode every DOL context,
certify every source interpretation or validate live collisions. Checker hashes
validate receipt syntax, not remote content. Unresolved and runtime-limited
actions remain open, as do missing extraction and out-of-input states.

Later bounded findings are recorded separately in `timing-conflicts.md`,
`zelda-teleport-followup.md` and `existing-role-conflicts.md`. They preserve
numerical resources and historical labels; Puff's clean-body sour role remains
unresolved despite numerical agreement.

## November 16 inventory checkpoint

The seven reports account for all 790 catalog actions and nine explicit
extraction failures at baseline `6aa09c70cd97e1665d3870fa53927fbfbd05f638`.
They preserve the baseline's 569 labels across 129 actions; later candidate
adjudication and annotation changes are separate from this historical snapshot.

| Baseline disposition | Actions |
| --- | ---: |
| Existing labels reviewed | 125 |
| Specific inference excluded with evidence | 237 |
| Source interpretation unresolved | 303 |
| Runtime/article limited | 125 |

The remaining four baseline labeled actions have qualified unresolved
dispositions, not missing inventory rows: Marth jab 2 (18:45), Peach dash attack
(9:50), Yoshi neutral air (14:65) and Jigglypuff forward air (15:66).
Their rows record timing, bone or named-role conflicts rather than silently
certifying the preserved annotations. Reports contain 141 gap records and
55 proposed phase annotations, none automatically applied. There are 491 source
records, including 59 failed retrieval records; these are not unique-URL counts.
The separate candidate review also considers two Ice Climbers meteor phases
that shard G initially left unresolved.

The boundary audit identifies 10,089 MotionState contexts, of which 8,497 were
outside the CSV inputs. The CSV's 1,592 pairs comprise 790 catalog actions,
nine explicit failures and 793 ambiguous omissions. An omission does not prove
that an action has no hitboxes. All 145 Kirby copied states lack CSV/catalog
coverage. See `boundaries.md` for provenance and precise scope.

The checker passes all seven shards and six malformed-inventory controls.
**Semantic full-roster completion remains blocked** by unresolved interpretation,
missing extraction, runtime/article behavior and source conflicts.

Seven disjoint fighter shards cover the catalog's 27 internal character
contexts: 26 selectable fighters, with Popo and Nana checked separately.
`group-a.json` through `group-g.json` record one disposition for every catalog
action, separate extraction failures, source provenance and out-of-catalog gaps.
Companion Markdown files explain each shard's findings. `boundaries.md` and
`boundaries.json` separately examine what this static catalog cannot establish.

## Dispositions

- `existing_labels_reviewed`: existing exact-signature annotations were checked
  against source evidence. This is not live collision-priority certification.
- `excluded_with_evidence`: source evidence supports leaving the represented
  phases unlabeled, for example separate strikes rather than power decay.
  This does not prove that every runtime context lacks a useful sweetspot.
- `unresolved_source`: the available evidence does not establish the named
  variant or exact mapping. Absence of a source description is not an exclusion.
- `runtime_or_article_limited`: fighter-owned static hitboxes cannot establish
  the relevant projectile, copied, partner, charge or other runtime behavior.

Proposed labels are research findings, not active annotations. They require
independent source/signature review and regression tests before CSV changes.
Damage maxima, earliest frames, another fighter's aliases and raw enumeration
names do not establish a selection.

## Inventory check

From the libmelee checkout:

```sh
python scripts/check_sweetspot_roster_audit.py --self-test
```

The checker rejects omitted/duplicate actions, missing roster shards, undefined
sources, unaccounted extraction failures and proposals for nonexistent phases.
Source-backed dispositions require retrieved evidence with a content digest.
Its receipt reports catalog and label-resource hashes plus per-character counts.
Negative controls test that malformed inventories fail closed.

Passing proves **inventory accounting**, not that source interpretations are
correct, all moves were extracted, or engine behavior was verified. Unresolved
and runtime-limited entries remain open work even when every row is accounted
for. No count of reviewed rows, candidate actions or labels certifies complete
sweetspot coverage.

## Compatibility boundary

This audit does not alter numerical catalog bytes, historical framedata, geometry,
frame origins, controller behavior, Hold APIs or original labels. Static poses
cannot prove actual collision order, target contact or combo/evasion success.
Projectile/article objects, runtime scaling and missing extraction need their
own evidence; an absent fighter hitbox is not proof of an absent attack.
