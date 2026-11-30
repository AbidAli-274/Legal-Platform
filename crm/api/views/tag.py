from rest_framework import viewsets

from core.pagination import StandardPagination
from crm.api.serializers import TagSerializer
from crm.models import Tag
from services.decorators import IsAdminUser


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    pagination_class = StandardPagination
    permission_classes = [IsAdminUser]
    search_fields = ["name"]
