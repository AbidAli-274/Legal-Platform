from django.db import models
from django.db.models import Count, Q

from core.models import TimestampedModel
from core.utils import normalize_domain


class Firm(TimestampedModel):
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

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.domain = normalize_domain(self.domain) or self.domain
        super().save(*args, **kwargs)

    @property
    def website_url(self):
        """The firm's site as a URL a browser can open."""
        return f"https://{self.domain}"

    def get_job_listing_progress(self):
        """Return ``(total, processed, completed)`` counts of this firm's job links."""
        counts = self.job_links.aggregate(
            total=Count("id"),
            completed=Count("id", filter=Q(status="completed")),
            processed=Count("id", filter=Q(status__in=["completed", "failed", "skipped"])),
        )
        return counts["total"], counts["processed"], counts["completed"]


class Source(TimestampedModel):
    """A page fetched for a firm, with its raw HTML."""

    firm = models.ForeignKey(Firm, on_delete=models.CASCADE, related_name="sources")
    url = models.URLField(max_length=2048)
    html = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.url


class CookieBannerRecord(TimestampedModel):
    """How the cookie banner on a firm's site was detected and dismissed."""

    class Status(models.TextChoices):
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    class ManualCheckStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        FLAGGED = "flagged", "Flagged"
        CLEARED = "cleared", "Cleared"

    firm = models.ForeignKey(
        Firm, on_delete=models.CASCADE, related_name="cookie_banner_records"
    )
    instruction_type = models.CharField(max_length=100, blank=True, default="")
    instruction_text = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUCCESS)
    error_message = models.TextField(null=True, blank=True)
    detected_html = models.TextField(null=True, blank=True)
    cookie_after_banner_click = models.TextField(null=True, blank=True)
    manual_check_status = models.CharField(
        max_length=20,
        choices=ManualCheckStatus.choices,
        default=ManualCheckStatus.PENDING,
        db_index=True,
    )
    created_by = models.CharField(max_length=100, blank=True, default="system")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.firm_id}: {self.instruction_type or 'cookie banner'}"
