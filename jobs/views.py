from django.shortcuts import render
from .models import JobDetail
from .serializers import JobDetailSerializer, JobDetailListSerializer
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django_filters import rest_framework as filters
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import logging

logger = logging.getLogger(__name__)


# API Views
class JobDetailFilter(filters.FilterSet):
    """Filter for JobDetail model"""
    firm_name = filters.CharFilter(field_name='firm__name', lookup_expr='icontains')
    practice_area = filters.CharFilter(lookup_expr='icontains')
    seniority_level = filters.CharFilter(lookup_expr='icontains')
    city = filters.CharFilter(lookup_expr='icontains')
    status = filters.CharFilter(lookup_expr='icontains')
    created_at = filters.DateFromToRangeFilter()
    
    class Meta:
        model = JobDetail
        fields = {
            'firm_name': ['exact', 'icontains'],
            'practice_area': ['exact', 'icontains'],
            'seniority_level': ['exact', 'icontains'],
            'city': ['exact', 'icontains'],
            'status': ['exact', 'icontains'],
        }
    
    def filter_queryset(self, queryset):
        """Custom filter to handle status filtering based on include_all_statuses parameter"""
        # Get the include_all_statuses parameter
        include_all_statuses = self.request.query_params.get('include_all_statuses', 'false').lower() == 'true'
        
        # If not including all statuses, filter for successful jobs only
        if not include_all_statuses:
            queryset = queryset.filter(status__in=['Success', 'success'])
        
        # Apply other filters
        return super().filter_queryset(queryset)


class JobDetailViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API viewset for JobDetail model.
    Provides list and retrieve operations with filtering and pagination.
    By default, only returns job details with successful status.
    """
    serializer_class = JobDetailListSerializer
    filterset_class = JobDetailFilter
    pagination_class = PageNumberPagination
    
    def get_queryset(self):
        """Return filtered queryset - by default only completed jobs"""
        queryset = JobDetail.objects.select_related('firm', 'job_link').all()
        
        # By default, only show successful job details
        # Allow showing all statuses if explicitly requested
        include_all_statuses = self.request.query_params.get('include_all_statuses', 'false').lower() == 'true'
        
        if not include_all_statuses:
            # Only return job details with successful status
            queryset = queryset.filter(status__in=['Success', 'success'])
        
        # Order by most recent first
        queryset = queryset.order_by('-created_at')
        
        return queryset
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'retrieve':
            return JobDetailSerializer
        return JobDetailListSerializer
    
    @swagger_auto_schema(
        operation_description="List all job details with optional filtering and pagination. By default, only returns job details with successful status. Use 'include_all_statuses=true' to get all job details regardless of status.",
        manual_parameters=[
            openapi.Parameter(
                'include_all_statuses',
                openapi.IN_QUERY,
                description="Include all job details regardless of status (default: false)",
                type=openapi.TYPE_BOOLEAN,
                default=False
            ),
            openapi.Parameter(
                'page',
                openapi.IN_QUERY,
                description="Page number for pagination",
                type=openapi.TYPE_INTEGER,
                default=1
            ),
            openapi.Parameter(
                'page_size',
                openapi.IN_QUERY,
                description="Number of items per page (max 100)",
                type=openapi.TYPE_INTEGER,
                default=20
            ),
            openapi.Parameter(
                'firm_name',
                openapi.IN_QUERY,
                description="Filter by firm name (case-insensitive)",
                type=openapi.TYPE_STRING
            ),
            openapi.Parameter(
                'practice_area',
                openapi.IN_QUERY,
                description="Filter by practice area (case-insensitive)",
                type=openapi.TYPE_STRING
            ),
            openapi.Parameter(
                'seniority_level',
                openapi.IN_QUERY,
                description="Filter by seniority level (case-insensitive)",
                type=openapi.TYPE_STRING
            ),
            openapi.Parameter(
                'city',
                openapi.IN_QUERY,
                description="Filter by city (case-insensitive)",
                type=openapi.TYPE_STRING
            ),
            openapi.Parameter(
                'status',
                openapi.IN_QUERY,
                description="Filter by status (case-insensitive). Only works when include_all_statuses=true",
                type=openapi.TYPE_STRING
            ),
            openapi.Parameter(
                'created_at_after',
                openapi.IN_QUERY,
                description="Filter by creation date after (YYYY-MM-DD)",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATE
            ),
            openapi.Parameter(
                'created_at_before',
                openapi.IN_QUERY,
                description="Filter by creation date before (YYYY-MM-DD)",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATE
            ),
        ],
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'count': openapi.Schema(type=openapi.TYPE_INTEGER, description="Total number of jobs"),
                        'next': openapi.Schema(type=openapi.TYPE_STRING, description="URL for next page"),
                        'previous': openapi.Schema(type=openapi.TYPE_STRING, description="URL for previous page"),
                        'results': openapi.Schema(type=openapi.TYPE_ARRAY, items=JobDetailListSerializer)
                    }
                )
            )
        }
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @swagger_auto_schema(
        operation_description="Retrieve detailed information about a specific job detail",
        responses={
            200: JobDetailSerializer,
            404: openapi.Response(description="Job detail not found")
        }
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @swagger_auto_schema(
        operation_description="Get job details grouped by firm. By default, only returns job details with successful status.",
        manual_parameters=[
            openapi.Parameter(
                'firm_id',
                openapi.IN_QUERY,
                description="Filter by specific firm ID (optional)",
                type=openapi.TYPE_INTEGER,
                required=False
            ),
            openapi.Parameter(
                'include_all_statuses',
                openapi.IN_QUERY,
                description="Include all job details regardless of status (default: false)",
                type=openapi.TYPE_BOOLEAN,
                default=False
            ),
        ],
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'firms': openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    'firm_name': openapi.Schema(type=openapi.TYPE_STRING),
                                    'firm_website': openapi.Schema(type=openapi.TYPE_STRING),
                                    'job_count': openapi.Schema(type=openapi.TYPE_INTEGER),
                                    'jobs': openapi.Schema(type=openapi.TYPE_ARRAY, items=JobDetailListSerializer)
                                }
                            )
                        ),
                        'total_firms': openapi.Schema(type=openapi.TYPE_INTEGER),
                        'total_jobs': openapi.Schema(type=openapi.TYPE_INTEGER)
                    }
                )
            )
        }
    )
    @action(detail=False, methods=['get'])
    def by_firm(self, request):
        """Get job details grouped by firm"""
        firm_id = request.query_params.get('firm_id')
        include_all_statuses = request.query_params.get('include_all_statuses', 'false').lower() == 'true'
        
        queryset = self.get_queryset()
        
        if firm_id:
            queryset = queryset.filter(firm_id=firm_id)
        
        # Group by firm
        firms = {}
        for job_detail in queryset:
            firm_name = job_detail.firm.name if job_detail.firm else "Unknown Firm"
            if firm_name not in firms:
                firms[firm_name] = {
                    'firm_name': firm_name,
                    'firm_website': job_detail.firm.website if job_detail.firm else None,
                    'job_count': 0,
                    'jobs': []
                }
            
            firms[firm_name]['job_count'] += 1
            firms[firm_name]['jobs'].append(JobDetailListSerializer(job_detail).data)
        
        return Response({
            'firms': list(firms.values()),
            'total_firms': len(firms),
            'total_jobs': sum(firm['job_count'] for firm in firms.values())
        })
    
    @swagger_auto_schema(
        operation_description="Get statistics about job details including counts by practice area, seniority level, city, and status. By default, only includes job details with successful status.",
        manual_parameters=[
            openapi.Parameter(
                'include_all_statuses',
                openapi.IN_QUERY,
                description="Include all job details regardless of status (default: false)",
                type=openapi.TYPE_BOOLEAN,
                default=False
            ),
        ],
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'total_jobs': openapi.Schema(type=openapi.TYPE_INTEGER, description="Total number of jobs"),
                        'total_firms': openapi.Schema(type=openapi.TYPE_INTEGER, description="Total number of firms"),
                        'practice_areas': openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of jobs by practice area",
                            additional_properties=openapi.Schema(type=openapi.TYPE_INTEGER)
                        ),
                        'seniority_levels': openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of jobs by seniority level",
                            additional_properties=openapi.Schema(type=openapi.TYPE_INTEGER)
                        ),
                        'cities': openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of jobs by city",
                            additional_properties=openapi.Schema(type=openapi.TYPE_INTEGER)
                        ),
                        'statuses': openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of jobs by status",
                            additional_properties=openapi.Schema(type=openapi.TYPE_INTEGER)
                        )
                    }
                )
            )
        }
    )
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get statistics about job details"""
        queryset = self.get_queryset()
        
        # Count by practice area
        practice_areas = {}
        seniority_levels = {}
        cities = {}
        statuses = {}
        
        for job_detail in queryset:
            # Practice area stats
            if job_detail.practice_area:
                practice_areas[job_detail.practice_area] = practice_areas.get(job_detail.practice_area, 0) + 1
            
            # Seniority level stats
            if job_detail.seniority_level:
                seniority_levels[job_detail.seniority_level] = seniority_levels.get(job_detail.seniority_level, 0) + 1
            
            # City stats
            if job_detail.city:
                cities[job_detail.city] = cities.get(job_detail.city, 0) + 1
            
            # Status stats
            if job_detail.status:
                statuses[job_detail.status] = statuses.get(job_detail.status, 0) + 1
        
        return Response({
            'total_jobs': queryset.count(),
            'total_firms': queryset.values('firm').distinct().count(),
            'practice_areas': practice_areas,
            'seniority_levels': seniority_levels,
            'cities': cities,
            'statuses': statuses
        })
