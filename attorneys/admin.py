from django.contrib import admin

from .models import AttorneyContainer, AttorneyPage


@admin.register(AttorneyPage)
class AttorneyPageAdmin(admin.ModelAdmin):
    list_display = ("attorney_page", "firm", "created_at")
    search_fields = ("attorney_page", "firm__name")
    raw_id_fields = ("firm",)


@admin.register(AttorneyContainer)
class AttorneyContainerAdmin(admin.ModelAdmin):
    list_display = ("extracted_name", "firm", "status", "profile_url")
    list_filter = ("status",)
    search_fields = ("extracted_name", "firm__name", "profile_url")
    raw_id_fields = ("firm", "attorney_page")
