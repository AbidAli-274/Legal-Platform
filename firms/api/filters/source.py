import django_filters
from firms.models import Source


class SourceFilter(django_filters.FilterSet):
    """Filter for Source model"""
    url = django_filters.CharFilter(lookup_expr='icontains')
    firm_name = django_filters.CharFilter(field_name='firm__name', lookup_expr='icontains')
    firm_domain = django_filters.CharFilter(field_name='firm__domain', lookup_expr='icontains')
    created_at_after = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    created_at_before = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')
    updated_at_after = django_filters.DateFilter(field_name='updated_at', lookup_expr='gte')
    updated_at_before = django_filters.DateFilter(field_name='updated_at', lookup_expr='lte')
    
    class Meta:
        model = Source
        fields = {
            'url': ['exact', 'icontains'],
            'firm': ['exact'],
            'firm__name': ['exact', 'icontains'],
            'firm__domain': ['exact', 'icontains'],
            'created_at': ['exact', 'gte', 'lte'],
            'updated_at': ['exact', 'gte', 'lte'],
        } 