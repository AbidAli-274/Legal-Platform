---
description: Scaffold a Django model with admin, tests and a migration plan
argument-hint: <app> <ModelName> <fields…>
allowed-tools: Read, Grep, Glob, Edit, Write
---

Add a model from: $ARGUMENTS

Follow the add-django-model skill: derive from `TimestampedModel`, add `Meta.ordering`, `__str__`, register in `admin.py`
with list_display/search_fields, and write a model test in `tests/`. Then tell the user to run `makemigrations`.
