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
