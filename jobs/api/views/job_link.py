from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import logging

from jobs.models import JobLink, JobListingPage, JobDetail
from jobs.api.serializers import (
    JobLinkSerializer,
    JobLinkListSerializer,
    JobListingPageSerializer,
    JobDetailListSerializer,
)
from jobs.api.filters import JobLinkFilter
from services.decorators import IsAdminUser

logger = logging.getLogger(__name__)


class JobLinkPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class JobLinkViewSet(viewsets.ModelViewSet):
    serializer_class = JobLinkListSerializer
    filterset_class = JobLinkFilter
    pagination_class = JobLinkPagination
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = (
            JobLink.objects.select_related("firm", "job_listing_page")
            .all()
            .order_by("-created_at")
        )
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return JobLinkSerializer
        return JobLinkListSerializer

    def filter_queryset(self, queryset):
        logger.info(
            f"JobLinkViewSet.filter_queryset called with {queryset.count()} records"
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
        tags=["Job Link"],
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
                                    type=openapi.TYPE_INTEGER,
                                    description="Job listing page ID",
                                ),
                                "job_listing_page_link": openapi.Schema(
                                    type=openapi.TYPE_STRING,
                                    description="Job listing page link",
                                ),
                                "status": openapi.Schema(
                                    type=openapi.TYPE_STRING,
                                    description="Job listing page status",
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
                            type=openapi.TYPE_STRING,
                            description="Job container content",
                        ),
                        "job_container_hash": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job container hash"
                        ),
                        "status": openapi.Schema(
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
            404: openapi.Response(description="Job link not found"),
        },
        tags=["Job Link"],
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
        tags=["Job Link"],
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

        return Response(
            {
                "total_job_links": queryset.count(),
                "firms_with_job_links": queryset.values("firm").distinct().count(),
                "status_counts": status_counts,
                "job_links_by_firm": job_links_by_firm,
                "links_with_containers": links_with_containers,
                "links_with_errors": links_with_errors,
            }
        )

    @swagger_auto_schema(
        operation_description="Get job links and their associated job details for a specific job listing page",
        manual_parameters=[
            openapi.Parameter(
                "job_listing_page_id",
                openapi.IN_QUERY,
                description="ID of the job listing page to get job links and details for",
                type=openapi.TYPE_INTEGER,
                required=True,
            ),
            openapi.Parameter(
                "include_job_details",
                openapi.IN_QUERY,
                description="Include job details in the response (default: true)",
                type=openapi.TYPE_BOOLEAN,
                default=True,
            ),
        ],
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "job_listing_page": openapi.Schema(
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
                                    description="Job listing page URL",
                                ),
                                "status": openapi.Schema(
                                    type=openapi.TYPE_STRING,
                                    description="Job listing page status",
                                ),
                                "processing_status": openapi.Schema(
                                    type=openapi.TYPE_STRING,
                                    description="Processing status",
                                ),
                            },
                        ),
                        "job_links": openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "id": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Job link ID",
                                    ),
                                    "job_url": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Job URL",
                                    ),
                                    "status": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Job link status",
                                    ),
                                    "created_at": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        format=openapi.FORMAT_DATETIME,
                                        description="Creation date",
                                    ),
                                    "job_details": openapi.Schema(
                                        type=openapi.TYPE_ARRAY,
                                        items=openapi.Schema(
                                            type=openapi.TYPE_OBJECT,
                                            properties={
                                                "id": openapi.Schema(
                                                    type=openapi.TYPE_INTEGER,
                                                    description="Job detail ID",
                                                ),
                                                "seniority_level": openapi.Schema(
                                                    type=openapi.TYPE_STRING,
                                                    description="Seniority level",
                                                ),
                                                "practice_area": openapi.Schema(
                                                    type=openapi.TYPE_STRING,
                                                    description="Practice area",
                                                ),
                                                "city": openapi.Schema(
                                                    type=openapi.TYPE_STRING,
                                                    description="City",
                                                ),
                                                "job_description": openapi.Schema(
                                                    type=openapi.TYPE_STRING,
                                                    description="Job description",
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
                                            },
                                        ),
                                    ),
                                },
                            ),
                        ),
                        "total_job_links": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of job links",
                        ),
                        "total_job_details": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of job details",
                        ),
                    },
                ),
            ),
            404: openapi.Response(description="Job listing page not found"),
        },
        tags=["Job Link"],
    )
    @action(detail=False, methods=["get"])
    def by_job_listing_page(self, request):
        """
        Get job links and their associated job details for a specific job listing page.
        """

        job_listing_page_id = request.query_params.get("job_listing_page_id")
        include_job_details = (
            request.query_params.get("include_job_details", "true").lower() == "true"
        )

        if not job_listing_page_id:
            return Response(
                {"error": "job_listing_page_id parameter is required"}, status=400
            )

        try:
            job_listing_page = JobListingPage.objects.get(id=job_listing_page_id)
        except JobListingPage.DoesNotExist:
            return Response(
                {"error": f"Job listing page with ID {job_listing_page_id} not found"},
                status=404,
            )

        # Get all job links for this job listing page
        job_links = JobLink.objects.filter(job_listing_page=job_listing_page).order_by(
            "-created_at"
        )

        # Prepare response data
        response_data = {
            "job_listing_page": JobListingPageSerializer(job_listing_page).data,
            "job_links": [],
            "total_job_links": job_links.count(),
            "total_job_details": 0,
        }

        total_job_details = 0

        for job_link in job_links:
            job_link_data = {
                "id": job_link.id,
                "job_url": job_link.job_url,
                "status": job_link.status,
                "job_container": job_link.job_container,
                "job_container_hash": job_link.job_container_hash,
                "created_at": job_link.created_at,
                "job_details": [],
            }

            if include_job_details:
                # Get job details for this job link
                job_details = JobDetail.objects.filter(job_link=job_link).order_by(
                    "-created_at"
                )
                job_link_data["job_details"] = JobDetailListSerializer(
                    job_details, many=True
                ).data
                total_job_details += job_details.count()

            response_data["job_links"].append(job_link_data)

        response_data["total_job_details"] = total_job_details

        return Response(response_data)

    @swagger_auto_schema(
        operation_description="Create a new job link",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["firm", "job_url"],
            properties={
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID (required)",
                ),
                "job_listing_page": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Job listing page ID",
                ),
                "job_url": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_URI,
                    description="Job URL (required)",
                ),
                "job_container": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Job container content",
                ),
                "job_container_hash": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Job container hash (auto-generated if not provided)",
                ),
                "status": openapi.Schema(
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
                description="Job link created successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job link ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "job_listing_page": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job listing page ID"
                        ),
                        "job_url": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job URL"
                        ),
                        "job_container": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="Job container content",
                        ),
                        "job_container_hash": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job container hash"
                        ),
                        "status": openapi.Schema(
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
            404: openapi.Response(description="Firm or job listing page not found"),
        },
        tags=["Job Link"],
    )
    def create(self, request, *args, **kwargs):
        """Create a new job link"""
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update a job link completely (PUT method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID",
                ),
                "job_listing_page": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Job listing page ID",
                ),
                "job_url": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_URI,
                    description="Job URL",
                ),
                "job_container": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Job container content",
                ),
                "job_container_hash": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Job container hash",
                ),
                "status": openapi.Schema(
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
                description="Job link updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job link ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "job_listing_page": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job listing page ID"
                        ),
                        "job_url": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job URL"
                        ),
                        "job_container": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="Job container content",
                        ),
                        "job_container_hash": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job container hash"
                        ),
                        "status": openapi.Schema(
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
            404: openapi.Response(description="Job link not found"),
        },
        tags=["Job Link"],
    )
    def update(self, request, *args, **kwargs):
        """Update a job link completely"""
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partially update a job link (PATCH method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID",
                ),
                "job_listing_page": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Job listing page ID",
                ),
                "job_url": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_URI,
                    description="Job URL",
                ),
                "job_container": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Job container content",
                ),
                "job_container_hash": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Job container hash",
                ),
                "status": openapi.Schema(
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
                description="Job link partially updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job link ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "job_listing_page": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Job listing page ID"
                        ),
                        "job_url": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job URL"
                        ),
                        "job_container": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="Job container content",
                        ),
                        "job_container_hash": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Job container hash"
                        ),
                        "status": openapi.Schema(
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
            404: openapi.Response(description="Job link not found"),
        },
        tags=["Job Link"],
    )
    def partial_update(self, request, *args, **kwargs):
        """Partially update a job link"""
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Delete a job link",
        responses={
            204: openapi.Response(description="Job link deleted successfully"),
            404: openapi.Response(description="Job link not found"),
        },
        tags=["Job Link"],
    )
    def destroy(self, request, *args, **kwargs):
        """Delete a job link"""
        return super().destroy(request, *args, **kwargs)
