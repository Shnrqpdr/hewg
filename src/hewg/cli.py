"""Command-line entry point for hewg."""

from importlib.metadata import version
from pathlib import Path
from typing import Annotated

import typer

from hewg import denylist as denylist_module
from hewg import docs_check as docs_check_module
from hewg import guidance, plugins, project, standards
from hewg.install import install_agents, install_instructions, install_skills, select_clients
from hewg.mcp import register, registry

app = typer.Typer(help="Personal development CLI for AI-assisted workflows.")
plan_app = typer.Typer(no_args_is_help=True, help="Create implementation plans.")
docs_app = typer.Typer(no_args_is_help=True, help="Check documentation layout.")
standards_app = typer.Typer(no_args_is_help=True, help="Look up coding and docs standards.")
mcp_app = typer.Typer(no_args_is_help=True, help="Register and check MCP servers.")
self_app = typer.Typer(no_args_is_help=True, help="Manage the hewg installation.")
plugins_app = typer.Typer(no_args_is_help=True, help="Show community plugin groups and state.")
research_app = typer.Typer(no_args_is_help=True, help="Create research notes.")
review_app = typer.Typer(no_args_is_help=True, help="Create review reports.")
app.add_typer(plan_app, name="plan")
app.add_typer(research_app, name="research")
app.add_typer(review_app, name="review")
app.add_typer(docs_app, name="docs")
app.add_typer(standards_app, name="standards")
app.add_typer(mcp_app, name="mcp")
app.add_typer(plugins_app, name="plugins")
app.add_typer(self_app, name="self")


def _print_version(value: bool) -> None:
    """Print the installed hewg version and exit when ``--version`` is passed.

    Args:
        value: True when the flag was given.

    Raises:
        typer.Exit: Always, after printing, so no command runs.
    """
    if value:
        typer.echo(version("hewg"))
        raise typer.Exit()


def _supernova(dry_run: bool) -> list[str]:
    """Remove everything hewg installs from every client found; see ``main``.

    Args:
        dry_run: Report without changing anything.

    Returns:
        One line per action, prefixed with the client name.
    """
    from hewg.install import uninstall as remove_client

    home = Path.home()
    lines = []
    for c in select_clients("all", home):
        actions = plugins.purge(c.name, home, dry_run=dry_run)
        try:
            actions += remove_client(c, home, dry_run=dry_run)
        except (ValueError, register.RegistrationError) as error:
            actions.append(f"skip uninstall: {error}")
        lines += [f"{c.name}: {a}" for a in actions]
    return lines + [f"uv: {a}" for a in plugins.purge_serena(dry_run=dry_run)]


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    show_version: Annotated[
        bool,
        typer.Option(
            "--version", callback=_print_version, is_eager=True, help="Show version and exit."
        ),
    ] = False,
    supernova: Annotated[
        bool,
        typer.Option(
            "--supernova",
            help="Remove everything hewg installs, including plugins, marketplaces, Serena, "
            "and the github/context7/markitdown MCP servers, even ones you had before hewg. "
            "Asks first. For a clean reinstall.",
        ),
    ] = False,
    dry_run: Annotated[
        bool, typer.Option(help="With --supernova: list what would go, remove nothing.")
    ] = False,
) -> None:
    """Personal development CLI for AI-assisted workflows."""
    if not supernova:
        if ctx.invoked_subcommand is None:
            typer.echo(ctx.get_help())
        return
    plan = _supernova(dry_run=True)
    for line in plan:
        typer.echo(f"{'would ' if dry_run else ''}{line}")
    if dry_run or not plan:
        raise typer.Exit()
    typer.confirm(
        "Remove all of the above? This includes plugins you may have had before hewg", abort=True
    )
    for line in _supernova(dry_run=False):
        typer.echo(line)
    typer.echo("supernova done; run hewg install for a clean install")
    raise typer.Exit()


