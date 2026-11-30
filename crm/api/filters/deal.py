import django_filters

from crm.models import Deal


class DealFilter(django_filters.FilterSet):
    min_amount = django_filters.NumberFilter(field_name="amount", lookup_expr="gte")
    max_amount = django_filters.NumberFilter(field_name="amount", lookup_expr="lte")
    close_after = django_filters.DateFilter(field_name="expected_close_date", lookup_expr="gte")
    close_before = django_filters.DateFilter(field_name="expected_close_date", lookup_expr="lte")
    is_open = django_filters.BooleanFilter(method="filter_is_open")

    class Meta:
        model = Deal
        fields = ["stage", "company", "contact", "owner", "currency"]

    def filter_is_open(self, queryset, name, value):
        closed = queryset.filter(stage__in=Deal.CLOSED_STAGES)
        return queryset.exclude(pk__in=closed) if value else closed
