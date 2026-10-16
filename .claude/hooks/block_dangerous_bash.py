#!/usr/bin/env python3
"""PreToolUse hook for Bash: block commands that rewrite history, publish, or wipe data.

Exit code 2 blocks the call; the message on stderr goes back to the agent.
"""
import json
import re
import sys

RULES = [
    (r"\bgit\s+push\b", "Pushing is not allowed for agents; ask the user to push."),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard discards work."),
    (r"\bgit\s+(rebase|filter-branch|filter-repo)\b", "History rewriting is not allowed without the user asking."),
    (r"\bgit\s+commit\b.*--date\b", "Do not set commit dates."),
    (r"\bGIT_(AUTHOR|COMMITTER)_DATE\b", "Do not set commit dates."),
    (r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*r", "Recursive force delete is not allowed."),
    (r"\bmanage\.py\s+flush\b", "flush deletes all data."),
    (r"\bDROP\s+(TABLE|DATABASE)\b", "Dropping tables or databases is not allowed."),
    (r"\bcat\s+[^|;&]*\.env(\s|$)", "Do not print .env files."),
]


def violation(command):
    for pattern, message in RULES:
        if re.search(pattern, command, re.IGNORECASE):
            return message
    return None


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    command = (event.get("tool_input") or {}).get("command", "")
    message = violation(command)
    if message:
        print(f"Blocked: {message}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
