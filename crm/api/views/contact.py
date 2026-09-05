from rest_framework import filters, viewsets

from core.pagination import StandardPagination
from crm.api.filters import ContactFilter
from crm.api.serializers import ContactListSerializer, ContactSerializer
from crm.models import Contact
from services.decorators import IsAdminUser


class ContactViewSet(viewsets.ModelViewSet):
    filterset_class = ContactFilter
    pagination_class = StandardPagination
    permission_classes = [IsAdminUser]
    filter_backends = [
        *viewsets.ModelViewSet.filter_backends,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ["first_name", "last_name", "email", "company__name"]
    ordering_fields = ["last_name", "first_name", "created_at"]

    def get_queryset(self):
        return Contact.objects.select_related("company", "owner").prefetch_related("tags")

    def get_serializer_class(self):
        return ContactListSerializer if self.action == "list" else ContactSerializer
