---
description: Diagnose the failing checks and propose fixes
argument-hint: [job name]
allowed-tools: Bash(pytest:*), Bash(black --check:*), Bash(npm test:*), Bash(npm run build:*), Read, Grep
---

Use the ci-doctor subagent for: $ARGUMENTS (all jobs when empty). Reproduce locally, find the first root cause, and propose the
smallest fix. Apply it only if the user asks.
