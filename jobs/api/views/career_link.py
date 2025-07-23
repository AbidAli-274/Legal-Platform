from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import logging

from jobs.models import CareerLink
from jobs.api.serializers import CareerLinkSerializer, CareerLinkListSerializer
from jobs.api.filters import CareerLinkFilter

logger = logging.getLogger(__name__)


class CareerLinkPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class CareerLinkViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CareerLinkListSerializer
    filterset_class = CareerLinkFilter
    pagination_class = CareerLinkPagination

    def get_queryset(self):
        queryset = CareerLink.objects.select_related('firm').all().order_by("-created_at")
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CareerLinkSerializer
        return CareerLinkListSerializer

    def filter_queryset(self, queryset):
        logger.info(f"CareerLinkViewSet.filter_queryset called with {queryset.count()} records")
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
        operation_description="List all career links with optional filtering and pagination. Returns career links with their associated firm information.",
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
                "career_page_link",
                openapi.IN_QUERY,
                description="Filter by career page link (case-insensitive)",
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
                            description="Total number of career links",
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
                                        description="Career link ID",
                                    ),
                                    "firm_name": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm name",
                                    ),
                                    "firm_domain": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm domain",
                                    ),
                                    "career_page_link": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Career page link",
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
        tags=["Career Link"]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Retrieve detailed information about a specific career link including all fields",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Career link ID"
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
                        "firm_name": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Firm name"
                        ),
                        "firm_domain": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Firm domain"
                        ),
                        "career_page_link": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Career page link"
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
            404: openapi.Response(description="Career link not found"),
        },
        tags=["Career Link"]
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Get statistics about career links including counts by status and firm",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "total_career_links": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of career links",
                        ),
                        "firms_with_career_links": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Number of firms with career links",
                        ),
                        "status_counts": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of career links by status",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "career_links_by_firm": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of career links by firm name",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "links_with_errors": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Career links with error messages",
                        ),
                    },
                ),
            )
        },
        tags=["Career Link"]
    )
    @action(detail=False, methods=["get"])
    def statistics(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        
        status_counts = {}
        career_links_by_firm = {}
        links_with_errors = 0
        
        for career_link in queryset:
            # Count by status
            status = career_link.status or "unknown"
            status_counts[status] = status_counts.get(status, 0) + 1
            
            # Count by firm
            firm_name = career_link.firm.name if career_link.firm else "Unknown Firm"
            career_links_by_firm[firm_name] = career_links_by_firm.get(firm_name, 0) + 1
            
            # Count links with errors
            if career_link.error_message:
                links_with_errors += 1
        
        return Response({
            "total_career_links": queryset.count(),
            "firms_with_career_links": queryset.values('firm').distinct().count(),
            "status_counts": status_counts,
            "career_links_by_firm": career_links_by_firm,
            "links_with_errors": links_with_errors,
        }) 