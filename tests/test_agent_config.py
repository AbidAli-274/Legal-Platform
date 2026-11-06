import stat

from scripts import validate_agent_config as v


def test_repository_agent_config_is_valid():
    assert v.validate() == []


def test_parse_frontmatter():
    assert v.parse_frontmatter("---\nname: a\ndescription: b c\n---\nbody") == {"name": "a", "description": "b c"}
    assert v.parse_frontmatter("no frontmatter") is None
    assert v.parse_frontmatter("---\nbroken line\n---\n") is None


def test_missing_keys_and_wrong_names_are_reported(tmp_path, monkeypatch):
    agents = tmp_path / ".claude" / "agents"
    agents.mkdir(parents=True)
    (tmp_path / ".claude" / "settings.json").write_text("{}")
    (agents / "good.md").write_text("---\nname: other\ndescription: d\ntools: Read\nmodel: sonnet\n---\n")
    monkeypatch.setattr(v, "ROOT", tmp_path)
    monkeypatch.setattr(v, "CLAUDE", tmp_path / ".claude")
    problems = v.validate()
    assert any("should be 'good'" in p for p in problems)


def test_missing_hook_script_is_reported(tmp_path, monkeypatch):
    (tmp_path / ".claude").mkdir()
    settings = '{"hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": "python3 .claude/hooks/nope.py"}]}]}}'
    (tmp_path / ".claude" / "settings.json").write_text(settings)
    monkeypatch.setattr(v, "ROOT", tmp_path)
    monkeypatch.setattr(v, "CLAUDE", tmp_path / ".claude")
    assert any("nope.py does not exist" in p for p in v.validate())


def test_non_executable_hook_is_reported(tmp_path, monkeypatch):
    hooks = tmp_path / ".claude" / "hooks"
    hooks.mkdir(parents=True)
    script = hooks / "h.py"
    script.write_text("#!/usr/bin/env python3\n")
    script.chmod(script.stat().st_mode & ~(stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH))
    (tmp_path / ".claude" / "settings.json").write_text(
        '{"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "python3 .claude/hooks/h.py"}]}]}}'
    )
    monkeypatch.setattr(v, "ROOT", tmp_path)
    monkeypatch.setattr(v, "CLAUDE", tmp_path / ".claude")
    assert any("not executable" in p for p in v.validate())
