import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "legalData.settings")

app = Celery("legalData")
app.config_from_object("django.conf:settings", namespace="CELERY")

app.conf.beat_schedule = {
    "weekly-services": {
        "task": "services.tasks.run_weekly_services",
        "schedule": crontab(hour=2, minute=0, day_of_week=0),  # Every Sunday at 2 AM
    },
    "cleanup-old-jobs": {
        "task": "services.tasks.cleanup_old_jobs",
        "schedule": crontab(hour=3, minute=0, day_of_month=1),  # Every 1st day of month at 3 AM
    },
}

app.autodiscover_tasks()
