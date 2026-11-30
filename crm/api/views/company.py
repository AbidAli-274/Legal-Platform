from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.pagination import StandardPagination
from crm.api.filters import CompanyFilter
from crm.api.serializers import (
    CompanyListSerializer,
    CompanySerializer,
    ContactListSerializer,
    DealListSerializer,
)
from crm.models import Company
from services.decorators import IsAdminUser


class CompanyViewSet(viewsets.ModelViewSet):
    filterset_class = CompanyFilter
    pagination_class = StandardPagination
    permission_classes = [IsAdminUser]
    filter_backends = [
        *viewsets.ModelViewSet.filter_backends,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ["name", "industry", "website"]
    ordering_fields = ["name", "created_at"]

    def get_queryset(self):
        return Company.objects.select_related("firm", "owner").prefetch_related("tags")

    def get_serializer_class(self):
        return CompanyListSerializer if self.action == "list" else CompanySerializer

    @action(detail=True, methods=["get"])
    def contacts(self, request, pk=None):
        """Contacts working at this company."""
        queryset = self.get_object().contacts.all()
        return Response(ContactListSerializer(queryset, many=True).data)

    @action(detail=True, methods=["get"])
    def deals(self, request, pk=None):
        """Deals with this company."""
        queryset = self.get_object().deals.select_related("company")
        return Response(DealListSerializer(queryset, many=True).data)
