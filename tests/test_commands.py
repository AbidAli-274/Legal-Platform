from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.utils import timezone

from jobs.models import JobLink
from services.models import ServiceRun


def test_reset_stuck_runs_only_touches_old_runs(db):
    old = ServiceRun.objects.create(started_at=timezone.now() - timedelta(hours=10))
    fresh = ServiceRun.objects.create()
    call_command("reset_stuck_runs", "--hours", "6", stdout=StringIO())
    old.refresh_from_db()
    fresh.refresh_from_db()
    assert old.status == "failed" and old.completed_at is not None
    assert fresh.status == "running"


def test_report_stats_lists_counts(firm):
    JobLink.objects.create(firm=firm, job_url="https://acme.example/1", status="completed")
    out = StringIO()
    call_command("report_stats", stdout=out)
    text = out.getvalue()
    assert "Firms: 1" in text
    assert "Job links: 1" in text
    assert "completed: 1" in text
