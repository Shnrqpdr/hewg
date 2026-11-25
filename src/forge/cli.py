"""Command-line entry point for forge.

Commands not built yet exit with code 2 and say so, so scripts can tell them apart
from real failures (code 1).
"""

from importlib.metadata import version
from pathlib import Path
from typing import Annotated

import typer

from forge import standards
from forge.install import install_skills, select_clients
from forge.mcp import register, registry

app = typer.Typer(no_args_is_help=True, help="Personal development CLI for AI-assisted workflows.")
plan_app = typer.Typer(no_args_is_help=True, help="Create implementation plans.")
docs_app = typer.Typer(no_args_is_help=True, help="Check documentation layout.")
standards_app = typer.Typer(no_args_is_help=True, help="Look up coding and docs standards.")
mcp_app = typer.Typer(no_args_is_help=True, help="Register and check MCP servers.")
app.add_typer(plan_app, name="plan")
app.add_typer(docs_app, name="docs")
app.add_typer(standards_app, name="standards")
app.add_typer(mcp_app, name="mcp")


def _not_implemented(command: str) -> None:
    """Report that ``command`` is planned but not built yet.

    Args:
        command: The command name shown to the user.

    Raises:
        typer.Exit: Always, with code 2.
    """
    typer.echo(f"forge {command}: not implemented yet", err=True)
    raise typer.Exit(code=2)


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
    show_version: Annotated[
        bool,
        typer.Option(
            "--version", callback=_print_version, is_eager=True, help="Show version and exit."
        ),
    ] = False,
) -> None:
    """Personal development CLI for AI-assisted workflows."""


@app.command()
def init(path: Annotated[Path, typer.Argument(help="Project folder.")] = Path(".")) -> None:
    """Add missing baseline files to a project. Never overwrites."""
    _not_implemented("init")


@app.command()
def install(
    client: Annotated[str, typer.Option(help="all, copilot, claude, or codex.")] = "all",
    dry_run: Annotated[bool, typer.Option(help="Show what would change; write nothing.")] = False,
) -> None:
    """Install forge skills and register MCP servers in AI clients."""
    home = Path.home()
    try:
        clients = select_clients(client, home)
    except ValueError as error:
        typer.echo(str(error), err=True)
        raise typer.Exit(code=1) from None
    if not clients:
        typer.echo("no supported AI client found (looked for ~/.copilot, ~/.claude, ~/.codex)")
        return
    prefix = "would " if dry_run else ""
    failed = False
    for c in clients:
        for action in install_skills(c, home, dry_run=dry_run):
            typer.echo(f"{c.name}: {prefix}{action}")
        try:
            for action in register.WRITERS[c.name](registry.servers(), home, dry_run=dry_run):
                typer.echo(f"{c.name}: {prefix}{action}")
        except register.RegistrationError as error:
            typer.echo(f"{c.name}: MCP registration failed: {error}", err=True)
            failed = True
    for name in register.missing_tokens(registry.servers()):
        typer.echo(f"note: set {name} in your shell so Codex and Claude can use the GitHub MCP")
    if failed:
        raise typer.Exit(code=1)


@app.command()
def check() -> None:
    """Run the project's checks (lint, tests)."""
    _not_implemented("check")


@plan_app.command("new")
def plan_new(slug: Annotated[str, typer.Argument(help="Short plan name, e.g. add-login.")]) -> None:
    """Create a dated plan file from the template."""
    _not_implemented("plan new")


@docs_app.command("check")
def docs_check() -> None:
    """Validate docs layout and relative links."""
    _not_implemented("docs check")


@standards_app.command("list")
def standards_list() -> None:
    """List all standards."""
    for s in standards.load_all():
        typer.echo(f"{s.id}\t{s.description}")


@standards_app.command("route")
def standards_route(paths: Annotated[list[str], typer.Argument(help="Files to match.")]) -> None:
    """Show which standards apply to the given files."""
    for s in standards.route(paths):
        typer.echo(f"{s.id}\t{s.description}")


@standards_app.command("show")
def standards_show(standard_id: Annotated[str, typer.Argument(help="Standard id.")]) -> None:
    """Print one standard."""
    try:
        typer.echo(standards.get(standard_id).body)
    except KeyError:
        typer.echo(f"unknown standard: {standard_id}", err=True)
        raise typer.Exit(code=1) from None


@mcp_app.command("status")
def mcp_status() -> None:
    """Show which MCP servers are registered in each client."""
    home = Path.home()
    for c in select_clients("all", home):
        for server in registry.servers():
            state = "registered" if register.registered(c.name, server.id, home) else "missing"
            typer.echo(f"{c.name}\t{server.id}\t{state}")


@mcp_app.command("doctor")
def mcp_doctor() -> None:
    """Start each MCP server and check it answers. Exits 1 if any check fails."""
    from forge.mcp import doctor

    servers = registry.servers()
    failed = False
    for server in servers:
        ok, detail = doctor.check(server)
        failed |= not ok
        typer.echo(f"{'ok  ' if ok else 'FAIL'}  {server.id}: {detail}")
    for name in register.missing_tokens(servers):
        failed = True
        typer.echo(f"FAIL  {name} is not set (needed by Codex and Claude for the GitHub MCP)")
    if failed:
        raise typer.Exit(code=1)


@mcp_app.command("serve")
def mcp_serve(
    server: Annotated[str, typer.Argument(help="Server to run, e.g. standards.")],
) -> None:
    """Run a forge MCP server over stdio."""
    if server != "standards":
        typer.echo(f"unknown server: {server} (available: standards)", err=True)
        raise typer.Exit(code=1)
    from forge.mcp import standards_server

    standards_server.run()


if __name__ == "__main__":
    app()
