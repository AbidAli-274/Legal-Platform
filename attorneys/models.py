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


class AttorneyContainer(models.Model):
    """The HTML card for one attorney, plus what was extracted from it."""

    firm = models.ForeignKey(
        "firms.Firm", on_delete=models.CASCADE, related_name="attorney_containers"
    )
    attorney_page = models.ForeignKey(
        AttorneyPage,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="containers",
    )
    html_snippet = models.TextField()
    html_snippet_hash = models.CharField(max_length=64, blank=True, default="", db_index=True)
    status = models.CharField(max_length=20, default="pending", db_index=True)
    extracted_name = models.CharField(max_length=255, null=True, blank=True)
    profile_url = models.URLField(null=True, blank=True)
    profile_page_html = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.extracted_name or f"Attorney container {self.pk}"
