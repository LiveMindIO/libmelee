# Public frame verification

Follow-up to [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61),
based on PR #50 at `b0ac7a8dd5256db456e52d65db5b7343590e9b79`.

## Verified

- Regenerated the catalog from NTSC-U 1.02 with the clean `d255abe` extractor
  and the packaged historical CSV. The result is byte-identical:
  SHA-256 `ad1c7a27d10da8c0ad0b4fd3d558ba104dabca634e5353077d84a8fb998a6940`.
  This covers 790 catalog actions and the same nine explicit pose failures.
- Exercised the public phase selector across all 790 actions. After allowing
  only the 17 reviewed source-to-public corrections (Marth jab 2 and Roy's
  chained branches), every phase ID, combat value, label and pose matches the
  source. Parsed `FrameData` retains every observed CSV key after the same
  corrections, across all 1,592 pairs. Neither regression derives expected
  corrections from the production mapping or `actiondata.csv`.
- Link grounded Spin Attack starts its four hits at script time 8. The raw
  command at DAT offset `0x3a34` is **relative wait 6**, so it recreates IDs
  0–2 at script time 14 while ID 3 persists. The next absolute timer clears
  all four at 42. Preserved source windows are 8–13/14–41 for IDs 0–2 and
  8–41 for ID 3. This checks the retained script, not live collision timing.

## Timing still unresolved

| Console origin entry | Same CSV/catalog activity keys | Different activity keys |
| --- | ---: | ---: |
| `True` | 115 | 19 |
| `False` | 622 | 21 |
| Missing | 11 | 2 |

These counts inventory evidence, not conversions. Equal activity keys are
insufficient: both sources can share a raw origin. Different activity keys
can reflect missing samples, conditional ownership or runtime behavior
rather than a uniform offset. An additional 21 CSV pairs lack a Console origin
entry; some also lack catalog phases.

The checked-in Fox replay contains no action-frame zero. The older DK/Marth
replay contains zero in twenty unmapped contexts, including Marth landing
back air (`18:72`, replay frame 898) and DK's cargo state `3:351` (replay frame
1146). Neither has catalog phases. Both fixtures also contain negative
counters outside the catalog. There were no nonpositive counters in the
catalog-covered actions actually observed. The fixtures do not observe Link
or Roy and do not record enabled hitboxes. They establish that the current
post-frame map is incomplete, not that all unlisted entries deserve `+1`
or that every observed zero is a new animation. Do not clamp or infer a
subsequent timeline from a single packet.

Closing #61 still requires per-action evidence for the remaining identity
and correction decisions, and runtime traces where entry, re-entry, timer
or callback behavior is ambiguous. In particular, the Link 14/15/16 external
disagreement and Zelda reappearance are not live-verified by this PR.

## Reproduce

From the libmelee checkout, run:

```sh
PYTHONPATH="$PWD" python scripts/audit-frame-origins.py \
  --replay test_artifacts/test_game_1.slp --replay test_artifacts/test_game_2.slp
python -m unittest test_hitbox_phases
```

The audit lists raw IDs for each source-key group and replay witness. For
catalog regeneration, follow [the pinned extractor procedure](../hitbox-phases.md#regeneration)
with a temporary output path, then `cmp` against the checked-in JSON.
Neither verification writes to the disc, recorded replay or packaged data.
