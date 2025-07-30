from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import logging

from firms.models import Firm
from firms.api.serializers import FirmSerializer, FirmListSerializer
from firms.api.filters import FirmFilter
from services.decorators import IsAdminUser

logger = logging.getLogger(__name__)


class FirmPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class FirmViewSet(viewsets.ModelViewSet):
    serializer_class = FirmListSerializer
    filterset_class = FirmFilter
    pagination_class = FirmPagination
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = Firm.objects.all().order_by("-created_at")
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return FirmSerializer
        return FirmListSerializer

    def filter_queryset(self, queryset):
        logger.info(
            f"FirmViewSet.filter_queryset called with {queryset.count()} records"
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
        operation_description="List all firms with optional filtering and pagination. Returns firms with their job listing progress and basic information.",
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
                "name",
                openapi.IN_QUERY,
                description="Filter by firm name (case-insensitive)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "domain",
                openapi.IN_QUERY,
                description="Filter by firm domain (case-insensitive)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "status",
                openapi.IN_QUERY,
                description="Filter by status: pending, processing, completed, failed",
                type=openapi.TYPE_STRING,
                enum=["pending", "processing", "completed", "failed"],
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
                            description="Total number of firms",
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
                                        description="Firm ID",
                                    ),
                                    "name": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm name",
                                    ),
                                    "domain": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm domain",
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
                                    "job_listing_progress": openapi.Schema(
                                        type=openapi.TYPE_OBJECT,
                                        properties={
                                            "total_links": openapi.Schema(
                                                type=openapi.TYPE_INTEGER,
                                                description="Total career links",
                                            ),
                                            "processed_links": openapi.Schema(
                                                type=openapi.TYPE_INTEGER,
                                                description="Processed career links",
                                            ),
                                            "completed_links": openapi.Schema(
                                                type=openapi.TYPE_INTEGER,
                                                description="Completed career links",
                                            ),
                                            "progress_percentage": openapi.Schema(
                                                type=openapi.TYPE_NUMBER,
                                                description="Progress percentage",
                                            ),
                                        },
                                    ),
                                },
                            ),
                        ),
                    },
                ),
            )
        },
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Retrieve detailed information about a specific firm including counts of related data",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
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
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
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
                        "job_listing_progress": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "total_links": openapi.Schema(
                                    type=openapi.TYPE_INTEGER,
                                    description="Total career links",
                                ),
                                "processed_links": openapi.Schema(
                                    type=openapi.TYPE_INTEGER,
                                    description="Processed career links",
                                ),
                                "completed_links": openapi.Schema(
                                    type=openapi.TYPE_INTEGER,
                                    description="Completed career links",
                                ),
                                "progress_percentage": openapi.Schema(
                                    type=openapi.TYPE_NUMBER,
                                    description="Progress percentage",
                                ),
                            },
                        ),
                        "sources_count": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Number of sources for this firm",
                        ),
                        "cookie_banner_records_count": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Number of cookie banner records for this firm",
                        ),
                    },
                ),
            ),
            404: openapi.Response(description="Firm not found"),
        },
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new firm",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["name"],
            properties={
                "name": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Firm name (required)",
                ),
                "domain": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Firm domain",
                ),
                "nlj_ranking": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="NLJ 500 ranking",
                ),
                "aml_ranking": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="AML 200 ranking",
                ),
                "status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Processing status",
                    enum=["pending", "processing", "completed", "failed"],
                    default="pending",
                ),
            },
        ),
        responses={
            201: openapi.Response(
                description="Firm created successfully",
                schema=openapi.Schema(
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
                        "nlj_ranking": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="NLJ 500 ranking"
                        ),
                        "aml_ranking": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="AML 200 ranking"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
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
        },
        tags=["Firm"],
    )
    def create(self, request, *args, **kwargs):
        """Create a new firm"""
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update a firm completely (PUT method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "name": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Firm name",
                ),
                "domain": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Firm domain",
                ),
                "nlj_ranking": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="NLJ 500 ranking",
                ),
                "aml_ranking": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="AML 200 ranking",
                ),
                "status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Processing status",
                    enum=["pending", "processing", "completed", "failed"],
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="Firm updated successfully",
                schema=openapi.Schema(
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
                        "nlj_ranking": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="NLJ 500 ranking"
                        ),
                        "aml_ranking": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="AML 200 ranking"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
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
            404: openapi.Response(description="Firm not found"),
        },
        tags=["Firm"],
    )
    def update(self, request, *args, **kwargs):
        """Update a firm completely"""
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partially update a firm (PATCH method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "name": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Firm name",
                ),
                "domain": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Firm domain",
                ),
                "nlj_ranking": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="NLJ 500 ranking",
                ),
                "aml_ranking": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="AML 200 ranking",
                ),
                "status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Processing status",
                    enum=["pending", "processing", "completed", "failed"],
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="Firm partially updated successfully",
                schema=openapi.Schema(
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
                        "nlj_ranking": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="NLJ 500 ranking"
                        ),
                        "aml_ranking": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="AML 200 ranking"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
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
            404: openapi.Response(description="Firm not found"),
        },
        tags=["Firm"],
    )
    def partial_update(self, request, *args, **kwargs):
        """Partially update a firm"""
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Delete a firm",
        responses={
            204: openapi.Response(description="Firm deleted successfully"),
            404: openapi.Response(description="Firm not found"),
        },
        tags=["Firm"],
    )
    def destroy(self, request, *args, **kwargs):
        """Delete a firm"""
        return super().destroy(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Get statistics about firms including counts by status and processing progress",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "total_firms": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of firms",
                        ),
                        "status_counts": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of firms by status",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "processing_progress": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "firms_with_career_links": openapi.Schema(
                                    type=openapi.TYPE_INTEGER,
                                    description="Firms with career links",
                                ),
                                "firms_with_sources": openapi.Schema(
                                    type=openapi.TYPE_INTEGER,
                                    description="Firms with sources",
                                ),
                                "firms_with_cookie_records": openapi.Schema(
                                    type=openapi.TYPE_INTEGER,
                                    description="Firms with cookie banner records",
                                ),
                            },
                        ),
                    },
                ),
            )
        },
    )
    @action(detail=False, methods=["get"])
    def statistics(self, request):
        queryset = self.filter_queryset(self.get_queryset())

        status_counts = {}
        firms_with_career_links = 0
        firms_with_sources = 0
        firms_with_cookie_records = 0

        for firm in queryset:
            # Count by status
            status = firm.status or "unknown"
            status_counts[status] = status_counts.get(status, 0) + 1

            # Count firms with related data
            if firm.career_links.exists():
                firms_with_career_links += 1
            if firm.sources.exists():
                firms_with_sources += 1
            if firm.cookie_banner_records.exists():
                firms_with_cookie_records += 1

        return Response(
            {
                "total_firms": queryset.count(),
                "status_counts": status_counts,
                "processing_progress": {
                    "firms_with_career_links": firms_with_career_links,
                    "firms_with_sources": firms_with_sources,
                    "firms_with_cookie_records": firms_with_cookie_records,
                },
            }
        )
