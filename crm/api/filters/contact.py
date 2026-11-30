import django_filters

from crm.models import Contact


class ContactFilter(django_filters.FilterSet):
    email = django_filters.CharFilter(lookup_expr="icontains")
    company_name = django_filters.CharFilter(field_name="company__name", lookup_expr="icontains")
    tag = django_filters.CharFilter(field_name="tags__name", lookup_expr="iexact")

    class Meta:
        model = Contact
        fields = ["company", "is_primary", "owner"]
