import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from pede import Docstring, Pede  # noqa: E402


class PedeTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def _project(self, name: str) -> Path:
        folder = self.root / name
        folder.mkdir()
        return folder

    def _write(self, path: Path, source: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")
        return path

    def test_init_stores_project_folder_paths(self) -> None:
        folders = [self.root / "a", self.root / "b"]
        self.assertEqual(Pede(folders).project_folder_paths, folders)

    def test_extract_returns_docstring_objects(self) -> None:
        project = self._project("proj")
        module = self._write(
            project / "errors.py",
            'class AError(Exception):\n    """a doc"""\n',
        )
        result = Pede([project]).extract()
        self.assertEqual(len(result), 1)
        self.assertIsInstance(result[0], Docstring)
        self.assertEqual(result[0].project_name, "proj")
        self.assertEqual(result[0].module_path, module)
        self.assertEqual(result[0].body, "a doc")

    def test_extract_searches_subfolders(self) -> None:
        project = self._project("proj")
        module = self._write(
            project / "pkg" / "sub" / "errors.py",
            'class DeepError(ValueError):\n    """deep doc"""\n',
        )
        result = Pede([project]).extract()
        self.assertEqual([d.module_path for d in result], [module])
        self.assertEqual([d.body for d in result], ["deep doc"])

    def test_extract_combines_multiple_projects(self) -> None:
        first = self._project("first")
        second = self._project("second")
        self._write(first / "e.py", 'class AError(Exception):\n    """a doc"""\n')
        self._write(second / "e.py", 'class BError(Exception):\n    """b doc"""\n')
        result = Pede([first, second]).extract()
        self.assertEqual(
            [(d.project_name, d.body) for d in result],
            [("first", "a doc"), ("second", "b doc")],
        )

    def test_extract_returns_all_docstrings_from_one_module(self) -> None:
        project = self._project("proj")
        self._write(
            project / "e.py",
            'class AError(Exception):\n    """a doc"""\n\n'
            'class BError(Exception):\n    """b doc"""\n',
        )
        result = Pede([project]).extract()
        self.assertEqual([d.body for d in result], ["a doc", "b doc"])

    def test_extract_ignores_modules_without_documented_exceptions(self) -> None:
        project = self._project("proj")
        self._write(project / "plain.py", 'class Plain:\n    """not an error"""\n')
        self._write(project / "nodoc.py", "class NoDocError(Exception):\n    pass\n")
        self.assertEqual(Pede([project]).extract(), [])

    def test_extract_ignores_non_python_files(self) -> None:
        project = self._project("proj")
        self._write(
            project / "errors.txt",
            'class AError(Exception):\n    """a doc"""\n',
        )
        self.assertEqual(Pede([project]).extract(), [])

    def test_extract_with_no_folders_returns_empty_list(self) -> None:
        self.assertEqual(Pede([]).extract(), [])

    def test_extract_with_empty_project_returns_empty_list(self) -> None:
        project = self._project("proj")
        self.assertEqual(Pede([project]).extract(), [])


if __name__ == "__main__":
    unittest.main()
