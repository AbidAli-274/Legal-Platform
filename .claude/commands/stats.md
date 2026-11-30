---
description: Show repository statistics: models, endpoints, tests and commits
allowed-tools: Bash(git rev-list:*), Bash(git log:*), Grep, Glob
---

Report: commit count (`git rev-list --count HEAD`), models per app (count `class .*Model|models.Model` in each `models.py`),
registered API routes (`router.register` lines), backend test files in `tests/`, frontend test files in `frontend/src`.
Present a small table. Do not run any tests.
