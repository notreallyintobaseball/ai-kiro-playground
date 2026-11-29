from pathlib import Path

from get_exception_docstrings import get_exception_docstrings
from python_module_locator import python_module_locator


class Docstring:
    def __init__(self, project_name: str, module_path: Path, body: str) -> None:
        self.project_name = project_name
        self.module_path = module_path
        self.body = body


class Pede:
    def __init__(self, project_folder_paths: list[Path]) -> None:
        self.project_folder_paths = project_folder_paths

    def extract(self) -> list[Docstring]:
        """Return the exception docstrings found in all modules of the project folders."""
        docstrings: list[Docstring] = []
        for folder in self.project_folder_paths:
            for module_path in python_module_locator(folder):
                for body in get_exception_docstrings(module_path):
                    docstrings.append(Docstring(folder.name, module_path, body))
        return docstrings
