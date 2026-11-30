---
description: Check formatting with black and report files that need changes
allowed-tools: Bash(black --check:*), Read
---

Run `black --check .`. List the files that would change. Do not reformat unless the user asks; if they do, run `black .`
and show `git diff --stat`.
