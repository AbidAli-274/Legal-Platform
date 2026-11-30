# Legal Data Services

Django 5.2 + DRF + Celery backend that scrapes law-firm sites for jobs and attorneys, a CRM app, and a
React (Vite) frontend in `frontend/`. See `README.md` and `docs/architecture.md` for the big picture.

## Commands

| Task | Command |
| --- | --- |
| Backend tests | `pytest` (uses `legalData.test_settings`, in-memory sqlite) |
| Format / check | `black .` / `black --check .` |
| Migrations | `python manage.py makemigrations` then `migrate`; CI runs `makemigrations --check` |
| Frontend tests / build | `cd frontend && npm test` / `npm run build` |
| Local DB | set `DB_ENGINE=sqlite` |

## Layout

- `accounts/` email user + token auth; `firms/`, `jobs/`, `attorneys/` scraped data; `services/` Celery
  tasks, scrapers, health; `crm/` companies, contacts, deals, activities; `core/` shared base model,
  pagination, helpers; `tests/` pytest suite; `frontend/src/` api, hooks, components, pages.

## Conventions

- Models derive from `core.models.TimestampedModel`; register each in its app's `admin.py`.
- API code lives in `<app>/api/{serializers,filters,views}/` and is exported from each `__init__.py`.
- Admin-only endpoints use `services.decorators.IsAdminUser`; job details are the only public API.
- CRM deal stages change only through `Deal.move_to` / `POST .../move/` so history is recorded.
- Commit messages: `type(scope): summary` (feat, fix, refactor, test, docs, build, chore, ci).
- Add or update a test with every behaviour change.

## Rules for agents

- Never read, print or commit `.env` or any secret; configuration comes from environment variables.
- Do not push, force-push, rewrite history or change commit dates unless the user asks.
- Do not install packages or run the scrapers (they hit live websites) without being asked.
- Do not edit existing migrations that have been applied; add a new one.
