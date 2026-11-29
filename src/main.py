import ast
import builtins


class FooError(Exception):
    """this is my docstring"""

    def __init__(self) -> None:
        super().__init__("this is fooerror message")


def get_exception_docstrings(module_path: str) -> list[str]:
    """Return the docstrings of exception classes defined in a Python module file.

    The file is parsed with ``ast`` and never imported or executed. A class is
    treated as an exception if it derives from a builtin exception, or from
    another exception class defined earlier in the same file. Exceptions
    without a docstring are skipped.
    """
    with open(module_path, encoding="utf-8") as file:
        tree = ast.parse(file.read(), filename=module_path)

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
