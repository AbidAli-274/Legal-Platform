from django.db import models
from django.utils import timezone


class ProcessingStatus(models.TextChoices):
    """Lifecycle shared by every record the scrapers work through."""

    PENDING = "pending", "Pending"
    IN_PROGRESS = "in_progress", "In progress"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"
    SKIPPED = "skipped", "Skipped"


class CareerLink(models.Model):
    """A firm's careers page."""

    firm = models.ForeignKey(
        "firms.Firm", on_delete=models.CASCADE, related_name="career_links"
    )
    career_page_link = models.URLField(max_length=2048)
    status = models.CharField(
        max_length=20,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.PENDING,
        db_index=True,
    )
    error_message = models.TextField(null=True, blank=True)
    last_attempt = models.DateTimeField(null=True, blank=True)
    service_run = models.ForeignKey(
        "services.ServiceRun",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="career_links",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.career_page_link


class JobListingPage(models.Model):
    """A page that lists a firm's open positions."""

    class Status(models.TextChoices):
        JOB_LISTED = "job-listed", "Job listed"
        VISITED = "visited", "Visited"
        ERROR = "error", "Error"

    firm = models.ForeignKey(
        "firms.Firm", on_delete=models.CASCADE, related_name="job_listing_pages"
    )
    career_link = models.ForeignKey(
        CareerLink,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="job_listing_pages",
    )
    job_listing_page_link = models.URLField(max_length=2048)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.JOB_LISTED, db_index=True
    )
    processing_status = models.CharField(
        max_length=20,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.PENDING,
        db_index=True,
    )
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.job_listing_page_link

    def update_processing_status(self, status, error_message=None):
        """Persist a new processing status, clearing any previous error."""
        self.processing_status = status
        self.error_message = error_message
        self.save(update_fields=["processing_status", "error_message", "updated_at"])


class JobLink(models.Model):
    """A link to a single job posting found on a listing page."""

    firm = models.ForeignKey(
        "firms.Firm", on_delete=models.CASCADE, related_name="job_links"
    )
    job_listing_page = models.ForeignKey(
        JobListingPage,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="job_links",
    )
    job_url = models.URLField(max_length=2048)
    job_container = models.TextField(null=True, blank=True)
    job_container_hash = models.CharField(max_length=64, blank=True, default="", db_index=True)
    status = models.CharField(
        max_length=20,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.PENDING,
        db_index=True,
    )
    service_run = models.ForeignKey(
        "services.ServiceRun",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="job_links",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.job_url


class JobDetail(models.Model):
    """The analysed content of a single job posting."""

    firm = models.ForeignKey(
        "firms.Firm", on_delete=models.CASCADE, related_name="job_details"
    )
    job_link = models.ForeignKey(
        JobLink,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="job_details",
    )
    job_title = models.CharField(max_length=500, null=True, blank=True)
    seniority_level = models.CharField(max_length=200, null=True, blank=True)
    practice_area = models.CharField(max_length=200, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    detail = models.TextField(null=True, blank=True)
    job_description = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=50, null=True, blank=True, db_index=True)
    message = models.TextField(null=True, blank=True)
    service_run = models.ForeignKey(
        "services.ServiceRun",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="job_details",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.job_title or f"Job detail {self.pk}"
