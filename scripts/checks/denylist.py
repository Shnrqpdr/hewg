"""Block commits that contain terms from a private, local denylist.

The denylist lives outside the repository (``~/.config/forge/denylist.txt`` by default,
or the path in ``FORGE_DENYLIST``) so the forbidden terms themselves are never committed.
One term per line; blank lines and lines starting with ``#`` are ignored. Matching is
case-insensitive on whole words.

Usage:
    python scripts/checks/denylist.py FILE [FILE ...]

Exit codes:
    0  no term found
    1  a term was found, or the denylist file is missing
"""

import os
import re
import sys
from pathlib import Path

DEFAULT_PATH = Path.home() / ".config" / "forge" / "denylist.txt"


def load_terms(path: Path) -> list[str]:
    """Read denylist terms from ``path``.

    Args:
        path: Denylist file, one term per line.

    Returns:
        The non-empty, non-comment terms.
    """
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def find_hits(files: list[str], terms: list[str]) -> list[str]:
    """Return ``file:line: term`` for every denylisted term in ``files``.

    Files that are not UTF-8 text are skipped.

    Args:
        files: Paths to scan.
        terms: Terms to search for.

    Returns:
        One message per match.
    """
    pattern = re.compile(r"\b(" + "|".join(map(re.escape, terms)) + r")\b", re.IGNORECASE)
    hits = []
    for name in files:
        try:
            text = Path(name).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            for match in pattern.finditer(line):
                hits.append(f"{name}:{number}: {match.group(0)}")
    return hits


def main(argv: list[str]) -> int:
    """Run the check on the given files.

    Args:
        argv: File paths passed by pre-commit.

    Returns:
        Process exit code.
    """
    path = Path(os.environ.get("FORGE_DENYLIST", DEFAULT_PATH))
    if not path.is_file():
        print(f"denylist not found at {path}; create it to allow commits", file=sys.stderr)
        return 1
    terms = load_terms(path)
    if not terms:
        return 0
    hits = find_hits(argv, terms)
    for hit in hits:
        print(f"denylisted term: {hit}", file=sys.stderr)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
