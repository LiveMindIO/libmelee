"""Import and typing contracts for libmelee's shared listeners."""

import ast
from pathlib import Path
import unittest

from melee.utils import listener


class ListenerImportTests(unittest.TestCase):
    def test_shared_import_is_independent_of_bots(self) -> None:
        module = ast.parse(Path(listener.__file__).read_text(encoding="utf-8"))
        for node in ast.walk(module):
            if isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0)
                self.assertFalse((node.module or "").startswith(("melee", "botmelee", "crowd_control")))
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertFalse(alias.name.startswith(("melee", "botmelee", "crowd_control")))
