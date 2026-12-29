# Sheik: Chain startup

**Keep the existing keys for `7:349` (ground) and `7:352` (air).** Both
start at raw/public 1. All four recorded slots run from 22 through 25.
The four static phases cover 22–24. The difference at 25 supplies no offset.

## Entry and activity

- Both [entry callbacks][start] request start 0, rate 1. [Motion setup][setup]
  evaluates 0 on [first play][play]; the explicit [animation step][advance]
  advances to 1. Air entry zeroes vertical velocity. A [ground/air switch][switch]
  passes current time with `SkipHit | UpdateCmd` (see also [landing][land]).
  The [command seek][seek] skips past fighter events. A switch need not
  replay the creates or restore a particular chain shape.
- The [paired report][report] (`origins.json`, `contexts` → `7:349` and
  `7:352`) records DAT 303 and 306. Both have zero extractor offset, no loop, timer
  or frame guard flags and the same absolute wait at byte 13976.
  [Wait 22][wait] sets the timer to 22 at raw 0; the [dispatcher][dispatch]
  subtracts one each advance. At raw 22 the script creates IDs 3, 2, 1, 0
  at bytes 13996, 14016, 14036, 14056 for base damage 5, 3, 3, 3.
  The report lists no clear. Its last eligible pose at 24 cannot establish
  a disable. [Startup][start] counts animation callbacks separately, spawns
  the chain at attribute `x1C` and exits on spawn failure or when the
  counter exceeds `x20`. Neither attribute value follows from the pose count.

## Offline verification

`python -m unittest test_sheik_clocks` checks both [recordings][rows] and
the public query. Keys 1–21 have no active slots. Key 23 alone carries a
projectile marker; it does not identify the article. All four catalog IDs
share a bone-26 pose per key. At 22 and 23 every recorded X/Y/radius
component agrees within 0.000007. At 24 every recorded Y differs by over
0.13; recorded X spans over 2.9 units at 24 and 5.9 at 25. The [item][item]
can write link positions through the [fighter callback][update] when
`cmd_vars[0]` permits it, [detaching the capsule from its joint][detach].
These samples cannot establish that callback's first tick or a CSV slot→ID map.

`SheikClockTests.test_selected_next_keys` uses synthetic `CounterStream`
packets at recorded positive counters 21, 22 and 23. All **24** selected
probes return the next key across eight phases. Moving the target 0.01
beyond each static edge gives zero with that selector; [plain lookup][predict]
reaches the target at 24. From 24, an overlapping target gives selected
zero and plain 25. Neither paired replay witnesses these entries.
The test covers offline lookup only. Air prediction uses generic gravity;
[native startup][air] gates falling on `cmd_vars[0]`.

## Repeated 25

In [two native whiffs](loop-witnesses.md), both startups enable four slots
at 22. The ground run spends nine collision passes at 25, eight enabled
and one clear. The air run spends nine there too, seven enabled and two
clear. Slot centers move between passes at the same counter. The next
motions (350 and 353) have enabled slots again at raw 0. Neither a
constant offset nor an extra static pose would capture this history.
Live Slippi sampling, carried startup and accepted contact remain open.

[start]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftSeak/ftSk_SpecialS.c#L500-L599
[setup]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/fighter.c#L1217-L1345
[play]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/sysdolphin/baselib/aobj.c#L91-L136
[advance]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftanim.c#L376-L386
[switch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftSeak/ftSk_SpecialS.c#L631-L692
[land]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftCommon/inlines.h#L82-L90
[seek]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1393-L1424
[report]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1d0a5673744a343449e429bed867cda369afc126/scripts/audit-disc-frame-origins.py#L141-L187
[wait]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/lb/lbcommand.c#L26-L31
[dispatch]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftaction.c#L1321-L1351
[rows]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1d0a5673744a343449e429bed867cda369afc126/melee/framedata.csv#L16761-L16914
[item]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/it/items/itseakchain.c#L797-L848
[update]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftSeak/ftSk_SpecialS.c#L222-L250
[detach]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/ftcoll.c#L3389-L3393
[predict]: https://git.jacoby6000.com/LiveMindIO/libmelee/src/commit/1d0a5673744a343449e429bed867cda369afc126/melee/framedata.py#L343-L474
[air]: https://github.com/doldecomp/melee/blob/d15c9cffe939611627b3a7a77a446705d2998f5f/src/melee/ft/chara/ftSeak/ftSk_SpecialS.c#L616-L629
