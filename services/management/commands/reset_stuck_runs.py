from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from services.models import ServiceRun


class Command(BaseCommand):
    help = "Mark service runs that have been 'running' for too long as failed."

    def add_arguments(self, parser):
        parser.add_argument("--hours", type=int, default=6, help="Age after which a run is stuck.")

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(hours=options["hours"])
        stuck = ServiceRun.objects.filter(status=ServiceRun.Status.RUNNING, started_at__lt=cutoff)
        count = 0
        for run in stuck:
            run.error_message = "Marked as failed: run exceeded the allowed time."
            run.save(update_fields=["error_message"])
            run.mark_completed(ServiceRun.Status.FAILED)
            count += 1
        self.stdout.write(self.style.SUCCESS(f"Marked {count} stuck run(s) as failed."))
