import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from get_exception_docstrings import get_exception_docstrings  # noqa: E402


class GetExceptionDocstringsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def _write_module(self, source: str) -> str:
        path = self.root / "module.py"
        path.write_text(textwrap.dedent(source), encoding="utf-8")
        return str(path)

    def test_returns_docstring_of_builtin_derived_exception(self) -> None:
        path = self._write_module(
            '''
            class FooError(Exception):
                """foo docstring"""
            '''
        )
        self.assertEqual(get_exception_docstrings(path), ["foo docstring"])

    def test_returns_docstrings_of_multiple_exceptions_in_order(self) -> None:
        path = self._write_module(
            '''
            class AError(ValueError):
                """a doc"""

            class BError(KeyError):
                """b doc"""
            '''
        )
        self.assertEqual(get_exception_docstrings(path), ["a doc", "b doc"])

    def test_includes_exception_derived_from_local_exception(self) -> None:
        path = self._write_module(
            '''
            class BaseAppError(Exception):
                """base doc"""

            class ChildError(BaseAppError):
                """child doc"""
            '''
        )
        self.assertEqual(
            get_exception_docstrings(path), ["base doc", "child doc"]
        )

    def test_includes_exception_with_attribute_base(self) -> None:
        path = self._write_module(
            '''
            import builtins

            class AttrError(builtins.Exception):
                """attr doc"""
            '''
        )
        self.assertEqual(get_exception_docstrings(path), ["attr doc"])

    def test_skips_exception_without_docstring(self) -> None:
        path = self._write_module(
            '''
            class NoDocError(Exception):
                pass

            class DocError(Exception):
                """has doc"""
            '''
        )
        self.assertEqual(get_exception_docstrings(path), ["has doc"])

    def test_ignores_non_exception_classes(self) -> None:
        path = self._write_module(
            '''
            class Plain:
                """not an exception"""

            class Other(dict):
                """also not an exception"""
            '''
        )
        self.assertEqual(get_exception_docstrings(path), [])

    def test_empty_module_returns_empty_list(self) -> None:
        path = self._write_module("")
        self.assertEqual(get_exception_docstrings(path), [])

    def test_does_not_execute_module(self) -> None:
        marker = self.root / "executed.txt"
        path = self._write_module(
            f'''
            from pathlib import Path
            Path({str(marker)!r}).write_text("ran")

            class SafeError(Exception):
                """safe doc"""
            '''
        )
        self.assertEqual(get_exception_docstrings(path), ["safe doc"])
        self.assertFalse(marker.exists())

    def test_dedents_multiline_docstring(self) -> None:
        path = self._write_module(
            '''
            class MultiError(Exception):
                """first line

                second line
                """
            '''
        )
        self.assertEqual(
            get_exception_docstrings(path), ["first line\n\nsecond line"]
        )

    def test_missing_file_raises_file_not_found(self) -> None:
        with self.assertRaises(FileNotFoundError):
            get_exception_docstrings(str(self.root / "missing.py"))

    def test_invalid_syntax_raises_syntax_error(self) -> None:
        path = self._write_module("class Broken(:\n")
        with self.assertRaises(SyntaxError):
            get_exception_docstrings(path)


if __name__ == "__main__":
    unittest.main()
