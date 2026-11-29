import ast
import builtins
from pathlib import Path


def get_exception_docstrings(module_path: Path) -> list[str]:
    """Return the docstrings of exception classes defined in a Python module file.

    The file is parsed with ``ast`` and never imported or executed. A class is
    treated as an exception if it derives from a builtin exception, or from
    another exception class defined earlier in the same file. Exceptions
    without a docstring are skipped.
    """
    tree = ast.parse(module_path.read_text(encoding="utf-8"), filename=str(module_path))

    builtin_exceptions = {
        name
        for name, obj in vars(builtins).items()
        if isinstance(obj, type) and issubclass(obj, BaseException)
    }
    known_exceptions = set(builtin_exceptions)
    docstrings: list[str] = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        base_names = {
            base.id if isinstance(base, ast.Name) else getattr(base, "attr", "")
            for base in node.bases
        }
        if base_names & known_exceptions:
            known_exceptions.add(node.name)
            docstring = ast.get_docstring(node)
            if docstring is not None:
                docstrings.append(docstring)

    return docstrings
