from django.contrib import admin

from .models import Company, Tag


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
