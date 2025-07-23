import django_filters
from firms.models import CookieBannerRecord


class CookieBannerRecordFilter(django_filters.FilterSet):
    """Filter for CookieBannerRecord model"""
    firm_name = django_filters.CharFilter(field_name='firm__name', lookup_expr='icontains')
    firm_domain = django_filters.CharFilter(field_name='firm__domain', lookup_expr='icontains')
    instruction_type = django_filters.CharFilter(lookup_expr='icontains')
    created_at_after = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    created_at_before = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')
    updated_at_after = django_filters.DateFilter(field_name='updated_at', lookup_expr='gte')
    updated_at_before = django_filters.DateFilter(field_name='updated_at', lookup_expr='lte')
    
    class Meta:
        model = CookieBannerRecord
        fields = {
            'firm': ['exact'],
            'firm__name': ['exact', 'icontains'],
            'firm__domain': ['exact', 'icontains'],
            'instruction_type': ['exact', 'icontains'],
            'status': ['exact'],
            'manual_check_status': ['exact'],
            'created_by': ['exact', 'icontains'],
            'created_at': ['exact', 'gte', 'lte'],
            'updated_at': ['exact', 'gte', 'lte'],
        } 