---
name: add-django-model
description: Add a Django model to this project with admin, tests and migration notes. Use when asked to add or change a model.
---

# Add a Django model

1. Pick the app (`firms`, `jobs`, `attorneys`, `services`, `crm`, `accounts`) and open its `models.py`.
2. Derive from `core.models.TimestampedModel` (gives `created_at`/`updated_at`). Use `models.TextChoices` for statuses.
3. Add `class Meta: ordering = [...]`, a `__str__`, `related_name` on every relation, and `UniqueConstraint`/indexes where the data needs them.
4. Register in the app's `admin.py` with `list_display`, `list_filter`, `search_fields`, `raw_id_fields` for relations,
   and `readonly_fields = ("created_at", "updated_at")`.
5. Add tests in `tests/` for defaults, `__str__`, constraints and any methods.
6. Tell the user to run `python manage.py makemigrations <app>`; never hand-write migrations.
7. If an API is needed, continue with the add-api-endpoint skill. Update `docs/` and `CHANGELOG.md`.
