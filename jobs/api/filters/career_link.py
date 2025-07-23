import django_filters
from jobs.models import CareerLink


class CareerLinkFilter(django_filters.FilterSet):
    """Filter for CareerLink model"""
    firm_name = django_filters.CharFilter(field_name='firm__name', lookup_expr='icontains')
    firm_domain = django_filters.CharFilter(field_name='firm__domain', lookup_expr='icontains')
    career_page_link = django_filters.CharFilter(lookup_expr='icontains')
    status = django_filters.ChoiceFilter(choices=CareerLink._meta.get_field('status').choices)
    created_at_after = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    created_at_before = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')
    updated_at_after = django_filters.DateFilter(field_name='updated_at', lookup_expr='gte')
    updated_at_before = django_filters.DateFilter(field_name='updated_at', lookup_expr='lte')
    
    class Meta:
        model = CareerLink
        fields = {
            'firm': ['exact'],
            'firm__name': ['exact', 'icontains'],
            'firm__domain': ['exact', 'icontains'],
            'career_page_link': ['exact', 'icontains'],
            'status': ['exact'],
            'created_at': ['exact', 'gte', 'lte'],
            'updated_at': ['exact', 'gte', 'lte'],
        } 