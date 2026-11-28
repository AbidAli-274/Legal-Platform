from django.db import models


class AttorneyPage(models.Model):
    """The page on a firm's site that lists its attorneys."""

    firm = models.ForeignKey(
        "firms.Firm", on_delete=models.CASCADE, related_name="attorney_pages"
    )
    attorney_page = models.URLField(max_length=2048)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.attorney_page
