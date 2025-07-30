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
from services.decorators import IsAdminUser

logger = logging.getLogger(__name__)


class JobListingPagePagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class JobListingPageViewSet(viewsets.ModelViewSet):
    serializer_class = JobListingPageListSerializer
    filterset_class = JobListingPageFilter
    pagination_class = JobListingPagePagination
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = (
            JobListingPage.objects.select_related("firm", "career_link")
            .all()
            .order_by("-created_at")
        )
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return JobListingPageSerializer
        return JobListingPageListSerializer

    def filter_queryset(self, queryset):
        logger.info(
            f"JobListingPageViewSet.filter_queryset called with {queryset.count()} records"
        )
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
        tags=["Job Listing Page"],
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
                                    type=openapi.TYPE_INTEGER,
                                    description="Career link ID",
                                ),
                                "career_page_link": openapi.Schema(
                                    type=openapi.TYPE_STRING,
                                    description="Career page link",
                                ),
                                "status": openapi.Schema(
                                    type=openapi.TYPE_STRING,
                                    description="Career link status",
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
                            type=openapi.TYPE_STRING,
                            description="Job listing page link",
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Status"
                        ),
                        "processing_status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
                        ),
                        "error_message": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="Error message if failed",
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
        tags=["Job Listing Page"],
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
        tags=["Job Listing Page"],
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
            processing_status_counts[processing_status] = (
                processing_status_counts.get(processing_status, 0) + 1
            )

            # Count by firm
            firm_name = (
                job_listing_page.firm.name if job_listing_page.firm else "Unknown Firm"
            )
            job_listings_by_firm[firm_name] = job_listings_by_firm.get(firm_name, 0) + 1

            # Count pages with errors
            if job_listing_page.error_message:
                pages_with_errors += 1

        return Response(
            {
                "total_job_listing_pages": queryset.count(),
                "firms_with_job_listings": queryset.values("firm").distinct().count(),
                "status_counts": status_counts,
                "processing_status_counts": processing_status_counts,
                "job_listings_by_firm": job_listings_by_firm,
                "pages_with_errors": pages_with_errors,
            }
        )

    @swagger_auto_schema(
        operation_description="Get job listing pages for a specific firm by firm ID",
        manual_parameters=[
            openapi.Parameter(
                "firm_id",
                openapi.IN_QUERY,
                description="Firm ID to filter job listing pages",
                type=openapi.TYPE_INTEGER,
                required=True,
            ),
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
                        "job_listing_pages_count": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of job listing pages for this firm",
                        ),
                        "job_listing_pages": openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "id": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Job listing page ID",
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
                                    "error_message": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Error message if failed",
                                    ),
                                    "last_attempt": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        format=openapi.FORMAT_DATETIME,
                                        description="Last attempt date",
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
                        "pagination": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "count": openapi.Schema(
                                    type=openapi.TYPE_INTEGER,
                                    description="Total number of job listing pages",
                                ),
                                "next": openapi.Schema(
                                    type=openapi.TYPE_STRING,
                                    description="URL for next page",
                                ),
                                "previous": openapi.Schema(
                                    type=openapi.TYPE_STRING,
                                    description="URL for previous page",
                                ),
                            },
                        ),
                    },
                ),
            ),
            400: openapi.Response(description="Invalid firm_id parameter"),
            404: openapi.Response(description="Firm not found"),
        },
        tags=["Job Listing Page"],
    )
    @action(detail=False, methods=["get"])
    def by_firm(self, request):
        """Get job listing pages for a specific firm by firm ID"""
        firm_id = request.query_params.get("firm_id")

        if not firm_id:
            return Response({"error": "firm_id parameter is required"}, status=400)

        try:
            firm_id = int(firm_id)
        except ValueError:
            return Response({"error": "firm_id must be a valid integer"}, status=400)

        # Check if firm exists
        from firms.models import Firm

        try:
            firm = Firm.objects.get(id=firm_id)
        except Firm.DoesNotExist:
            return Response({"error": f"Firm with ID {firm_id} not found"}, status=404)

        # Get job listing pages for this firm
        queryset = self.get_queryset().filter(firm_id=firm_id)

        # Apply additional filters
        status = request.query_params.get("status")
        if status:
            queryset = queryset.filter(status=status)

        processing_status = request.query_params.get("processing_status")
        if processing_status:
            queryset = queryset.filter(processing_status=processing_status)

        created_at_after = request.query_params.get("created_at_after")
        if created_at_after:
            queryset = queryset.filter(created_at__gte=created_at_after)

        created_at_before = request.query_params.get("created_at_before")
        if created_at_before:
            queryset = queryset.filter(created_at__lte=created_at_before)

        # Paginate results
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return Response(
                {
                    "firm": {
                        "id": firm.id,
                        "name": firm.name,
                        "domain": firm.domain,
                    },
                    "job_listing_pages_count": queryset.count(),
                    "job_listing_pages": serializer.data,
                    "pagination": {
                        "count": paginator.page.paginator.count,
                        "next": paginator.get_next_link(),
                        "previous": paginator.get_previous_link(),
                    },
                }
            )

        serializer = self.get_serializer(queryset, many=True)
        return Response(
            {
                "firm": {
                    "id": firm.id,
                    "name": firm.name,
                    "domain": firm.domain,
                },
                "job_listing_pages_count": queryset.count(),
                "job_listing_pages": serializer.data,
                "pagination": None,
            }
        )

    @swagger_auto_schema(
        operation_description="Create a new job listing page",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["firm", "job_listing_page_link"],
            properties={
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID (required)",
                ),
                "career_link": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Career link ID",
                ),
                "job_listing_page_link": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_URI,
                    description="Job listing page URL (required)",
                ),
                "status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Status",
                    enum=["job-listed", "visited", "error"],
                    default="visited",
                ),
                "processing_status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Processing status",
                    enum=["pending", "in_progress", "completed", "failed", "skipped"],
                    default="pending",
                ),
                "error_message": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Error message if failed",
                ),
                "service_run": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Service run ID",
                ),
            },
        ),
        responses={
            201: openapi.Response(
                description="Job listing page created successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job listing page ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "career_link": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Career link ID"
                        ),
                        "job_listing_page_link": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job listing page URL"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Status"
                        ),
                        "processing_status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
                        ),
                        "error_message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Error message"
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
            400: openapi.Response(description="Invalid data provided"),
            404: openapi.Response(description="Firm or career link not found"),
        },
        tags=["Job Listing Page"],
    )
    def create(self, request, *args, **kwargs):
        """Create a new job listing page"""
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update a job listing page completely (PUT method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID",
                ),
                "career_link": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Career link ID",
                ),
                "job_listing_page_link": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_URI,
                    description="Job listing page URL",
                ),
                "status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Status",
                    enum=["job-listed", "visited", "error"],
                ),
                "processing_status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Processing status",
                    enum=["pending", "in_progress", "completed", "failed", "skipped"],
                ),
                "error_message": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Error message if failed",
                ),
                "service_run": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Service run ID",
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="Job listing page updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job listing page ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "career_link": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Career link ID"
                        ),
                        "job_listing_page_link": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job listing page URL"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Status"
                        ),
                        "processing_status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
                        ),
                        "error_message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Error message"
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
            400: openapi.Response(description="Invalid data provided"),
            404: openapi.Response(description="Job listing page not found"),
        },
        tags=["Job Listing Page"],
    )
    def update(self, request, *args, **kwargs):
        """Update a job listing page completely"""
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partially update a job listing page (PATCH method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID",
                ),
                "career_link": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Career link ID",
                ),
                "job_listing_page_link": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_URI,
                    description="Job listing page URL",
                ),
                "status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Status",
                    enum=["job-listed", "visited", "error"],
                ),
                "processing_status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Processing status",
                    enum=["pending", "in_progress", "completed", "failed", "skipped"],
                ),
                "error_message": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Error message if failed",
                ),
                "service_run": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Service run ID",
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="Job listing page partially updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job listing page ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "career_link": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Career link ID"
                        ),
                        "job_listing_page_link": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job listing page URL"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Status"
                        ),
                        "processing_status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
                        ),
                        "error_message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Error message"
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
            400: openapi.Response(description="Invalid data provided"),
            404: openapi.Response(description="Job listing page not found"),
        },
        tags=["Job Listing Page"],
    )
    def partial_update(self, request, *args, **kwargs):
        """Partially update a job listing page"""
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Delete a job listing page",
        responses={
            204: openapi.Response(description="Job listing page deleted successfully"),
            404: openapi.Response(description="Job listing page not found"),
        },
        tags=["Job Listing Page"],
    )
    def destroy(self, request, *args, **kwargs):
        """Delete a job listing page"""
        return super().destroy(request, *args, **kwargs)
