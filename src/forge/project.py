"""Project-level commands: ``init``, ``plan``/``research``/``review new``, and ``check``."""

import re
import shlex
import subprocess
import tomllib
from datetime import date
from importlib.resources import files
from pathlib import Path
from string import Template

TEMPLATES = Path(str(files("forge") / "assets" / "templates"))
DEFAULT_CHECKS = ["uv run ruff check .", "uv run ruff format --check .", "uv run pytest"]
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


def init(root: Path) -> list[tuple[str, bool]]:
    """Copy the baseline files into ``root``, skipping any that already exist.

    ``$name`` in templates becomes the folder name.

    Args:
        root: Project folder; created if missing.

    Returns:
        ``(relative path, created)`` for every baseline file.
    """
    source = TEMPLATES / "init"
    name = root.resolve().name
    results = []
    for template in sorted(p for p in source.rglob("*") if p.is_file()):
        relative = template.relative_to(source)
        target = root / relative
        if target.exists():
            results.append((str(relative), False))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        text = Template(template.read_text(encoding="utf-8")).safe_substitute(name=name)
        target.write_text(text, encoding="utf-8")
        results.append((str(relative), True))
    return results


FOLDERS = {"plan": "plans", "research": "research", "review": "reviews"}


def new_artifact(root: Path, kind: str, slug: str, today: date | None = None) -> Path:
    """Create ``.forge/<folder>/YYYY-MM-DD-<slug>.md`` from the ``kind`` template.

    Args:
        root: Project folder.
        kind: ``plan``, ``research``, or ``review``.
        slug: Lowercase words joined by hyphens, e.g. ``add-login``.
        today: Date for the file name; defaults to today.

    Returns:
        Path of the new file.

    Raises:
        ValueError: If the slug is malformed.
        FileExistsError: If a file with that name already exists.
    """
    if not SLUG.match(slug):
        raise ValueError(f"invalid slug {slug!r}: use lowercase words joined by hyphens")
    today = today or date.today()
    path = root / ".forge" / FOLDERS[kind] / f"{today.isoformat()}-{slug}.md"
    if path.exists():
        raise FileExistsError(path)
    template = (TEMPLATES / f"{kind}.md").read_text(encoding="utf-8")
    text = Template(template).safe_substitute(
        title=slug.replace("-", " ").capitalize(), date=today.isoformat()
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def new_plan(root: Path, slug: str, today: date | None = None) -> Path:
    """Create a dated plan file; see ``new_artifact``."""
    return new_artifact(root, "plan", slug, today)


def check_commands(root: Path) -> list[str]:
    """Return the check commands for ``root``.

    Read from ``[tool.forge] checks`` in ``pyproject.toml`` when present, otherwise the
    defaults (ruff lint, ruff format check, pytest).

    Args:
        root: Project folder.

    Returns:
        Commands in the order they run.
    """
    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        config = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        checks = config.get("tool", {}).get("forge", {}).get("checks")
        if checks is not None:
            return list(checks)
    return list(DEFAULT_CHECKS)


def run_checks(root: Path, commands: list[str], echo=print) -> int:
    """Run ``commands`` in order and stop at the first failure.

    Commands run without a shell, so pipes and ``&&`` are not supported; list each step
    separately instead.

    Args:
        root: Working folder.
        commands: Commands to run.
        echo: Where progress lines go.

    Returns:
        0 when all pass, otherwise the failing command's exit code.
    """
    for command in commands:
        echo(f"$ {command}")
        try:
            code = subprocess.run(shlex.split(command), cwd=root).returncode
        except FileNotFoundError:
            echo(f"command not found: {shlex.split(command)[0]}")
            return 127
        if code != 0:
            echo(f"failed ({code}): {command}")
            return code
    return 0
