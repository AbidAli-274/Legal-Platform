from rest_framework import serializers

from jobs.models import CareerLink


class CareerLinkListSerializer(serializers.ModelSerializer):
    """Serializer for listing career links with basic information"""
    firm_name = serializers.CharField(source='firm.name', read_only=True)
    firm_domain = serializers.CharField(source='firm.domain', read_only=True)
    
    class Meta:
        model = CareerLink
        fields = [
            "id",
            "firm_name",
            "firm_domain",
            "career_page_link",
            "status",
            "created_at",
            "updated_at"
        ]
