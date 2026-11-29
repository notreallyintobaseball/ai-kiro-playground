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

## Releasing

Releases are created by the `release` GitHub workflow (`.github/workflows/release.yaml`). Pushing a branch named `releases/<version>` publishes a release for that version.

1. Make sure the changes to release are on `main`, and that `version` in `pyproject.toml` is set to the version being released.
2. Create a branch from `main` named `releases/<version>`, where `<version>` is a semantic version without a `v` prefix, for example `0.2.0`, or `1.0.0-rc.1` for a pre-release:

   ```bash
   git checkout main
   git pull
   git checkout -b releases/0.2.0
   ```

3. Push the branch:

   ```bash
   git push -u origin releases/0.2.0
   ```

The workflow then:

- Validates the version in the branch name. Names such as `releases/v0.2.0` or `releases/0.2` fail the workflow.
- Checks that the version in the branch name matches `version` in `pyproject.toml`. A mismatch fails the workflow.
- Generates the release notes with [git-cliff](https://git-cliff.org), using `cliff.toml`, from the commits since the previous release tag.
- Creates a GitHub release with the tag `v<version>` on the pushed commit. Versions with a pre-release suffix are marked as pre-releases.

If a release with the same tag already exists, the workflow does nothing. To correct a release, delete the release and its tag on GitHub, then re-run the workflow from the Actions tab.

To preview the release notes locally, install git-cliff (for example `pip install git-cliff`) and run:

```bash
git cliff --unreleased --tag v0.2.0
```

Commit messages that follow [Conventional Commits](https://www.conventionalcommits.org) (`feat:`, `fix:`, `docs:` and so on) are grouped by type in the notes. Other commits are listed under "Other".
