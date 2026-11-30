from django.contrib import admin

from .models import Company, Contact, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "color")
    search_fields = ("name",)


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "industry", "size", "owner", "created_at")
    list_filter = ("size", "industry")
    search_fields = ("name", "website")
    filter_horizontal = ("tags",)
    raw_id_fields = ("firm", "owner")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("full_name", "company", "email", "job_title", "is_primary")
    list_filter = ("is_primary",)
    search_fields = ("first_name", "last_name", "email", "company__name")
    filter_horizontal = ("tags",)
    raw_id_fields = ("company", "owner")
    readonly_fields = ("created_at", "updated_at")
