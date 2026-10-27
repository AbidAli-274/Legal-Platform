from django.db import models
from django.utils import timezone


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

    def mark_completed(self, status=Status.COMPLETED):
        """Close the run with a final status and a completion timestamp."""
        self.status = status
        self.completed_at = timezone.now()
        self.save(update_fields=["status", "completed_at"])
