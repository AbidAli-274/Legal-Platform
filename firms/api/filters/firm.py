import django_filters
from firms.models import Firm


class FirmFilter(django_filters.FilterSet):
    """Filter for Firm model"""
    name = django_filters.CharFilter(lookup_expr='icontains')
    domain = django_filters.CharFilter(lookup_expr='icontains')
    status = django_filters.ChoiceFilter(choices=Firm._meta.get_field('status').choices)
    created_at_after = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    created_at_before = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')
    updated_at_after = django_filters.DateFilter(field_name='updated_at', lookup_expr='gte')
    updated_at_before = django_filters.DateFilter(field_name='updated_at', lookup_expr='lte')
    
    class Meta:
        model = Firm
        fields = {
            'name': ['exact', 'icontains'],
            'domain': ['exact', 'icontains'],
            'status': ['exact'],
            'created_at': ['exact', 'gte', 'lte'],
            'updated_at': ['exact', 'gte', 'lte'],
        } 