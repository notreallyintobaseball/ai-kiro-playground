# pede

python's exception docstring extractor

Pede scans the Python files in one or more project folders and collects the docstrings of the exception classes it finds. Files are parsed, not imported, so the scanned code is never executed.

## Installation

Pede is installed directly from Git.

```bash
pip install git+https://github.com/notreallyintobaseball/ai-kiro-playground.git
```

To install a specific branch, tag or commit, append it after an `@`:

```bash
pip install git+https://github.com/notreallyintobaseball/ai-kiro-playground.git@main
```

Requires Python 3.9 or later.

## Usage

Create a `Pede` with a list of project folders, then call `extract()`. It returns a list of `Docstring` objects, one for each documented exception class.

```python
from pathlib import Path

from pede import Pede

pede = Pede([Path("path/to/project")])

for docstring in pede.extract():
    print(docstring.project_name)
    print(docstring.module_path)
    print(docstring.body)
```

Each `Docstring` has these attributes:

- `project_name`: the name of the project folder.
- `module_path`: the path of the Python file that defines the exception.
- `body`: the text of the exception docstring.

The module can also be imported as a whole:

```python
import pede

pede.Pede([...])
```

For example, given a project with a file containing:

```python
class PaymentError(Exception):
    """Raised when a payment cannot be processed."""
```

`extract()` returns one `Docstring` whose `body` is `Raised when a payment cannot be processed.`

## Behavior notes

- Only classes that inherit from a built-in exception, or from another exception defined earlier in the same file, are detected.
- Exceptions without a docstring are skipped.
- A file with a syntax error raises `SyntaxError`.
