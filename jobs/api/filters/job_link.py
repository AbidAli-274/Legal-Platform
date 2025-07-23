import django_filters
from jobs.models import JobLink


class JobLinkFilter(django_filters.FilterSet):
    """Filter for JobLink model"""
    firm_name = django_filters.CharFilter(field_name='firm__name', lookup_expr='icontains')
    firm_domain = django_filters.CharFilter(field_name='firm__domain', lookup_expr='icontains')
    job_url = django_filters.CharFilter(lookup_expr='icontains')
    job_container_hash = django_filters.CharFilter(lookup_expr='icontains')
    status = django_filters.ChoiceFilter(choices=JobLink._meta.get_field('status').choices)
    created_at_after = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    created_at_before = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')
    updated_at_after = django_filters.DateFilter(field_name='updated_at', lookup_expr='gte')
    updated_at_before = django_filters.DateFilter(field_name='updated_at', lookup_expr='lte')
    
    class Meta:
        model = JobLink
        fields = {
            'firm': ['exact'],
            'job_listing_page': ['exact'],
            'firm__name': ['exact', 'icontains'],
            'firm__domain': ['exact', 'icontains'],
            'job_url': ['exact', 'icontains'],
            'job_container_hash': ['exact', 'icontains'],
            'status': ['exact'],
            'created_at': ['exact', 'gte', 'lte'],
            'updated_at': ['exact', 'gte', 'lte'],
        } 