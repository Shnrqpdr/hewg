from importlib.metadata import version

from typer.testing import CliRunner

from forge.cli import app


def test_version_flag_prints_installed_version():
    """Guards the console entry point wiring and --version contract."""
    result = CliRunner().invoke(app, ["--version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == version("forge")
