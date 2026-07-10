from django.contrib import admin

from .models import CookieBannerRecord, Firm, Source


@admin.register(Firm)
class FirmAdmin(admin.ModelAdmin):
    list_display = ("name", "domain", "status", "created_at")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
    list_filter = ("status",)
    search_fields = ("name", "domain")


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("url", "firm", "created_at")
    search_fields = ("url", "firm__name")
    raw_id_fields = ("firm",)


@admin.register(CookieBannerRecord)
class CookieBannerRecordAdmin(admin.ModelAdmin):
    list_display = ("firm", "instruction_type", "status", "manual_check_status", "created_at")
    list_filter = ("status", "manual_check_status")
    search_fields = ("firm__name", "instruction_type")
    raw_id_fields = ("firm",)
