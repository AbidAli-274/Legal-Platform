---
description: Scan the repository for secrets and risky patterns
argument-hint: [path]
allowed-tools: Bash(git grep:*), Read, Grep, Glob
---

Use the security-reviewer subagent on: $ARGUMENTS (whole repo when empty). Also run
`git grep -nE "sk-[A-Za-z0-9_-]{20,}|ghp_|AKIA[0-9A-Z]{12}|BEGIN (RSA|PRIVATE) KEY"` and report matches by file and line only,
never the secret value.
