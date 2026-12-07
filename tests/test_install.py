import json
import tomllib

import pytest
import yaml

from forge import guidance, install, plugins, standards
from forge.mcp import register, registry

CLAUDE = install.CLIENTS["claude"]


def skill_names(folder):
    return sorted(p.name for p in folder.iterdir())


def test_install_copies_all_skills_and_is_idempotent(tmp_path):
    """Re-running install must converge to the same state, not duplicate or fail."""
    install.install_skills(CLAUDE, tmp_path)
    first = skill_names(tmp_path / ".claude/skills")
    install.install_skills(CLAUDE, tmp_path)
    assert skill_names(tmp_path / ".claude/skills") == first
    assert first == [p.name for p in install.bundled_skills()]


def test_install_never_touches_foreign_skills(tmp_path):
    """Skills from other tools live in the same folder and must survive."""
    foreign = tmp_path / ".claude/skills/other-tool"
    foreign.mkdir(parents=True)
    (foreign / "SKILL.md").write_text("mine")
    install.install_skills(CLAUDE, tmp_path)
    assert (foreign / "SKILL.md").read_text() == "mine"


def test_install_removes_stale_forge_skills(tmp_path):
    """A renamed or deleted forge skill must not linger in the client."""
    stale = tmp_path / ".claude/skills/forge-old"
    stale.mkdir(parents=True)
    install.install_skills(CLAUDE, tmp_path)
    assert not stale.exists()


def test_install_replaces_symlink_without_touching_its_target(tmp_path):
    """Deleting through a symlink would destroy the user's real folder."""
    real = tmp_path / "real-skill"
    real.mkdir()
    (real / "SKILL.md").write_text("keep")
    skills = tmp_path / ".claude/skills"
    skills.mkdir(parents=True)
    (skills / "forge-plan").symlink_to(real)
    install.install_skills(CLAUDE, tmp_path)
    assert (real / "SKILL.md").read_text() == "keep"
    assert not (skills / "forge-plan").is_symlink()


def test_dry_run_writes_nothing(tmp_path):
    """--dry-run is how the user previews changes, so it must be side-effect free."""
    actions = install.install_skills(CLAUDE, tmp_path, dry_run=True)
    assert actions
    assert not (tmp_path / ".claude").exists()


def test_all_selects_only_installed_clients(tmp_path):
    """--client all must not create config folders for tools the user does not have."""
    (tmp_path / ".codex").mkdir()
    assert [c.name for c in install.select_clients("all", tmp_path)] == ["codex"]
    with pytest.raises(ValueError, match="unknown client"):
        install.select_clients("vim", tmp_path)


def test_bundled_skills_have_valid_frontmatter():
    """Clients reject or ignore skills without a matching name and a description."""
    for folder in install.bundled_skills():
        text = (folder / "SKILL.md").read_text()
        meta = yaml.safe_load(text.split("---\n")[1])
        assert meta["name"] == folder.name
        assert meta["description"].strip()


@pytest.mark.parametrize("name", ["copilot", "claude", "codex"])
def test_install_agents_renders_each_client(tmp_path, name):
    """Each client parses a different agent format; a wrong one is silently ignored."""
    client = install.CLIENTS[name]
    install.install_agents(client, tmp_path)
    folder = tmp_path / client.agents
    reviewer = (folder / f"forge-reviewer{client.agent_suffix}").read_text()
    if name == "codex":
        meta = tomllib.loads(reviewer)
        assert meta["name"] == "forge-reviewer" and meta["sandbox_mode"] == "read-only"
        assert "forge-review" in meta["developer_instructions"]
    else:
        meta = yaml.safe_load(reviewer.split("---\n")[1])
        assert meta["name"] == "forge-reviewer" and meta["tools"] == install.READ_ONLY_TOOLS[name]
    assert len(list(folder.iterdir())) == 4


def test_install_agents_owns_only_forge_files(tmp_path):
    """Stale forge agents go; the user's own agents stay."""
    folder = tmp_path / ".claude/agents"
    folder.mkdir(parents=True)
    (folder / "forge-old.md").write_text("stale")
    (folder / "mine.md").write_text("keep")
    install.install_agents(CLAUDE, tmp_path)
    assert not (folder / "forge-old.md").exists()
    assert (folder / "mine.md").read_text() == "keep"


def test_install_instructions_one_file_per_standard(tmp_path):
    """Copilot applies each standard by path; stale forge files go, other folders stay."""
    root = tmp_path / ".copilot/instructions"
    (root / "forge").mkdir(parents=True)
    (root / "forge/old.instructions.md").write_text("stale")
    (root / "mine").mkdir()
    (root / "mine/a.instructions.md").write_text("keep")
    install.install_instructions(tmp_path)
    style = (root / "forge/python-style.instructions.md").read_text()
    assert yaml.safe_load(style.split("---\n")[1]) == {"applyTo": "**/*.py"}
    assert len(list((root / "forge").iterdir())) == len(standards.load_all())
    assert (root / "mine/a.instructions.md").read_text() == "keep"


def test_uninstall_removes_only_what_forge_owns(tmp_path):
    """Uninstall must leave every user-owned skill, agent, instruction, and MCP entry."""
    copilot = install.CLIENTS["copilot"]
    root = tmp_path / ".copilot"
    (root / "skills/mine").mkdir(parents=True)
    (root / "agents").mkdir()
    (root / "agents/mine.agent.md").write_text("keep")
    (root / "instructions/mine").mkdir(parents=True)
    (root / "copilot-instructions.md").write_text("# Mine\n")
    (root / "mcp-config.json").write_text('{"mcpServers": {"mine": {"command": "x"}}}')
    (root / "lsp-config.json").write_text('{"lspServers": {"rust": {"command": "ra"}}}')
    install.install_skills(copilot, tmp_path)
    install.install_agents(copilot, tmp_path)
    install.install_instructions(tmp_path)
    guidance.install("copilot", tmp_path)
    register.register_copilot(registry.servers(), tmp_path)
    plugins.write_copilot_lsp(tmp_path)

    install.uninstall(copilot, tmp_path)

    assert sorted(p.name for p in (root / "skills").iterdir()) == ["mine"]
    assert sorted(p.name for p in (root / "agents").iterdir()) == ["mine.agent.md"]
    assert sorted(p.name for p in (root / "instructions").iterdir()) == ["mine"]
    assert (root / "copilot-instructions.md").read_text() == "# Mine\n"
    servers = json.loads((root / "mcp-config.json").read_text())["mcpServers"]
    assert "forge-standards" not in servers and {"mine", "github"} <= set(servers)
    assert json.loads((root / "lsp-config.json").read_text())["lspServers"] == {
        "rust": {"command": "ra"}
    }


def test_uninstall_codex_keeps_other_servers(tmp_path):
    codex = install.CLIENTS["codex"]
    (tmp_path / ".codex").mkdir()
    (tmp_path / ".codex/config.toml").write_text('# mine\n[mcp_servers.mine]\ncommand = "x"\n')
    register.register_codex(registry.servers(), tmp_path)
    install.uninstall(codex, tmp_path)
    config = (tmp_path / ".codex/config.toml").read_text()
    assert "forge-standards" not in config and "# mine" in config and "mcp_servers.mine" in config
