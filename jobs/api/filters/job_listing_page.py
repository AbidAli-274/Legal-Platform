import django_filters
from jobs.models import JobListingPage


class JobListingPageFilter(django_filters.FilterSet):
    """Filter for JobListingPage model"""
    firm_name = django_filters.CharFilter(field_name='firm__name', lookup_expr='icontains')
    firm_domain = django_filters.CharFilter(field_name='firm__domain', lookup_expr='icontains')
    job_listing_page_link = django_filters.CharFilter(lookup_expr='icontains')
    status = django_filters.ChoiceFilter(choices=JobListingPage._meta.get_field('status').choices)
    processing_status = django_filters.ChoiceFilter(choices=JobListingPage._meta.get_field('processing_status').choices)
    created_at_after = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    created_at_before = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')
    updated_at_after = django_filters.DateFilter(field_name='updated_at', lookup_expr='gte')
    updated_at_before = django_filters.DateFilter(field_name='updated_at', lookup_expr='lte')
    
    class Meta:
        model = JobListingPage
        fields = {
            'firm': ['exact'],
            'career_link': ['exact'],
            'firm__name': ['exact', 'icontains'],
            'firm__domain': ['exact', 'icontains'],
            'job_listing_page_link': ['exact', 'icontains'],
            'status': ['exact'],
            'processing_status': ['exact'],
            'created_at': ['exact', 'gte', 'lte'],
            'updated_at': ['exact', 'gte', 'lte'],
        } 