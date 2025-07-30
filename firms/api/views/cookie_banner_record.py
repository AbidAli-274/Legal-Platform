from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import logging

from firms.models import CookieBannerRecord
from firms.api.serializers import (
    CookieBannerRecordSerializer,
    CookieBannerRecordListSerializer,
)
from firms.api.filters import CookieBannerRecordFilter
from services.decorators import IsAdminUser

logger = logging.getLogger(__name__)


class CookieBannerRecordPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class CookieBannerRecordViewSet(viewsets.ModelViewSet):
    serializer_class = CookieBannerRecordListSerializer
    filterset_class = CookieBannerRecordFilter
    pagination_class = CookieBannerRecordPagination
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = (
            CookieBannerRecord.objects.select_related("firm")
            .all()
            .order_by("-created_at")
        )
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CookieBannerRecordSerializer
        return CookieBannerRecordListSerializer

    def filter_queryset(self, queryset):
        logger.info(
            f"CookieBannerRecordViewSet.filter_queryset called with {queryset.count()} records"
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
        operation_description="List all cookie banner records with optional filtering and pagination. Returns cookie banner records with their associated firm information.",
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
                "instruction_type",
                openapi.IN_QUERY,
                description="Filter by instruction type (case-insensitive)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "status",
                openapi.IN_QUERY,
                description="Filter by status: success, failed",
                type=openapi.TYPE_STRING,
                enum=["success", "failed"],
            ),
            openapi.Parameter(
                "manual_check_status",
                openapi.IN_QUERY,
                description="Filter by manual check status: pending, flagged, cleared",
                type=openapi.TYPE_STRING,
                enum=["pending", "flagged", "cleared"],
            ),
            openapi.Parameter(
                "created_by",
                openapi.IN_QUERY,
                description="Filter by created by (case-insensitive)",
                type=openapi.TYPE_STRING,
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
                            description="Total number of cookie banner records",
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
                                        description="Cookie banner record ID",
                                    ),
                                    "firm_name": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm name",
                                    ),
                                    "firm_domain": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Firm domain",
                                    ),
                                    "instruction_type": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Instruction type",
                                    ),
                                    "status": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Processing status",
                                    ),
                                    "manual_check_status": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Manual check status",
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
        tags=["Cookie Banner"],
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Retrieve detailed information about a specific cookie banner record including all fields",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Cookie banner record ID",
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
                        "instruction_type": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Instruction type"
                        ),
                        "instruction_text": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="Instruction text/selector",
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
                        ),
                        "error_message": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="Error message if failed",
                        ),
                        "detected_html": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="Detected HTML content",
                        ),
                        "cookie_after_banner_click": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="Cookies after banner click",
                        ),
                        "manual_check_status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Manual check status"
                        ),
                        "created_by": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Created by"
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
            404: openapi.Response(description="Cookie banner record not found"),
        },
        tags=["Cookie Banner"],
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new cookie banner record",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["firm"],
            properties={
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID (required)",
                ),
                "instruction_type": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Instruction type",
                ),
                "instruction_text": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Instruction text/selector",
                ),
                "status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Processing status",
                    enum=["success", "failed"],
                ),
                "error_message": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Error message if failed",
                ),
                "detected_html": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Detected HTML content",
                ),
                "cookie_after_banner_click": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Cookies after banner click (comma-separated)",
                ),
                "manual_check_status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Manual check status",
                    enum=["pending", "flagged", "cleared"],
                    default="pending",
                ),
                "created_by": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Created by",
                    default="bot",
                ),
            },
        ),
        responses={
            201: openapi.Response(
                description="Cookie banner record created successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Cookie banner record ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "instruction_type": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Instruction type"
                        ),
                        "instruction_text": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Instruction text/selector"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
                        ),
                        "error_message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Error message"
                        ),
                        "detected_html": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Detected HTML content"
                        ),
                        "cookie_after_banner_click": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Cookies after banner click"
                        ),
                        "manual_check_status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Manual check status"
                        ),
                        "created_by": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Created by"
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
        tags=["Cookie Banner"],
    )
    def create(self, request, *args, **kwargs):
        """Create a new cookie banner record"""
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update a cookie banner record completely (PUT method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID",
                ),
                "instruction_type": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Instruction type",
                ),
                "instruction_text": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Instruction text/selector",
                ),
                "status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Processing status",
                    enum=["success", "failed"],
                ),
                "error_message": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Error message if failed",
                ),
                "detected_html": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Detected HTML content",
                ),
                "cookie_after_banner_click": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Cookies after banner click (comma-separated)",
                ),
                "manual_check_status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Manual check status",
                    enum=["pending", "flagged", "cleared"],
                ),
                "created_by": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Created by",
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="Cookie banner record updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Cookie banner record ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "instruction_type": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Instruction type"
                        ),
                        "instruction_text": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Instruction text/selector"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
                        ),
                        "error_message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Error message"
                        ),
                        "detected_html": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Detected HTML content"
                        ),
                        "cookie_after_banner_click": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Cookies after banner click"
                        ),
                        "manual_check_status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Manual check status"
                        ),
                        "created_by": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Created by"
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
            404: openapi.Response(description="Cookie banner record not found"),
        },
        tags=["Cookie Banner"],
    )
    def update(self, request, *args, **kwargs):
        """Update a cookie banner record completely"""
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partially update a cookie banner record (PATCH method)",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "firm": openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description="Firm ID",
                ),
                "instruction_type": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Instruction type",
                ),
                "instruction_text": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Instruction text/selector",
                ),
                "status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Processing status",
                    enum=["success", "failed"],
                ),
                "error_message": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Error message if failed",
                ),
                "detected_html": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Detected HTML content",
                ),
                "cookie_after_banner_click": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Cookies after banner click (comma-separated)",
                ),
                "manual_check_status": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Manual check status",
                    enum=["pending", "flagged", "cleared"],
                ),
                "created_by": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Created by",
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="Cookie banner record partially updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "id": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Cookie banner record ID"
                        ),
                        "firm": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="Firm ID"
                        ),
                        "instruction_type": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Instruction type"
                        ),
                        "instruction_text": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Instruction text/selector"
                        ),
                        "status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Processing status"
                        ),
                        "error_message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Error message"
                        ),
                        "detected_html": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Detected HTML content"
                        ),
                        "cookie_after_banner_click": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Cookies after banner click"
                        ),
                        "manual_check_status": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Manual check status"
                        ),
                        "created_by": openapi.Schema(
                            type=openapi.TYPE_STRING, description="Created by"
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
            404: openapi.Response(description="Cookie banner record not found"),
        },
        tags=["Cookie Banner"],
    )
    def partial_update(self, request, *args, **kwargs):
        """Partially update a cookie banner record"""
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Delete a cookie banner record",
        responses={
            204: openapi.Response(description="Cookie banner record deleted successfully"),
            404: openapi.Response(description="Cookie banner record not found"),
        },
        tags=["Cookie Banner"],
    )
    def destroy(self, request, *args, **kwargs):
        """Delete a cookie banner record"""
        return super().destroy(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Get statistics about cookie banner records including counts by status, firm, and manual check status",
        responses={
            200: openapi.Response(
                description="Successful response",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "total_records": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Total number of cookie banner records",
                        ),
                        "firms_with_records": openapi.Schema(
                            type=openapi.TYPE_INTEGER,
                            description="Number of firms with cookie banner records",
                        ),
                        "status_counts": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of records by status",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "manual_check_status_counts": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of records by manual check status",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "instruction_type_counts": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of records by instruction type",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                        "records_by_firm": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="Count of records by firm name",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_INTEGER
                            ),
                        ),
                    },
                ),
            )
        },
        tags=["Cookie Banner"],
    )
    @action(detail=False, methods=["get"])
    def statistics(self, request):
        queryset = self.filter_queryset(self.get_queryset())

        status_counts = {}
        manual_check_status_counts = {}
        instruction_type_counts = {}
        records_by_firm = {}

        for record in queryset:
            # Count by status
            status = record.status or "unknown"
            status_counts[status] = status_counts.get(status, 0) + 1

            # Count by manual check status
            manual_status = record.manual_check_status or "unknown"
            manual_check_status_counts[manual_status] = (
                manual_check_status_counts.get(manual_status, 0) + 1
            )

            # Count by instruction type
            if record.instruction_type:
                instruction_type_counts[record.instruction_type] = (
                    instruction_type_counts.get(record.instruction_type, 0) + 1
                )

            # Count by firm
            firm_name = record.firm.name if record.firm else "Unknown Firm"
            records_by_firm[firm_name] = records_by_firm.get(firm_name, 0) + 1

        return Response(
            {
                "total_records": queryset.count(),
                "firms_with_records": queryset.values("firm").distinct().count(),
                "status_counts": status_counts,
                "manual_check_status_counts": manual_check_status_counts,
                "instruction_type_counts": instruction_type_counts,
                "records_by_firm": records_by_firm,
            }
        )
