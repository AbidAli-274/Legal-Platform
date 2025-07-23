from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import logging

from jobs.models import JobListingPage
from jobs.api.serializers import JobListingPageSerializer, JobListingPageListSerializer
from jobs.api.filters import JobListingPageFilter

logger = logging.getLogger(__name__)


class JobListingPagePagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class JobListingPageViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = JobListingPageListSerializer
    filterset_class = JobListingPageFilter
    pagination_class = JobListingPagePagination

    def get_queryset(self):
        queryset = JobListingPage.objects.select_related('firm', 'career_link').all().order_by("-created_at")
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return JobListingPageSerializer
        return JobListingPageListSerializer

    def filter_queryset(self, queryset):
        logger.info(f"JobListingPageViewSet.filter_queryset called with {queryset.count()} records")
        logger.info(f"Request query params: {self.request.query_params}")

        if hasattr(self, "filterset_class") and self.filterset_class:
            filterset = self.filterset_class(
                self.request.query_params, queryset=queryset, request=self.request
            )
            filtered_queryset = filterset.qs
        else:
            filtered_queryset = super().filter_queryset(queryset)

        logger.info(f"After filtering: {filtered_queryset.count()} records")
        return filtered_queryset

    @swagger_auto_schema(
        operation_description="List all job listing pages with optional filtering and pagination. Returns job listing pages with their associated firm and career link information.",
        manual_parameters=[
            openapi.Parameter(
                "page",
                openapi.IN_QUERY,
                description="Page number for pagination",
                type=openapi.TYPE_INTEGER,
                default=1,
            ),
            openapi.Parameter(
                "page_size",
                openapi.IN_QUERY,
                description="Number of items per page (default: 20, max: 100)",
                type=openapi.TYPE_INTEGER,
                default=20,
            ),
            openapi.Parameter(
                "firm_name",
                openapi.IN_QUERY,
                description="Filter by firm name (case-insensitive)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "firm_domain",
                openapi.IN_QUERY,
                description="Filter by firm domain (case-insensitive)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "firm",
                openapi.IN_QUERY,
                description="Filter by firm ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                "career_link",
                openapi.IN_QUERY,
                description="Filter by career link ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                "job_listing_page_link",
                openapi.IN_QUERY,
                description="Filter by job listing page link (case-insensitive)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "status",
                openapi.IN_QUERY,
                description="Filter by status: job-listed, visited, error",
                type=openapi.TYPE_STRING,
                enum=["job-listed", "visited", "error"],
            ),
            openapi.Parameter(
                "processing_status",
                openapi.IN_QUERY,
                description="Filter by processing status: pending, in_progress, completed, failed, skipped",
                type=openapi.TYPE_STRING,
                enum=["pending", "in_progress", "completed", "failed", "skipped"],
            ),
            openapi.Parameter(
                "created_at_after",
                openapi.IN_QUERY,
                description="Filter by creation date after (YYYY-MM-DD)",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATE,
            ),
            openapi.Parameter(
                "created_at_before",
                openapi.IN_QUERY,
                description="Filter by creation date before (YYYY-MM-DD)",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATE,
            ),
        ],
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "count": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of job listing pages",
                        ),
                        "next": openapi.Schema(
                            type=openapi.TYPE_STRING, description="URL for next page"
                        ),
                        "previous": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="URL for previous page",
                        ),
                        "results": openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "id": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Job listing page ID",
                                    ),
                                    "firm_name": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm name",
                                    ),
                                    "firm_domain": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm domain",
                                    ),
                                    "job_listing_page_link": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Job listing page link",
                                    ),
                                    "status": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Status",
                                    ),
                                    "processing_status": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Processing status",
                                    ),
                                    "created_at": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        format=openapi.FORMAT_DATETIME,
                                        description="Creation date",
                                    ),
                                    "updated_at": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        format=openapi.FORMAT_DATETIME,
                                        description="Last update date",
                                    ),
                                },
                            ),
                        ),
                    },
                ),
            )
        },
        tags=["Job Listing Page"]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Retrieve detailed information about a specific job listing page including all fields",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job listing page ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "id": openapi.Schema(
                                    type=openapi.TYPE_INTEGER, description="Firm ID"
                                ),
                                "name": openapi.Schema(
                                    type=openapi.TYPE_STRING, description="Firm name"
                                ),
                                "domain": openapi.Schema(
                                    type=openapi.TYPE_STRING, description="Firm domain"
                                ),
                            },
                        ),
                        "career_link": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "id": openapi.Schema(
                                    type=openapi.TYPE_INTEGER, description="Career link ID"
                                ),
                                "career_page_link": openapi.Schema(
                                    type=openapi.TYPE_STRING, description="Career page link"
                                ),
                                "status": openapi.Schema(
                                    type=openapi.TYPE_STRING, description="Career link status"
                                ),
                            },
                        ),
                        "firm_name": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Firm name"
                        ),
                        "firm_domain": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Firm domain"
                        ),
                        "job_listing_page_link": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job listing page link"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Status"
                        ),
                        "processing_status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
                        ),
                        "error_message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Error message if failed"
                        ),
                        "last_attempt": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            format=openapi.FORMAT_DATETIME,
                            description="Last attempt date",
                        ),
                        "service_run": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Service run ID"
                        ),
                        "created_at": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            format=openapi.FORMAT_DATETIME,
                            description="Creation date",
                        ),
                        "updated_at": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            format=openapi.FORMAT_DATETIME,
                            description="Last update date",
                        ),
                    },
                ),
            ),
            404: openapi.Response(description="Job listing page not found"),
        },
        tags=["Job Listing Page"]
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Get statistics about job listing pages including counts by status and firm",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "total_job_listing_pages": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of job listing pages",
                        ),
                        "firms_with_job_listings": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Number of firms with job listing pages",
                        ),
                        "status_counts": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of job listing pages by status",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "processing_status_counts": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of job listing pages by processing status",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "job_listings_by_firm": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of job listing pages by firm name",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "pages_with_errors": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Job listing pages with error messages",
                        ),
                    },
                ),
            )
        },
        tags=["Job Listing Page"]
    )
    @action(detail=False, methods=["get"])
    def statistics(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        
        status_counts = {}
        processing_status_counts = {}
        job_listings_by_firm = {}
        pages_with_errors = 0
        
        for job_listing_page in queryset:
            # Count by status
            status = job_listing_page.status or "unknown"
            status_counts[status] = status_counts.get(status, 0) + 1
            
            # Count by processing status
            processing_status = job_listing_page.processing_status or "unknown"
            processing_status_counts[processing_status] = processing_status_counts.get(processing_status, 0) + 1
            
            # Count by firm
            firm_name = job_listing_page.firm.name if job_listing_page.firm else "Unknown Firm"
            job_listings_by_firm[firm_name] = job_listings_by_firm.get(firm_name, 0) + 1
            
            # Count pages with errors
            if job_listing_page.error_message:
                pages_with_errors += 1
        
        return Response({
            "total_job_listing_pages": queryset.count(),
            "firms_with_job_listings": queryset.values('firm').distinct().count(),
            "status_counts": status_counts,
            "processing_status_counts": processing_status_counts,
            "job_listings_by_firm": job_listings_by_firm,
            "pages_with_errors": pages_with_errors,
        }) 