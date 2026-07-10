from django.contrib import admin, messages

from .models import CareerLink, JobDetail, JobLink, JobListingPage



class ReadOnlyTimestampsMixin:
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 50


@admin.register(CareerLink)
class CareerLinkAdmin(ReadOnlyTimestampsMixin, admin.ModelAdmin):
    list_display = ("career_page_link", "firm", "status", "last_attempt")
    list_filter = ("status",)
    search_fields = ("career_page_link", "firm__name")
    raw_id_fields = ("firm", "service_run")


@admin.register(JobListingPage)
class JobListingPageAdmin(ReadOnlyTimestampsMixin, admin.ModelAdmin):
    list_display = ("job_listing_page_link", "firm", "status", "processing_status")
    list_filter = ("status", "processing_status")
    search_fields = ("job_listing_page_link", "firm__name")
    raw_id_fields = ("firm", "career_link")


@admin.register(JobLink)
class JobLinkAdmin(ReadOnlyTimestampsMixin, admin.ModelAdmin):
    list_display = ("job_url", "firm", "status", "created_at")
    list_filter = ("status",)
    date_hierarchy = "created_at"
    list_select_related = ("firm",)
    search_fields = ("job_url", "firm__name")
    raw_id_fields = ("firm", "job_listing_page", "service_run")


@admin.register(JobDetail)
class JobDetailAdmin(ReadOnlyTimestampsMixin, admin.ModelAdmin):
    list_display = ("job_title", "firm", "practice_area", "seniority_level", "city", "status")
    list_filter = ("status", "seniority_level")
    search_fields = ("job_title", "firm__name", "practice_area", "city")
    raw_id_fields = ("firm", "job_link", "service_run")


@admin.action(description="Reset selected records to pending")
def reset_to_pending(modeladmin, request, queryset):
    updated = queryset.update(status="pending")
    modeladmin.message_user(request, f"{updated} record(s) reset to pending.", messages.SUCCESS)


JobLinkAdmin.actions = [reset_to_pending]
CareerLinkAdmin.actions = [reset_to_pending]
