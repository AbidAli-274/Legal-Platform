import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "legalData.settings")

app = Celery("legalData")
app.config_from_object("django.conf:settings", namespace="CELERY")

app.conf.beat_schedule = {
    "cleanup-old-jobs": {
        "task": "services.tasks.cleanup_old_jobs",
        "schedule": crontab(hour=3, minute=0, day_of_month=1),  # Every 1st day of month at 3 AM
    },
}

app.autodiscover_tasks()
