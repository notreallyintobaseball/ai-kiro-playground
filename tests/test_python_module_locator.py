import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from python_module_locator import python_module_locator  # noqa: E402


class PythonModuleLocatorTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def _touch(self, relative: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        return path

    def test_finds_py_files_recursively(self) -> None:
        expected = {
            self._touch("a.py"),
            self._touch("pkg/b.py"),
            self._touch("pkg/sub/c.py"),
        }
        result = python_module_locator(self.root)
        self.assertEqual(set(result), expected)

    def test_ignores_non_py_files(self) -> None:
        self._touch("notes.txt")
        self._touch("script.pyc")
        py_file = self._touch("module.py")
        self.assertEqual(python_module_locator(self.root), [py_file])

    def test_ignores_directories_named_with_py_extension(self) -> None:
        (self.root / "folder.py").mkdir()
        self.assertEqual(python_module_locator(self.root), [])

    def test_empty_folder_returns_empty_list(self) -> None:
        self.assertEqual(python_module_locator(self.root), [])

    def test_returns_list_of_paths(self) -> None:
        self._touch("a.py")
        result = python_module_locator(self.root)
        self.assertIsInstance(result, list)
        self.assertTrue(all(isinstance(p, Path) for p in result))


if __name__ == "__main__":
    unittest.main()
