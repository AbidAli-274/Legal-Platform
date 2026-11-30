from django.contrib import admin

from .models import Activity, Company, Contact, Deal, DealStageChange, Tag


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


class DealStageChangeInline(admin.TabularInline):
    model = DealStageChange
    extra = 0
    can_delete = False
    readonly_fields = ("from_stage", "to_stage", "changed_by", "note", "changed_at")


@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "stage", "amount", "currency", "expected_close_date", "owner")
    list_filter = ("stage", "currency")
    search_fields = ("title", "company__name")
    raw_id_fields = ("company", "contact", "owner")
    readonly_fields = ("closed_at", "created_at", "updated_at")
    date_hierarchy = "created_at"
    inlines = [DealStageChangeInline]


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ("subject", "kind", "company", "contact", "deal", "due_at", "completed_at")
    list_filter = ("kind",)
    search_fields = ("subject", "body")
    raw_id_fields = ("company", "contact", "deal", "owner")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
