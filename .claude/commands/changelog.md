---
description: Update CHANGELOG.md from recent commits
argument-hint: [since-ref]
allowed-tools: Bash(git log:*), Read, Edit
---

Use the changelog-writer subagent. Look at commits since: $ARGUMENTS (or since the last CHANGELOG change when empty) and
update the "Unreleased" section.
