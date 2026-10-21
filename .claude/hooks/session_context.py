#!/usr/bin/env python3
"""SessionStart hook: give the agent a short, factual picture of the repo state."""
import subprocess


def git(*args):
    try:
        out = subprocess.run(["git", *args], capture_output=True, text=True, timeout=10)
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def main():
    branch = git("branch", "--show-current") or "(detached)"
    changed = len([line for line in git("status", "--short").splitlines() if line])
    rebase = bool(git("rev-parse", "--git-path", "rebase-merge")) and subprocess.run(
        ["git", "rev-parse", "--verify", "-q", "REBASE_HEAD"], capture_output=True
    ).returncode == 0
    lines = [f"Branch: {branch}. Uncommitted files: {changed}."]
    if rebase:
        lines.append("WARNING: a rebase is in progress. Do not commit until the user resolves it.")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
