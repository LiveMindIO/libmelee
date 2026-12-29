"""Disc-free checks of the published #61 ledger."""

import hashlib
import io
import json
import re
import runpy
import sys
import unittest
from collections import Counter
from contextlib import redirect_stdout
from unittest.mock import patch

from scripts.action_dispositions import LEDGER, ROOT, Report, fingerprint, intervals, render, rows


class ActionDispositionTests(unittest.TestCase):
    report: Report
    lines: list[str]

    @classmethod
    def setUpClass(cls) -> None:
        script = ROOT / "scripts/audit-frame-origins.py"
        output = io.StringIO()
        with patch.object(sys, "argv", [str(script)]), redirect_stdout(output):
            runpy.run_path(str(script), run_name="__main__")
        cls.report = json.loads(output.getvalue())
        cls.lines = [line for line in LEDGER.read_text(encoding="utf-8").splitlines() if line.startswith("| [")]

    def test_all_packaged_rows_and_pinned_disc_column(self) -> None:
        self.assertEqual(len(self.lines), 1592)
        cells = [line.split(" | ") for line in self.lines]
        disc = "\n".join(row[2] for row in cells)
        self.assertEqual(
            hashlib.sha256(disc.encode()).hexdigest(),
            "16aeb182bb51fec58baabfa12d55fe6a70e9b47d4925531327fd4db1133445df",
        )
        for row in cells:
            row[2] = "-"
        self.assertEqual([" | ".join(row) for row in cells], rows(self.report))
        self.assertEqual(
            Counter(row[1] for row in cells),
            dict(equal=743, differ=37, poses=10, slots=19, bone139=9, neither=773, untimed=1),
        )
        self.assertEqual(sum(row[4] != "-" for row in cells), 581)
        decisions = {row[0].split("]")[0][3:]: row[9] for row in cells}
        self.assertEqual(decisions["14:342"], "sentinel")
        self.assertEqual(decisions["14:65"], "sampled")
        self.assertEqual(decisions["25:350"], "compare")
        self.assertEqual(decisions["11:346"], "copy only")
        self.assertEqual(decisions["16:48"], "history")
        self.assertEqual(decisions["26:359"], "provisional")
        self.assertEqual(decisions["18:45"], "fresh model")
        for target in set(re.findall(r"\]\(([^)#]+)", LEDGER.read_text(encoding="utf-8"))):
            if not target.startswith("https://"):
                self.assertTrue((LEDGER.parent / target).is_file(), target)

    def test_limits_overlap_without_hiding_uncertainty(self) -> None:
        tags = {line.split("]")[0][3:]: line[:-2].split(" | ")[-1].split(", ") for line in self.lines}
        totals = Counter(tag for group in tags.values() for tag in group)
        self.assertEqual((totals["gap2"], totals["first?"], totals["second?"]), (83, 47, 2))
        self.assertEqual((totals["entry"], totals["no-row"], totals["package"]), (10, 12, 3))
        self.assertEqual(tags["11:343"], ["copy", "no-row"])
        self.assertEqual(tags["11:344"], ["copy", "package"])
        self.assertEqual(tags["19:354"], ["entry", "carry?"])
        self.assertEqual(tags["16:48"], ["history"])
        self.assertEqual(tags["16:343"], ["second?"])
        self.assertEqual(tags["13:66"], ["geometry"])
        self.assertEqual(tags["26:359"], ["first?"])
        self.assertEqual(tags["26:352"], ["gap2"])

    def test_scope_and_drift(self) -> None:
        report = self.report.copy()
        report["contexts"] = dict(reversed(list(report["contexts"].items())))
        report["console_supplements"] = [*report["console_supplements"], "1:269"]
        self.assertNotIn("1:269", report["contexts"])
        self.assertEqual(fingerprint(report), fingerprint(self.report))
        self.assertEqual(rows(report), rows(self.report))
        with self.assertRaisesRegex(ValueError, "paired"):
            render(report)
        report["console_supplements"].remove("9:360")
        self.assertNotEqual(fingerprint(report), fingerprint(self.report))
        self.assertNotEqual(rows(report), rows(self.report))
        del report["contexts"]["14:342"]
        with self.assertRaisesRegex(ValueError, "paired"):
            render(report)

    def test_inclusive_intervals_preserve_gaps(self) -> None:
        self.assertEqual(intervals([]), "-")
        self.assertEqual(intervals([1]), "1")
        self.assertEqual(intervals([1, 3, 4, 7, 9, 10, 11]), "1,3-4,7,9-11")
