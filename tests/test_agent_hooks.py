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
