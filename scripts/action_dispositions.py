"""Render the #61 CSV-context ledger from a paired audit-frame-origins report."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import TypedDict

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "docs/sweetspot-roster-audit/action-dispositions.md"
PAIRED = "2a0b68f1a885595a2fe4dc6ea27dd76343951954ea47ad5306d9809b0ce1ac7f"


class Disc(TypedDict):
    dat_action_index: int
    extractor_hitbox_offset: int
    animation_loop: bool
    animation_timer: bool
    script_loop: bool
    frame_guard: bool


class RequiredContext(TypedDict):
    disc: Disc | None
    console_zeroindex: bool | None
    packaged_shift: int
    csv_key_bounds: list[int]
    parsed_first_positive_key: int | None
    parsed_csv_active: list[int]
    public_catalog_active: list[int]
    extraction_failure: str | None


class Context(RequiredContext, total=False):
    csv_only_shift: int
    csv_key_overrides: dict[str, int]


class Report(TypedDict):
    contexts: dict[str, Context]
    console_supplements: list[str]
    console_removed_increments: list[str]


def fingerprint(report: Report) -> str:
    contexts = report["contexts"]
    scope = [
        contexts,
        sorted(contexts.keys() & set(report["console_supplements"])),
        sorted(contexts.keys() & set(report["console_removed_increments"])),
    ]
    return hashlib.sha256(json.dumps(scope, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def windows() -> dict[str, str]:
    with (ROOT / "test_artifacts/normal_windows.csv").open(encoding="utf-8") as source:
        return {f"{r['fighter']}:{r['action']}": r["first_raw"] for r in csv.DictReader(source)}


def intervals(keys: list[int]) -> str:
    if not keys:
        return "-"
    start = keys[0]
    spans: list[str] = []
    for i, frame in enumerate(keys):
        if i and frame != keys[i - 1] + 1:
            start = frame
        if i + 1 == len(keys) or keys[i + 1] != frame + 1:
            spans.append(str(frame) if start == frame else f"{start}-{frame}")
    return ",".join(spans)


def activity(row: Context) -> str:
    csv_keys, poses = row["parsed_csv_active"], row["public_catalog_active"]
    if row["extraction_failure"]:
        return "bone139"
    if poses:
        if not csv_keys:
            return "poses"
        return "equal" if csv_keys == poses else "differ"
    if csv_keys:
        return "slots"
    return "untimed" if row["parsed_first_positive_key"] is None else "neither"


def disc_cell(disc: Disc | None) -> str:
    if disc is None:
        return "-"
    flags = "".join(
        letter
        for letter, present in (
            ("A", disc["animation_loop"]),
            ("T", disc["animation_timer"]),
            ("S", disc["script_loop"]),
            ("G", disc["frame_guard"]),
        )
        if present
    )
    return f"{disc['dat_action_index']}/{disc['extractor_hitbox_offset']:+}{flags}"


SPECIALS = (
    "plumber",
    "space-animal",
    "falcon",
    "dk",
    "special-witnesses",
    "bowser",
    "link",
    "sheik",
    "ness",
    "peach",
    "climber",
    "climber",
    "pikachu-witnesses",
    "samus",
    "yoshi",
    "puff",
    "mewtwo",
    "luigi",
    "sword-special",
    "zelda",
    "link",
    "plumber",
    "space-animal",
    "pikachu-witnesses",
    "game-watch",
    "falcon",
    "sword-special",
)


def reference(key: str, kind: str, normal: dict[str, str]) -> str:
    fighter, motion = map(int, key.split(":"))
    if key in normal:
        return "normal-frame-origins"
    if kind == "bone139":
        return "public-frame-verification"
    if motion == 48 or key == "24:343":
        return "rapid-loop-timers"
    if motion in (70, 71, 72, 73, 74) or key == "24:351":
        return "landing-clocks"
    if key in ("2:350", "25:350"):
        return "branch-frame-origins"
    if fighter in (18, 26) and 349 <= motion <= 366:
        return "branch-frame-origins"
    if key in ("4:353", "4:354", "4:371", "4:372"):
        return "inhale-clocks"
    if key in ("3:369", "3:370", "3:374", "3:375", "4:388", "4:389", "4:396"):
        return "special-witnesses"
    if key in ("12:350", "23:350"):
        return "pikachu-witnesses"
    if key == "17:351":
        return "luigi-clocks"
    if key in ("15:365", "15:366"):
        return "sing-clocks"
    if key in ("3:384", "17:264"):
        return "hand-slap-witnesses" if fighter == 3 else "branch-frame-origins"
    if kind in ("neither", "untimed", "slots"):
        return "public-frame-verification"
    name = SPECIALS[fighter]
    return name if name.endswith("-witnesses") else name + "-clocks"


def limits(key: str, row: Context, shift: int) -> str:
    tags: list[str] = []
    if key.startswith("11:"):
        tags.append("copy")
    if key in ("16:343", "16:348"):
        tags.append("second?")
    elif shift == 1 and row["parsed_first_positive_key"] == 2:
        tags.append("first?")
    if row.get("csv_key_overrides"):
        tags.append("gap2")
    if row["public_catalog_active"] == [1]:
        tags.append("entry")
    if key in (
        "4:74",
        "10:343",
        "11:343",
        "15:350",
        "15:358",
        "19:353",
        "17:347",
        "17:348",
        "17:353",
        "17:354",
        "23:347",
        "23:352",
    ):
        tags.append("no-row")
    if key in ("11:344", "11:345", "11:346"):
        tags.append("package")
    if key in ("4:397", "12:354", "12:357", "14:357", "14:362"):
        tags.append("frozen")
    if key in ("16:48", "24:343"):
        tags.append("history")
    if key == "19:354":
        tags.append("carry?")
    if key == "13:66":
        tags.append("geometry")
    return ", ".join(tags) or "-"


def disposition(key: str, kind: str, tags: str, normal: dict[str, str]) -> str:
    if kind == "untimed":
        return "sentinel"
    if "first?" in tags or "second?" in tags:
        return "provisional"
    if key in ("16:48", "24:343", "7:349", "7:352", "4:354", "4:372"):
        return "history"
    if key in ("11:343", "11:344", "11:345", "11:346"):
        return "copy only"
    if key in ("14:65", "6:356", "19:354", "13:66", "2:350", "9:45", "9:212", "9:214", "19:212", "19:214"):
        return "sampled"
    if key in normal:
        return "fresh model"
    if kind in ("bone139", "slots", "poses"):
        return "one source"
    if kind == "neither":
        return "inventory"
    return "compare"


def rows(report: Report) -> list[str]:
    normal = windows()
    additions = set(report["console_supplements"])
    removals = set(report["console_removed_increments"])
    lines: list[str] = []
    for key in sorted(report["contexts"], key=lambda k: tuple(map(int, k.split(":")))):
        row = report["contexts"][key]
        flag = row["console_zeroindex"]
        console = "?" if flag is None else str(int(flag))
        if key in additions:
            console += ">1"
        elif key in removals:
            console += ">0"
        pose_shift = row["packaged_shift"]
        shift = row.get("csv_only_shift", pose_shift)
        kind = activity(row)
        ref = reference(key, kind, normal)
        tags = limits(key, row, shift)
        first = row["parsed_first_positive_key"] or "-"
        low, high = row["csv_key_bounds"]
        cells = (
            f"[{key}]({ref}.md)",
            kind,
            disc_cell(row["disc"]),
            console,
            normal.get(key, "-"),
            f"{low}:{high}/{first}",
            f"{shift:+}/{pose_shift:+}",
            intervals(row["parsed_csv_active"]),
            intervals(row["public_catalog_active"]),
            disposition(key, kind, tags, normal),
            tags,
        )
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def render(report: Report) -> str:
    if fingerprint(report) != PAIRED:
        raise ValueError("Expected the reviewed paired contexts and CSV-scoped Console rules; check input and drift")
    counts = Counter(activity(r) for r in report["contexts"].values())
    summary = ", ".join(f"{kind}: {counts[kind]}" for kind in sorted(counts))
    header = f"""# Action dispositions for [#61](https://git.jacoby6000.com/LiveMindIO/libmelee/issues/61)

**Open.** This ledger covers all 1,592 historical CSV contexts at
[984b492](https://git.jacoby6000.com/LiveMindIO/libmelee/commit/984b49294b12ee2abbcce3f3529d6447450cb86a).
Each row records the package decision and the evidence still needed.
Links point to review families or the [inventory](public-frame-verification.md#remaining-inventory).
They do not certify a live path. Preserve raw keys, signatures and sampled poses.

{summary}.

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
CSV-scoped Console overrides (SHA-256 `{PAIRED}`).
Review changed inputs before updating the pin. Replay lists do not enter it.

```sh
python scripts/action_dispositions.py origins.json | cmp - docs/sweetspot-roster-audit/action-dispositions.md
python -m unittest test_action_dispositions
```

## Fighter:motion (internal IDs)

| Context | Activity | DAT/gen | Console | Raw | CSV/first | Δ row/pose | Slots | Poses | Disposition | Limits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
"""
    return header + "\n".join(rows(report)) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origins", type=Path)
    args = parser.parse_args()
    print(render(json.loads(args.origins.read_text(encoding="utf-8"))), end="")


if __name__ == "__main__":
    main()
