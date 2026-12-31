"""Import and typing contracts for libmelee's shared listeners."""

import ast
from pathlib import Path
import unittest
from typing import TYPE_CHECKING

from melee.utils import listener

if TYPE_CHECKING:
    from typing import assert_type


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

    def test_v1_exports_have_shared_identity(self) -> None:
        from melee.bot import listener as legacy

        self.assertIs(legacy.Listener, listener.Listener)
        self.assertIs(legacy.SimpleListener, listener.SimpleListener)
        self.assertIs(legacy.Listeners, listener.Listeners)
        self.assertIs(legacy.ListenerOrCallable, listener.ListenerOrCallable)

        def render(value: int, /) -> str:
            return str(value)

        callbacks = legacy.Listeners[[int], str]()
        named: legacy.ListenerOrCallable[[int], str] = listener.SimpleListener("render", render)
        registered = callbacks.add(named)
        plain = callbacks.add(render)
        if TYPE_CHECKING:
            assert_type(callbacks, listener.Listeners[[int], str])
            assert_type(registered, listener.Listener[[int], str])
            assert_type(plain, legacy.Listener[[int], str])
            assert_type(plain(1), str)
        self.assertIs(registered, named)
        self.assertEqual(plain(1), "1")
