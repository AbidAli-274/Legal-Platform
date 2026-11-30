import json
import subprocess
import sys
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / ".claude" / "hooks" / "block_sensitive.py"


def run(payload):
    return subprocess.run(
        [sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True, text=True
    )


def call(path):
    return run({"tool_name": "Read", "tool_input": {"file_path": path}})


def test_blocks_env_files():
    for path in ("/repo/.env", "/repo/.env.local", "/repo/.env.production", "/repo/server.pem"):
        result = call(path)
        assert result.returncode == 2, path
        assert "secrets" in result.stderr


def test_allows_the_example_file_and_normal_code():
    assert call("/repo/.env.example").returncode == 0
    assert call("/repo/crm/models.py").returncode == 0


def test_ignores_malformed_input():
    result = subprocess.run([sys.executable, str(HOOK)], input="not json", capture_output=True, text=True)
    assert result.returncode == 0


BASH_HOOK = HOOK.parent / "block_dangerous_bash.py"


def bash(command):
    return subprocess.run(
        [sys.executable, str(BASH_HOOK)],
        input=json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}),
        capture_output=True,
        text=True,
    )


def test_bash_hook_blocks_dangerous_commands():
    for command in (
        "git push origin main",
        "git reset --hard HEAD~3",
        "git rebase -i HEAD~5",
        "GIT_COMMITTER_DATE=2020-01-01 git commit -m x",
        "git commit --amend --date 2020-01-01",
        "rm -rf /tmp/x",
        "python manage.py flush",
        "cat .env",
    ):
        assert bash(command).returncode == 2, command


def test_bash_hook_allows_everyday_commands():
    for command in (
        "pytest -q",
        "git status",
        "git diff --stat",
        "git commit -m 'feat: x'",
        "cat .env.example",
        "npm test",
    ):
        assert bash(command).returncode == 0, command


def test_session_context_reports_the_branch():
    script = HOOK.parent / "session_context.py"
    result = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, cwd=HOOK.parent.parent.parent)
    assert result.returncode == 0
    assert result.stdout.startswith("Branch:")
