from django.core.management.base import BaseCommand
from django.db.models import Count

from firms.models import Firm
from jobs.models import JobDetail, JobLink


class Command(BaseCommand):
    help = "Print a summary of firms, job links and job details."

    def handle(self, *args, **options):
        self.stdout.write(f"Firms: {Firm.objects.count()}")
        for label, queryset in (("Job links", JobLink.objects), ("Job details", JobDetail.objects)):
            self.stdout.write(f"{label}: {queryset.count()}")
            rows = queryset.values("status").annotate(total=Count("id")).order_by("-total")
            for row in rows:
                self.stdout.write(f"  {row['status'] or 'unknown'}: {row['total']}")
