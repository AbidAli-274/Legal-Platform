---
description: Verify models and migrations are in sync
allowed-tools: Bash(python manage.py makemigrations --check:*), Bash(python manage.py makemigrations --dry-run:*), Bash(git diff:*), Read, Grep
---

1. `git diff --name-only` for changed `models.py` files.
2. Run `DB_ENGINE=sqlite python manage.py makemigrations --check --dry-run`.
3. Report apps with missing migrations and any risky operation the dry run would create. Do not write migrations unless asked.
