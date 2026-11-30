---
description: Review the current uncommitted changes
allowed-tools: Bash(git diff:*), Bash(git status:*), Read, Grep, Glob
---

Use the code-reviewer subagent on the current working tree changes (`git diff` and `git diff --staged`).
Return findings by severity with `file:line` and a concrete fix, or state that nothing was found.
