"""Command-line entry point for forge."""

from importlib.metadata import version

import typer

app = typer.Typer(no_args_is_help=True, help="Personal development CLI for AI-assisted workflows.")


def _print_version(value: bool) -> None:
    """Print the installed forge version and exit when ``--version`` is passed.

    Args:
        value: True when the flag was given.

    Raises:
        typer.Exit: Always, after printing, so no command runs.
    """
    if value:
        typer.echo(version("forge"))
        raise typer.Exit()


@app.callback()
def main(
    show_version: bool = typer.Option(
        False, "--version", callback=_print_version, is_eager=True, help="Show version and exit."
    ),
) -> None:
    """Personal development CLI for AI-assisted workflows."""
