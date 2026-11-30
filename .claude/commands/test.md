---
description: Run the backend and frontend test suites and summarise failures
argument-hint: [path or -k expression]
allowed-tools: Bash(pytest:*), Bash(npm test:*), Read, Grep
---

Run the tests for: $ARGUMENTS (everything when empty).

1. Backend: `pytest $ARGUMENTS` (when the arguments look like a pytest path or -k expression).
2. Frontend: `cd frontend && npm test` unless the arguments name only backend files.
3. If a tool or package is missing, say so and stop; do not install anything.
4. Summarise: totals, then each failure as `file::test`, the assertion, and the likely cause.
