from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.pagination import StandardPagination
from crm.api.filters import ActivityFilter
from crm.api.serializers import ActivitySerializer
from crm.models import Activity
from services.decorators import IsAdminUser


class ActivityViewSet(viewsets.ModelViewSet):
    serializer_class = ActivitySerializer
    filterset_class = ActivityFilter
    pagination_class = StandardPagination
    permission_classes = [IsAdminUser]
    filter_backends = [
        *viewsets.ModelViewSet.filter_backends,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ["subject", "body"]
    ordering_fields = ["created_at", "due_at"]

    def get_queryset(self):
        return Activity.objects.select_related("company", "contact", "deal", "owner")

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        """Mark the activity as done."""
        activity = self.get_object()
        activity.complete()
        return Response(self.get_serializer(activity).data)
