# Changelog

## Unreleased

### Added
- Email-based user model with token login and logout.
- Models, admin and migrations for firms, jobs, services and attorneys.
- Job details API with search, ordering and a success-only default.
- Weekly services task with a concurrent-run guard, and a configurable monthly cleanup.
- Management commands `report_stats` and `reset_stuck_runs`.
- Health check endpoint, throttling, logging and production security settings.
- Docker, docker compose, Makefile and GitHub Actions CI.

- CRM app: companies, contacts, deals with a stage pipeline and history, activities and tags, with an admin-only API (see `docs/crm.md`).

- Agent setup: `CLAUDE.md`, shared permissions, safety hooks, 18 subagents, 12 slash commands, 6 skills and a validator (see `docs/agents.md`).

### Changed
- Firm domains are stored normalised; scrapers open `Firm.website_url`.
- Job links are unique per firm and are no longer duplicated when a page is re-scraped.
- OpenAI credentials are read from the environment instead of being hardcoded.
