from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import logging

from jobs.models import JobLink
from jobs.api.serializers import JobLinkSerializer, JobLinkListSerializer
from jobs.api.filters import JobLinkFilter

logger = logging.getLogger(__name__)


class JobLinkPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class JobLinkViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = JobLinkListSerializer
    filterset_class = JobLinkFilter
    pagination_class = JobLinkPagination

    def get_queryset(self):
        queryset = JobLink.objects.select_related('firm', 'job_listing_page').all().order_by("-created_at")
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return JobLinkSerializer
        return JobLinkListSerializer

    def filter_queryset(self, queryset):
        logger.info(f"JobLinkViewSet.filter_queryset called with {queryset.count()} records")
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
        operation_description="List all job links with optional filtering and pagination. Returns job links with their associated firm and job listing page information.",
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
                "job_listing_page",
                openapi.IN_QUERY,
                description="Filter by job listing page ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                "job_url",
                openapi.IN_QUERY,
                description="Filter by job URL (case-insensitive)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "job_container_hash",
                openapi.IN_QUERY,
                description="Filter by job container hash (case-insensitive)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "status",
                openapi.IN_QUERY,
                description="Filter by status: pending, in_progress, completed, failed, skipped",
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
                            description="Total number of job links",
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
                                        description="Job link ID",
                                    ),
                                    "firm_name": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm name",
                                    ),
                                    "firm_domain": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm domain",
                                    ),
                                    "job_url": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Job URL",
                                    ),
                                    "status": openapi.Schema(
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
        tags=["Job Link"]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Retrieve detailed information about a specific job link including all fields",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job link ID"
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
                        "job_listing_page": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "id": openapi.Schema(
                                    type=openapi.TYPE_INTEGER, description="Job listing page ID"
                                ),
                                "job_listing_page_link": openapi.Schema(
                                    type=openapi.TYPE_STRING, description="Job listing page link"
                                ),
                                "status": openapi.Schema(
                                    type=openapi.TYPE_STRING, description="Job listing page status"
                                ),
                            },
                        ),
                        "firm_name": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Firm name"
                        ),
                        "firm_domain": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Firm domain"
                        ),
                        "job_url": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job URL"
                        ),
                        "job_container": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job container content"
                        ),
                        "job_container_hash": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job container hash"
                        ),
                        "status": openapi.Schema(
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
            404: openapi.Response(description="Job link not found"),
        },
        tags=["Job Link"]
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Get statistics about job links including counts by status and firm",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "total_job_links": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of job links",
                        ),
                        "firms_with_job_links": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Number of firms with job links",
                        ),
                        "status_counts": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of job links by status",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "job_links_by_firm": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of job links by firm name",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "links_with_containers": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Job links with container content",
                        ),
                        "links_with_errors": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Job links with error messages",
                        ),
                    },
                ),
            )
        },
        tags=["Job Link"]
    )
    @action(detail=False, methods=["get"])
    def statistics(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        
        status_counts = {}
        job_links_by_firm = {}
        links_with_containers = 0
        links_with_errors = 0
        
        for job_link in queryset:
            # Count by status
            status = job_link.status or "unknown"
            status_counts[status] = status_counts.get(status, 0) + 1
            
            # Count by firm
            firm_name = job_link.firm.name if job_link.firm else "Unknown Firm"
            job_links_by_firm[firm_name] = job_links_by_firm.get(firm_name, 0) + 1
            
            # Count links with containers
            if job_link.job_container:
                links_with_containers += 1
            
            # Count links with errors
            if job_link.error_message:
                links_with_errors += 1
        
        return Response({
            "total_job_links": queryset.count(),
            "firms_with_job_links": queryset.values('firm').distinct().count(),
            "status_counts": status_counts,
            "job_links_by_firm": job_links_by_firm,
            "links_with_containers": links_with_containers,
            "links_with_errors": links_with_errors,
        }) 