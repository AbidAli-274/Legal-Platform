from django.contrib import admin

from .models import PaginationRecord, ServiceRun


@admin.register(ServiceRun)
class ServiceRunAdmin(admin.ModelAdmin):
    list_display = ("id", "status", "started_at", "completed_at", "error_count")
    list_filter = ("status",)
    readonly_fields = ("started_at", "completed_at")
    date_hierarchy = "started_at"


@admin.register(PaginationRecord)
class PaginationRecordAdmin(admin.ModelAdmin):
    list_display = ("content_type", "url", "status", "pages_found")
    list_filter = ("content_type", "status")
    search_fields = ("url",)
    raw_id_fields = ("firm", "job_listing_page")
