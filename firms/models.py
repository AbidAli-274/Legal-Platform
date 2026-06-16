from django.db import models


class Firm(models.Model):
    """A law firm whose website is scraped for jobs and attorneys."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    name = models.CharField(max_length=255)
    domain = models.CharField(max_length=255, unique=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_job_listing_progress(self):
        """Return ``(total, processed, completed)`` counts of this firm's job links."""
        links = self.job_links.all()
        total = links.count()
        completed = links.filter(status="completed").count()
        processed = links.filter(status__in=["completed", "failed", "skipped"]).count()
        return total, processed, completed


class Source(models.Model):
    """A page fetched for a firm, with its raw HTML."""

    firm = models.ForeignKey(Firm, on_delete=models.CASCADE, related_name="sources")
    url = models.URLField(max_length=2048)
    html = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.url
