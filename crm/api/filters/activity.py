import django_filters
from django.utils import timezone

from crm.models import Activity


class ActivityFilter(django_filters.FilterSet):
    completed = django_filters.BooleanFilter(method="filter_completed")
    overdue = django_filters.BooleanFilter(method="filter_overdue")

    class Meta:
        model = Activity
        fields = ["kind", "company", "contact", "deal", "owner"]

    def filter_completed(self, queryset, name, value):
        return queryset.filter(completed_at__isnull=not value)

    def filter_overdue(self, queryset, name, value):
        overdue = queryset.filter(completed_at__isnull=True, due_at__lt=timezone.now())
        return overdue if value else queryset.exclude(pk__in=overdue)
