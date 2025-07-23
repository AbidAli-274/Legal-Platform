from rest_framework import serializers
from firms.models import Source


class SourceListSerializer(serializers.ModelSerializer):
    """Serializer for listing sources with basic information"""
    firm_name = serializers.CharField(source='firm.name', read_only=True)
    firm_domain = serializers.CharField(source='firm.domain', read_only=True)
    
    class Meta:
        model = Source
        fields = [
            "id",
            "url",
            "firm_name",
            "firm_domain",
            "created_at",
            "updated_at"
        ]


class SourceSerializer(serializers.ModelSerializer):
    """Detailed serializer for source with all fields"""
    firm_name = serializers.CharField(source='firm.name', read_only=True)
    firm_domain = serializers.CharField(source='firm.domain', read_only=True)
    
    class Meta:
        model = Source
        fields = [
            "id",
            "url",
            "html",
            "firm",
            "firm_name",
            "firm_domain",
            "created_at",
            "updated_at"
        ]
        read_only_fields = ["firm_name", "firm_domain"] 