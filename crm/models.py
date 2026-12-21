from django.conf import settings
from django.db import models

from core.models import TimestampedModel


class Tag(TimestampedModel):
    """A free-form label that can be attached to companies and contacts."""

    name = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=7, default="#6b7280", help_text="Hex colour, e.g. #3b82f6")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Company(TimestampedModel):
    """An organisation the team is talking to, optionally linked to a scraped firm."""

    class Size(models.TextChoices):
        SMALL = "small", "1-50"
        MEDIUM = "medium", "51-500"
        LARGE = "large", "501+"

    name = models.CharField(max_length=255)
    firm = models.OneToOneField(
        "firms.Firm",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="company",
    )
    website = models.URLField(blank=True, default="")
    industry = models.CharField(max_length=100, blank=True, default="")
    size = models.CharField(max_length=10, choices=Size.choices, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    tags = models.ManyToManyField(Tag, blank=True, related_name="companies")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="owned_companies",
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "companies"

    def __str__(self):
        return self.name


class Contact(TimestampedModel):
    """A person at a company."""

    company = models.ForeignKey(
        Company, null=True, blank=True, on_delete=models.SET_NULL, related_name="contacts"
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=40, blank=True, default="")
    job_title = models.CharField(max_length=150, blank=True, default="")
    is_primary = models.BooleanField(default=False)
    tags = models.ManyToManyField(Tag, blank=True, related_name="contacts")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="owned_contacts",
    )

    class Meta:
        ordering = ["last_name", "first_name"]

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self):
        return self.full_name
