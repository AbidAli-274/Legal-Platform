from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import logging

from firms.models import Source
from firms.api.serializers import SourceSerializer, SourceListSerializer
from firms.api.filters import SourceFilter
from services.decorators import IsAdminUser

logger = logging.getLogger(__name__)


class SourcePagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class SourceViewSet(viewsets.ModelViewSet):
    serializer_class = SourceListSerializer
    filterset_class = SourceFilter
    pagination_class = SourcePagination
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = Source.objects.select_related("firm").all().order_by("-created_at")
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return SourceSerializer
        return SourceListSerializer

    def filter_queryset(self, queryset):
        logger.info(
            f"SourceViewSet.filter_queryset called with {queryset.count()} records"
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
        operation_description="List all sources with optional filtering and pagination. Returns sources with their associated firm information.",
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
                "url",
                openapi.IN_QUERY,
                description="Filter by URL (case-insensitive)",
                type=openapi.TYPE_STRING,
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
                            description="Total number of sources",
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
                                        description="Source ID",
                                    ),
                                    "url": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Source URL",
                                    ),
                                    "firm_name": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm name",
                                    ),
                                    "firm_domain": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm domain",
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
        tags=["Source"],
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Retrieve detailed information about a specific source including the HTML content",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Source ID"
                        ),
                        "url": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Source URL"
                        ),
                        "html": openapi.Schema(
                            type=openapi.TYPE_STRING, description="HTML content"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "firm_name": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Firm name"
                        ),
                        "firm_domain": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Firm domain"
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
            404: openapi.Response(description="Source not found"),
        },
        tags=["Source"],
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new source",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["url"],
            properties={
                "url": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_URI,
                    description="Source URL (required)",
                ),
                "html": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="HTML content",
                ),
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID",
                ),
            },
        ),
        responses={
            201: openapi.Response(
                description="Source created successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Source ID"
                        ),
                        "url": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Source URL"
                        ),
                        "html": openapi.Schema(
                            type=openapi.TYPE_STRING, description="HTML content"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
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
        tags=["Source"],
    )
    def create(self, request, *args, **kwargs):
        """Create a new source"""
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update a source completely (PUT method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "url": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_URI,
                    description="Source URL",
                ),
                "html": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="HTML content",
                ),
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID",
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="Source updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Source ID"
                        ),
                        "url": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Source URL"
                        ),
                        "html": openapi.Schema(
                            type=openapi.TYPE_STRING, description="HTML content"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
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
            404: openapi.Response(description="Source not found"),
        },
        tags=["Source"],
    )
    def update(self, request, *args, **kwargs):
        """Update a source completely"""
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partially update a source (PATCH method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "url": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_URI,
                    description="Source URL",
                ),
                "html": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="HTML content",
                ),
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID",
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="Source partially updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Source ID"
                        ),
                        "url": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Source URL"
                        ),
                        "html": openapi.Schema(
                            type=openapi.TYPE_STRING, description="HTML content"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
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
            404: openapi.Response(description="Source not found"),
        },
        tags=["Source"],
    )
    def partial_update(self, request, *args, **kwargs):
        """Partially update a source"""
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Delete a source",
        responses={
            204: openapi.Response(description="Source deleted successfully"),
            404: openapi.Response(description="Source not found"),
        },
        tags=["Source"],
    )
    def destroy(self, request, *args, **kwargs):
        """Delete a source"""
        return super().destroy(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Get statistics about sources including counts by firm and date ranges",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "total_sources": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of sources",
                        ),
                        "firms_with_sources": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Number of firms with sources",
                        ),
                        "sources_by_firm": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of sources by firm name",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "sources_with_html": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Sources with HTML content",
                        ),
                        "sources_without_html": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Sources without HTML content",
                        ),
                    },
                ),
            )
        },
        tags=["Source"],
    )
    @action(detail=False, methods=["get"])
    def statistics(self, request):
        queryset = self.filter_queryset(self.get_queryset())

        sources_by_firm = {}
        sources_with_html = 0
        sources_without_html = 0

        for source in queryset:
            # Count by firm
            firm_name = source.firm.name if source.firm else "Unknown Firm"
            sources_by_firm[firm_name] = sources_by_firm.get(firm_name, 0) + 1

            # Count sources with/without HTML
            if source.html:
                sources_with_html += 1
            else:
                sources_without_html += 1

        return Response(
            {
                "total_sources": queryset.count(),
                "firms_with_sources": queryset.values("firm").distinct().count(),
                "sources_by_firm": sources_by_firm,
                "sources_with_html": sources_with_html,
                "sources_without_html": sources_without_html,
            }
        )
