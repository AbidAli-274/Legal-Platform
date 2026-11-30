---
name: add-celery-task
description: Add or change a Celery task and its beat schedule.
---

# Add a Celery task

- Define in `services/tasks.py` with `@shared_task`; keep it idempotent and guard against overlapping runs
  (see `run_weekly_services`, which skips while a `ServiceRun` is running).
- Record outcomes in a model (`ServiceRun`), log failures with `exc_info=True`, and re-raise.
- Schedule in `legalData/celery.py` `beat_schedule` with a `crontab`; document it in `docs/architecture.md`.
- Tests: call the function directly with external calls patched (`mock.patch`), as in `tests/test_tasks.py`.