@app.command()
def init(path: Annotated[Path, typer.Argument(help="Project folder.")] = Path(".")) -> None:
    """Add missing baseline files to a project. Never overwrites."""
    for relative, created in project.init(path):
        typer.echo(f"{'create' if created else 'keep  '}  {relative}")


@app.command()
def install(
    client: Annotated[str, typer.Option(help="all, copilot, claude, or codex.")] = "all",
    dry_run: Annotated[bool, typer.Option(help="Show what would change; write nothing.")] = False,
    plugin_groups: Annotated[
        str | None,
        typer.Option("--plugins", help="Extra plugin groups: security, frontend, code-intel."),
    ] = None,
    no_plugins: Annotated[bool, typer.Option(help="Install no community plugins.")] = False,
) -> None:
    """Install hewg skills, agents, and guidance, plugins, and MCP servers in AI clients."""
    home = Path.home()
    try:
        groups = plugins.parse_groups(plugin_groups, enabled=not no_plugins)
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
        actions = install_skills(c, home, dry_run=dry_run) + install_agents(
            c, home, dry_run=dry_run
        )
        if c.name == "copilot":
            actions += install_instructions(home, dry_run=dry_run)
        for action in actions:
            typer.echo(f"{c.name}: {prefix}{action}")
        try:
            for action in guidance.install(c.name, home, dry_run=dry_run):
                typer.echo(f"{c.name}: {prefix}{action}")
        except ValueError as error:
            typer.echo(f"{c.name}: guidance not written: {error}", err=True)
            failed = True
        try:
            for action in register.WRITERS[c.name](registry.servers(), home, dry_run=dry_run):
                typer.echo(f"{c.name}: {prefix}{action}")
        except register.RegistrationError as error:
            typer.echo(f"{c.name}: MCP registration failed: {error}", err=True)
            failed = True
        try:
            for action in plugins.install(c.name, groups, home, dry_run=dry_run):
                typer.echo(f"{c.name}: {prefix}{action}")
        except register.RegistrationError as error:
            typer.echo(f"{c.name}: plugins failed: {error}", err=True)
            failed = True
    for name in register.missing_tokens(registry.servers()):
        typer.echo(f"note: set {name} in your shell so Codex and Claude can use the GitHub MCP")
    if failed:
        raise typer.Exit(code=1)


@app.command()
def uninstall(
    client: Annotated[str, typer.Option(help="all, copilot, claude, or codex.")] = "all",
    dry_run: Annotated[bool, typer.Option(help="Show what would change; write nothing.")] = False,
) -> None:
    """Remove what hewg installed. Plugins, Serena, and other MCP servers stay."""
    from hewg.install import uninstall as remove_client

    home = Path.home()
    try:
        clients = select_clients(client, home)
    except ValueError as error:
        typer.echo(str(error), err=True)
        raise typer.Exit(code=1) from None
    prefix = "would " if dry_run else ""
    failed = False
    for c in clients:
        try:
            for action in remove_client(c, home, dry_run=dry_run):
                typer.echo(f"{c.name}: {prefix}{action}")
        except (ValueError, register.RegistrationError) as error:
            typer.echo(f"{c.name}: uninstall incomplete: {error}", err=True)
            failed = True
    if failed:
        raise typer.Exit(code=1)


@app.command()
def denylist(files: Annotated[list[str], typer.Argument(help="Files to scan.")]) -> None:
    """Fail if any file contains a term from ~/.config/hewg/denylist.txt."""
    raise typer.Exit(code=denylist_module.run(files))


@app.command()
def check() -> None:
    """Run the project's checks in order, stopping at the first failure.

    Commands come from [tool.hewg] checks in pyproject.toml, or default to ruff and pytest.
    """
    root = Path.cwd()
    problem = project.version_problem(root, version("hewg"))
    if problem:
        typer.echo(problem, err=True)
        raise typer.Exit(code=1)
    code = project.run_checks(root, project.check_commands(root), echo=typer.echo)
    if code:
        raise typer.Exit(code=code)
    typer.echo("all checks passed")


