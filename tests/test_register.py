import json
import subprocess

import pytest
import tomlkit

from forge.mcp import register
from forge.mcp.registry import Server

OWNED = Server("forge-standards", command=["/py", "-m", "forge.cli"], owned=True)
GITHUB = Server("github", url="https://gh.example/mcp", token_env="GH_VAR")
SERVERS = [OWNED, GITHUB]


def test_copilot_keeps_user_keys_and_foreign_entries(tmp_path):
    """Re-running install must not undo the user's tool allow-list or other servers."""
    path = tmp_path / ".copilot/mcp-config.json"
    path.parent.mkdir()
    path.write_text(
        json.dumps(
            {
                "mcpServers": {
                    "forge-standards": {"type": "http", "url": "old", "tools": ["standards_read"]},
                    "github": {"type": "http", "url": "theirs"},
                    "other": {"type": "stdio", "command": "x"},
                }
            }
        )
    )
    register.register_copilot(SERVERS, tmp_path)
    entries = json.loads(path.read_text())["mcpServers"]
    assert entries["forge-standards"] == {
        "type": "stdio",
        "command": "/py",
        "args": ["-m", "forge.cli"],
        "tools": ["standards_read"],
    }
    assert entries["github"] == {"type": "http", "url": "theirs"}
    assert entries["other"] == {"type": "stdio", "command": "x"}


def test_copilot_adds_missing_third_party_and_is_idempotent(tmp_path):
    """Absent third-party servers are added once; a second run changes nothing."""
    register.register_copilot(SERVERS, tmp_path)
    first = (tmp_path / ".copilot/mcp-config.json").read_text()
    register.register_copilot(SERVERS, tmp_path)
    assert (tmp_path / ".copilot/mcp-config.json").read_text() == first
    assert json.loads(first)["mcpServers"]["github"]["url"] == "https://gh.example/mcp"


def test_codex_preserves_comments_and_user_approval_mode(tmp_path):
    """Codex config is hand-edited; comments and the user's approval choice must survive."""
    path = tmp_path / ".codex/config.toml"
    path.parent.mkdir()
    path.write_text(
        '# my settings\nmodel = "x"\n\n'
        '[mcp_servers.forge-standards]\ncommand = "old"\ndefault_tools_approval_mode = "prompt"\n'
    )
    register.register_codex(SERVERS, tmp_path)
    text = path.read_text()
    doc = tomlkit.parse(text)
    assert text.startswith("# my settings")
    assert doc["mcp_servers"]["forge-standards"]["command"] == "/py"
    assert doc["mcp_servers"]["forge-standards"]["default_tools_approval_mode"] == "prompt"
    assert doc["mcp_servers"]["github"]["bearer_token_env_var"] == "GH_VAR"


def test_codex_auto_approves_new_owned_server(tmp_path):
    """forge-standards is read-only, so a fresh entry should not prompt on every call."""
    register.register_codex([OWNED], tmp_path)
    doc = tomlkit.parse((tmp_path / ".codex/config.toml").read_text())
    assert doc["mcp_servers"]["forge-standards"]["default_tools_approval_mode"] == "approve"


def test_codex_rerun_is_byte_identical(tmp_path):
    """Re-running install must not churn the user's hand-edited Codex file."""
    register.register_codex(SERVERS, tmp_path)
    first = (tmp_path / ".codex/config.toml").read_text()
    register.register_codex(SERVERS, tmp_path)
    assert (tmp_path / ".codex/config.toml").read_text() == first


@pytest.mark.parametrize(
    ("writer", "relpath", "content"),
    [
        (register.register_copilot, ".copilot/mcp-config.json", "{not json"),
        (register.register_codex, ".codex/config.toml", "= broken"),
    ],
)
def test_malformed_config_raises_and_is_not_overwritten(tmp_path, writer, relpath, content):
    """A config forge cannot parse must be reported, never replaced."""
    path = tmp_path / relpath
    path.parent.mkdir()
    path.write_text(content)
    with pytest.raises(register.RegistrationError, match=str(path)):
        writer(SERVERS, tmp_path)
    assert path.read_text() == content


def test_claude_replaces_owned_keeps_foreign_and_never_inlines_tokens(tmp_path):
    """Claude is driven through its CLI; check the exact commands forge issues."""
    calls = []

    def fake_run(cmd, **_):
        calls.append(cmd[2:])
        exists = cmd[2] == "get" and cmd[3] in {"forge-standards", "github"}
        return subprocess.CompletedProcess(cmd, 0 if exists or cmd[2] != "get" else 1, "", "")

    other = Server("context7", url="https://c7.example/mcp", token_env="C7_VAR")
    register.register_claude([OWNED, GITHUB, other], tmp_path, run=fake_run)
    assert ["remove", "-s", "user", "forge-standards"] in calls
    added = {c[3]: json.loads(c[4]) for c in calls if c[0] == "add-json"}
    assert set(added) == {"forge-standards", "context7"}
    assert added["context7"]["headers"] == {"Authorization": "Bearer ${C7_VAR}"}


def test_dry_run_writes_nothing(tmp_path):
    """--dry-run previews changes without touching any client config."""
    register.register_copilot(SERVERS, tmp_path, dry_run=True)
    register.register_codex(SERVERS, tmp_path, dry_run=True)
    assert not (tmp_path / ".copilot").exists()
    assert not (tmp_path / ".codex").exists()


def test_missing_tokens_reports_names_only(monkeypatch):
    """Doctor must say which variable is missing without ever printing a value."""
    monkeypatch.delenv("GH_VAR", raising=False)
    assert register.missing_tokens(SERVERS) == ["GH_VAR"]
    monkeypatch.setenv("GH_VAR", "secret")
    assert register.missing_tokens(SERVERS) == []
