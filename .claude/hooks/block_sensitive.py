#!/usr/bin/env python3
"""PreToolUse hook: stop agents from reading or writing secret files.

Reads the tool call as JSON on stdin. Exit code 2 blocks the call and shows
the message on stderr to the agent.
"""
import json
import os
import sys

BLOCKED_NAMES = {".env", ".env.local", ".env.production"}
BLOCKED_SUFFIXES = (".pem", ".key")


def is_sensitive(path):
    name = os.path.basename(path or "")
    if name == ".env.example":
        return False
    return name in BLOCKED_NAMES or name.startswith(".env.") or name.endswith(BLOCKED_SUFFIXES)


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    path = (event.get("tool_input") or {}).get("file_path", "")
    if is_sensitive(path):
        print(f"Blocked: {path} may contain secrets. Use .env.example for documentation.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
