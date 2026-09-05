from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.pagination import StandardPagination
from crm.api.filters import DealFilter
from crm.api.serializers import DealListSerializer, DealMoveSerializer, DealSerializer
from crm.models import Deal
from crm.services import pipeline_summary
from services.decorators import IsAdminUser


class DealViewSet(viewsets.ModelViewSet):
    filterset_class = DealFilter
    pagination_class = StandardPagination
    permission_classes = [IsAdminUser]
    filter_backends = [
        *viewsets.ModelViewSet.filter_backends,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ["title", "company__name"]
    ordering_fields = ["amount", "expected_close_date", "created_at"]

    def get_queryset(self):
        return Deal.objects.select_related("company", "contact", "owner").prefetch_related(
            "stage_changes"
        )

    def get_serializer_class(self):
        return DealListSerializer if self.action == "list" else DealSerializer

    @action(detail=True, methods=["post"])
    def move(self, request, pk=None):
        """Move the deal to another pipeline stage and record who did it."""
        deal = self.get_object()
        serializer = DealMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        deal.move_to(
            serializer.validated_data["stage"],
            user=request.user,
            note=serializer.validated_data["note"],
        )
        return Response(DealSerializer(deal).data)

    @action(detail=False, methods=["get"])
    def pipeline(self, request):
        """Counts and totals per stage plus the weighted open pipeline."""
        return Response(pipeline_summary())
