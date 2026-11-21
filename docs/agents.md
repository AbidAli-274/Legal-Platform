# Agent setup

This repository ships a Claude Code configuration so AI agents follow the same conventions as developers.
Everything lives in `CLAUDE.md` and `.claude/`; `scripts/validate_agent_config.py` (also `make agents-check`
and a CI step) checks that it stays consistent.

## Instructions

- `CLAUDE.md`: commands, layout, conventions and hard rules (no secrets, no pushing, no history rewriting).
- `AGENTS.md`: pointer for tools that look for that file name.

## Permissions (`.claude/settings.json`)

Allowed without prompting: tests, `black --check`, `manage.py check`/`makemigrations --check`, `npm test`/`build`,
read-only git. Denied: `git push`, `reset --hard`, `rebase`, `filter-branch`, `rm -rf`, package installs, and reading `.env*`.
Personal overrides go in `.claude/settings.local.json` (git-ignored).

## Hooks (`.claude/hooks/`)

| Hook | Event | Effect |
| --- | --- | --- |
| `block_sensitive.py` | Before Read/Edit/Write | Blocks `.env*` (except `.env.example`), `*.pem`, `*.key` |
| `block_dangerous_bash.py` | Before Bash | Blocks push, hard reset, history rewrites, commit dates, `rm -rf`, `flush`, `DROP`, `cat .env` |
| `session_context.py` | Session start | Reports branch, uncommitted files and any rebase in progress |

Hooks exit with code 2 to block; tests are in `tests/test_agent_hooks.py`.

## Subagents (`.claude/agents/`)

`code-reviewer`, `test-writer`, `migration-checker`, `scraper-debugger`, `frontend-dev`, `security-reviewer`,
`docs-writer`, `api-designer`, `crm-specialist`, `refactorer`, `performance-auditor`, `accessibility-reviewer`,
`release-manager`, `data-model-designer`, `ci-doctor`, `dependency-auditor`, `onboarding-guide`, `changelog-writer`.
Review and audit agents are read-only; builders get Edit/Write.

## Slash commands (`.claude/commands/`)

`/test`, `/lint`, `/migrate-check`, `/new-model`, `/new-endpoint`, `/new-page`, `/review`, `/changelog`,
`/explain`, `/stats`, `/fix-ci`, `/security-scan`.

## Skills (`.claude/skills/`)

`add-django-model`, `add-api-endpoint`, `add-react-page`, `debug-scraper`, `write-commit-message`, `add-celery-task`.

## Adding to the setup

Create the file with the required frontmatter (agents: name, description, tools, model; commands: description,
allowed-tools; skills: name, description), run `make agents-check`, and add a line to this page.
