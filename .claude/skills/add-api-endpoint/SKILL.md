---
name: add-api-endpoint
description: Add a DRF API for a model following this repo's api/ package layout.
---

# Add an API endpoint

Under `<app>/api/`:

- `serializers/<model>.py`: `<Model>ListSerializer` (compact) and `<Model>Serializer` (full). Make server-controlled fields
  read-only; expose `*_name` helpers via `source="relation.field"`.
- `filters/<model>.py`: a `django_filters.FilterSet` with `icontains` text filters and date ranges.
- `views/<model>.py`: `ModelViewSet` with `StandardPagination`, `IsAdminUser`, `select_related`/`prefetch_related`,
  search and ordering backends, and `@action`s for non-CRUD operations.
- Export from each `__init__.py`; register in `<app>/urls.py` (`router.register(r"api/<plural>", ViewSet, basename="<name>")`).
- Tests: anonymous is rejected, staff can list/create, filters work, bad input returns 400.
- Frontend: add `createResource("/<app>/api/<plural>")` to `frontend/src/api/<app>.js`.
