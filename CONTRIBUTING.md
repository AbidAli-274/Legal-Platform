# Contributing

## Setup

```bash
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt
pre-commit install
```

## Workflow

- Keep each commit focused on one change, with a message in the form `type(scope): summary`
  (`feat`, `fix`, `refactor`, `test`, `docs`, `build`, `chore`).
- Add or update tests with every behaviour change and run `pytest`.
- Format with `black .` before committing.
- Never commit secrets. Configuration belongs in environment variables (see `.env.example`).

## Adding a model

1. Derive from `core.models.TimestampedModel` unless the table needs different timestamps.
2. Register it in the app's `admin.py`.
3. Create the migration with `python manage.py makemigrations` and commit it with the model.

## Working with AI agents

Agents follow `CLAUDE.md`. Run `make agents-check` after changing anything under `.claude/`.