def _new(kind: str, slug: str) -> None:
    """Create a dated ``kind`` file and print its path, or exit 1 with the reason.

    Args:
        kind: ``plan``, ``research``, or ``review``.
        slug: Short name, e.g. ``add-login``.
    """
    try:
        typer.echo(project.new_artifact(Path.cwd(), kind, slug))
    except (ValueError, FileExistsError) as error:
        typer.echo(f"cannot create {kind}: {error}", err=True)
        raise typer.Exit(code=1) from None


@self_app.command("update")
def self_update() -> None:
    """Reinstall hewg at its newest release tag, then re-run hewg install."""
    import subprocess

    # uv tool upgrade cannot move an install pinned to a tag, so reinstall at the newest one.
    tags = subprocess.run(
        ["git", "ls-remote", "--tags", project.REPO], capture_output=True, text=True
    )
    tag = project.latest_tag(tags.stdout) if tags.returncode == 0 else None
    if tag is None:
        typer.echo(f"cannot find a release tag in {project.REPO}: {tags.stderr.strip()}", err=True)
        raise typer.Exit(code=1)
    spec = f"hewg @ git+{project.REPO}@{tag}"
    for command in (["uv", "tool", "install", "--force", spec], ["hewg", "install"]):
        typer.echo(f"$ {' '.join(command)}")
        code = subprocess.run(command).returncode
        if code:
            raise typer.Exit(code=code)


@plan_app.command("new")
def plan_new(slug: Annotated[str, typer.Argument(help="Short plan name, e.g. add-login.")]) -> None:
    """Create a dated plan file from the template."""
    _new("plan", slug)


@research_app.command("new")
def research_new(slug: Annotated[str, typer.Argument(help="Short name, e.g. pick-orm.")]) -> None:
    """Create a dated research file in .hewg/research/."""
    _new("research", slug)


@review_app.command("new")
def review_new(slug: Annotated[str, typer.Argument(help="Short name, e.g. auth-pr.")]) -> None:
    """Create a dated review file in .hewg/reviews/."""
    _new("review", slug)


@docs_app.command("check")
def docs_check(
    path: Annotated[Path, typer.Argument(help="Project folder.")] = Path("."),
) -> None:
    """Check that docs/README.md exists, relative links resolve, and no section is empty."""
    problems = docs_check_module.check(path)
    for problem in problems:
        typer.echo(problem)
    if problems:
        raise typer.Exit(code=1)
    typer.echo("docs ok")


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


@standards_app.command("search")
def standards_search(
    query: Annotated[str, typer.Argument(help="Words that must all appear.")] = "",
    topic: Annotated[str | None, typer.Option(help="Keep one topic, e.g. python.")] = None,
    category: Annotated[
        str | None, typer.Option(help="Keep one category: standard, guide, or pattern.")
    ] = None,
) -> None:
    """Search standards by text, topic, and category."""
    for s in standards.search(query, topic=topic, category=category):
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
    from hewg.mcp import doctor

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


@plugins_app.command("list")
def plugins_list() -> None:
    """Show the plugin groups and what each one installs."""
    for group in plugins.GROUPS:
        members = [p.id for p in plugins.PLUGINS if p.group == group]
        if group == "code-intel":
            members = ["serena (MCP server, installed with uv)"]
        typer.echo(f"{group}{' (always)' if group == 'default' else ''}: {', '.join(members)}")


@plugins_app.command("status")
def plugins_status() -> None:
    """Show each plugin's state in every client found."""
    home = Path.home()
    for c in select_clients("all", home):
        for line in plugins.status(c.name, home):
            typer.echo(f"{c.name}\t{line}")


@mcp_app.command("serve")
def mcp_serve(
    server: Annotated[str, typer.Argument(help="Server to run, e.g. standards.")],
) -> None:
    """Run a hewg MCP server over stdio."""
    if server != "standards":
        typer.echo(f"unknown server: {server} (available: standards)", err=True)
        raise typer.Exit(code=1)
    from hewg.mcp import standards_server

    standards_server.run()


if __name__ == "__main__":
    app()
