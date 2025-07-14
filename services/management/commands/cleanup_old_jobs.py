from django.core.management.base import BaseCommand
from services.tasks import cleanup_old_jobs
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Manually trigger the cleanup of old jobs (older than 2 months)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Force cleanup even if another cleanup is in progress",
        )

    def handle(self, *args, **options):
        try:
			
            self.stdout.write("Starting cleanup of old jobs...")
            
            # Handle force option (for future use if needed)
            if options.get('force'):
                self.stdout.write("Force flag enabled - proceeding with cleanup")
            
            cleanup_old_jobs.delay()
            self.stdout.write(
                self.style.SUCCESS("Old jobs cleanup queued successfully")
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"Failed to queue old jobs cleanup: {str(e)}")
            ) 