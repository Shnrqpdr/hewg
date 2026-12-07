import json
import subprocess

import pytest

from forge import plugins


class FakeRunner:
    """Records commands; answers list commands with ``listing`` and fails ``failing``."""

    def __init__(self, listing="", failing=()):
        self.listing = listing
        self.failing = failing
        self.calls = []

    def __call__(self, args, **_):
        self.calls.append(args)
        code = 1 if any(f in " ".join(args) for f in self.failing) else 0
        stdout = self.listing if "list" in args else ""
        return subprocess.CompletedProcess(args, code, stdout, "boom" if code else "")

    def writes(self):
        return [c for c in self.calls if "list" not in c and "--version" not in c]


def test_claude_commands_are_exact(tmp_path):
    """Each client's CLI takes a specific shape; a wrong one fails silently later."""
    run = FakeRunner()
    plugins.install("claude", ["default"], tmp_path, run=run)
    assert run.writes()[:2] == [
        ["claude", "plugin", "marketplace", "add", "DietrichGebert/ponytail"],
        ["claude", "plugin", "install", "ponytail@ponytail"],
    ]
    # One marketplace add serves all three official plugins.
    adds = [c for c in run.writes() if "anthropics/claude-plugins-official" in c]
    assert len(adds) == 1


def test_codex_uses_add(tmp_path):
    run = FakeRunner()
    plugins.install("codex", ["default"], tmp_path, run=run)
    assert ["codex", "plugin", "add", "ponytail@ponytail"] in run.writes()


def test_already_present_is_skipped(tmp_path):
    """forge only adds: an installed plugin must not be reinstalled."""
    run = FakeRunner(listing="ponytail\nponytail@ponytail\n")
    actions = plugins.install("claude", ["default"], tmp_path, run=run)
    assert "keep ponytail@ponytail (already installed)" in actions
    assert not any("ponytail" in " ".join(c) for c in run.writes())


def test_failure_is_skip_and_install_continues(tmp_path):
    """One broken plugin must not stop the rest of the install."""
    run = FakeRunner(failing=["install ponytail@ponytail"])
    actions = plugins.install("claude", ["default"], tmp_path, run=run)
    assert "skip ponytail@ponytail: boom" in actions
    assert "install document-skills@anthropic-agent-skills" in actions


def test_unknown_group_fails_before_anything_runs():
    with pytest.raises(ValueError, match="unknown plugin group"):
        plugins.parse_groups("security,nope")
    assert plugins.parse_groups("frontend") == ["default", "frontend"]


def test_no_plugins_runs_nothing(tmp_path):
    run = FakeRunner()
    groups = plugins.parse_groups("security", enabled=False)
    assert plugins.install("claude", groups, tmp_path, run=run) == []
    assert run.calls == []


def test_copilot_never_gets_official_marketplace(tmp_path):
    """Copilot rejects that marketplace's manifest (tested 2026-12-07)."""
    run = FakeRunner()
    actions = plugins.install("copilot", ["default"], tmp_path, run=run)
    assert not any("claude-plugins-official" in " ".join(c) for c in run.calls)
    assert any(a.startswith("skip security-guidance@claude-plugins-official") for a in actions)


def test_copilot_disables_only_non_document_skills(tmp_path):
    run = FakeRunner()
    plugins.install("copilot", ["default"], tmp_path, run=run)
    disabled = {c[-1] for c in run.writes() if c[1:3] == ["skill", "disable"]}
    assert disabled == set(plugins.ANTHROPIC_SKILLS) - plugins.DOCUMENT_SKILLS
    assert not disabled & plugins.DOCUMENT_SKILLS


def test_lsp_writer_keeps_user_entries_and_is_stable(tmp_path):
    """The user's own language servers survive, and re-runs do not churn the file."""
    path = tmp_path / ".copilot/lsp-config.json"
    path.parent.mkdir()
    path.write_text(json.dumps({"lspServers": {"rust": {"command": "ra"}}, "x": 1}))
    plugins.write_copilot_lsp(tmp_path)
    first = path.read_bytes()
    plugins.write_copilot_lsp(tmp_path)
    assert path.read_bytes() == first
    config = json.loads(first)
    assert config["x"] == 1 and config["lspServers"]["rust"] == {"command": "ra"}
    assert set(config["lspServers"]) == {"rust", "pyright", "typescript"}
    plugins.remove_copilot_lsp(tmp_path)
    assert json.loads(path.read_text())["lspServers"] == {"rust": {"command": "ra"}}


def test_serena_installs_with_uv_and_registers(tmp_path):
    run = FakeRunner()
    actions = plugins.install("codex", ["code-intel"], tmp_path, run=run)
    assert ["uv", "tool", "install", "-p", "3.13", "serena-agent"] in run.writes()
    assert "--context=codex" in (tmp_path / ".codex/config.toml").read_text()
    assert any(a.startswith("add serena") for a in actions)


def test_purge_removes_known_plugins_and_third_party_servers(tmp_path):
    """Supernova must clear what forge adds so a reinstall starts clean."""
    run = FakeRunner(listing="ponytail\nponytail@ponytail\ntrailofbits\n")
    (tmp_path / ".codex").mkdir()
    (tmp_path / ".codex/config.toml").write_text(
        '[mcp_servers.github]\nurl = "x"\n[mcp_servers.mine]\ncommand = "y"\n'
    )
    actions = plugins.purge("codex", tmp_path, run=run)
    assert ["codex", "plugin", "remove", "ponytail@ponytail"] in run.writes()
    assert ["codex", "plugin", "marketplace", "remove", "trailofbits"] in run.writes()
    assert "remove MCP github from codex" in actions
    config = (tmp_path / ".codex/config.toml").read_text()
    assert "github" not in config and "mine" in config


def test_broken_cli_gives_one_skip_line(tmp_path):
    """A stub on PATH (VS Code's copilot shim) must not flood the output with skips."""
    run = FakeRunner(failing=["--version"])
    actions = plugins.install("copilot", ["default"], tmp_path, run=run)
    assert actions == ["skip plugins: the copilot CLI is missing or not working"]
    assert plugins.status("copilot", tmp_path, run=run) == [
        "*\t-\tskip: the copilot CLI is missing or not working"
    ]
    assert plugins.purge("copilot", tmp_path, run=run) == [
        "skip plugins: the copilot CLI is missing or not working"
    ]
