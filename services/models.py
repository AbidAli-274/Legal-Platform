from django.db import models
from django.utils import timezone

from core.models import TimestampedModel


class ServiceRun(models.Model):
    """One execution of the weekly scraping pipeline."""

    class Status(models.TextChoices):
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.RUNNING, db_index=True
    )
    started_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)
    job_links_extracted = models.PositiveIntegerField(default=0)
    jobs_analyzed = models.PositiveIntegerField(default=0)
    error_count = models.PositiveIntegerField(default=0)
    error_message = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"Service run {self.pk} ({self.status})"

    @property
    def duration(self):
        """Time the run took, or ``None`` while it is still running."""
        if self.completed_at is None:
            return None
        return self.completed_at - self.started_at

    def mark_completed(self, status=Status.COMPLETED):
        """Close the run with a final status and a completion timestamp."""
        self.status = status
        self.completed_at = timezone.now()
        self.save(update_fields=["status", "completed_at"])


class PaginationRecord(TimestampedModel):
    """Tracks a paginated listing that still has to be walked."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        IN_PROGRESS = "in_progress", "In progress"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    content_type = models.CharField(max_length=50, db_index=True)
    url = models.URLField(max_length=2048)
    firm = models.ForeignKey(
        "firms.Firm",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="pagination_records",
    )
    job_listing_page = models.ForeignKey(
        "jobs.JobListingPage",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="pagination_records",
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    pages_found = models.PositiveIntegerField(default=0)
    error_message = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.content_type}: {self.url}"
