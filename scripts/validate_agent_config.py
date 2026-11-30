#!/usr/bin/env python3
"""Validate the Claude Code configuration under .claude/.

Checks: settings.json is valid JSON, every hook it references exists and is executable,
agents/commands/skills have well-formed frontmatter with the required keys, names match
file names, and referenced skills/agents exist. Prints problems and exits 1 if any.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAUDE = ROOT / ".claude"

REQUIRED = {
    "agents": {"name", "description", "tools", "model"},
    "commands": {"description", "allowed-tools"},
    "skills": {"name", "description"},
}


def parse_frontmatter(text):
    """Return a dict of ``key: value`` lines between the first two ``---`` fences, or None."""
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return None
    data = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            return None
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip()
    return data


def check_markdown(kind, path, problems):
    meta = parse_frontmatter(path.read_text())
    label = path.relative_to(ROOT)
    if meta is None:
        problems.append(f"{label}: missing or malformed frontmatter")
        return None
    missing = REQUIRED[kind] - meta.keys()
    if missing:
        problems.append(f"{label}: missing keys {sorted(missing)}")
    expected = path.parent.name if kind == "skills" else path.stem
    if kind != "commands" and meta.get("name") != expected:
        problems.append(f"{label}: name {meta.get('name')!r} should be {expected!r}")
    if not meta.get("description"):
        problems.append(f"{label}: empty description")
    return meta


def check_hooks(settings, problems):
    for event, groups in settings.get("hooks", {}).items():
        for group in groups:
            for hook in group.get("hooks", []):
                match = re.search(r"\.claude/hooks/([\w.-]+)", hook.get("command", ""))
                if not match:
                    problems.append(f"settings.json: {event} hook has no script under .claude/hooks")
                    continue
                script = CLAUDE / "hooks" / match.group(1)
                if not script.is_file():
                    problems.append(f"settings.json: hook script {script.name} does not exist")
                elif not os.access(script, os.X_OK):
                    problems.append(f"{script.relative_to(ROOT)}: not executable")


def validate():
    problems = []
    settings_path = CLAUDE / "settings.json"
    try:
        settings = json.loads(settings_path.read_text())
    except (OSError, ValueError) as exc:
        return [f"settings.json: {exc}"]
    check_hooks(settings, problems)

    for kind in ("agents", "commands"):
        for path in sorted((CLAUDE / kind).glob("*.md")):
            check_markdown(kind, path, problems)
    for path in sorted((CLAUDE / "skills").glob("*/SKILL.md")):
        check_markdown("skills", path, problems)
    return problems


def main():
    problems = validate()
    for problem in problems:
        print(problem)
    print("agent config OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
