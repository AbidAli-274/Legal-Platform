import logging

from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from core.pagination import StandardPagination
from jobs.api.filters import JobDetailFilter
from jobs.api.serializers import JobDetailListSerializer, JobDetailSerializer
from jobs.models import JobDetail
from services.decorators import IsAdminUser

logger = logging.getLogger(__name__)

SAFE_ACTIONS = {"list", "retrieve", "statistics"}


class JobDetailViewSet(viewsets.ModelViewSet):
    """Public read access to analysed jobs; writes need an admin user."""

    serializer_class = JobDetailListSerializer
    filterset_class = JobDetailFilter
    pagination_class = StandardPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["job_title", "practice_area", "city", "firm__name"]
    ordering_fields = ["created_at", "job_title", "city", "practice_area"]

    def get_permissions(self):
        if self.action in SAFE_ACTIONS:
            return [AllowAny()]
        return [IsAdminUser()]

    def get_queryset(self):
        return JobDetail.objects.select_related("firm", "job_link").order_by("-created_at")

    def get_serializer_class(self):
        if self.action in {"list", "statistics"}:
            return JobDetailListSerializer
        return JobDetailSerializer

    @swagger_auto_schema(
        tags=["Job Detail"],
        manual_parameters=[
            openapi.Parameter(
                "include_all_statuses",
                openapi.IN_QUERY,
                description="Include failed and errored jobs (default: false).",
                type=openapi.TYPE_BOOLEAN,
            )
        ],
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(tags=["Job Detail"])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(tags=["Job Detail"])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(tags=["Job Detail"])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(tags=["Job Detail"])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(tags=["Job Detail"])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @swagger_auto_schema(tags=["Job Detail"])
    @action(detail=False, methods=["get"])
    def statistics(self, request):
        """Counts of the (filtered) job details by status, practice area and city."""
        queryset = self.filter_queryset(self.get_queryset())

        def grouped(field):
            rows = queryset.values(field).annotate(total=Count("id")).order_by("-total")
            return {row[field] or "unknown": row["total"] for row in rows}

        return Response(
            {
                "total": queryset.count(),
                "by_status": grouped("status"),
                "by_practice_area": grouped("practice_area"),
                "by_city": grouped("city"),
            }
        )
