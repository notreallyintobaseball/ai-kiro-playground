from pathlib import Path


def python_module_locator(folder: Path) -> list[Path]:
    """Recursively find all files with a .py extension under a folder."""
    return [path for path in folder.rglob("*.py") if path.is_file()]
