from rest_framework import serializers
from firms.models import CookieBannerRecord


class CookieBannerRecordListSerializer(serializers.ModelSerializer):
    """Serializer for listing cookie banner records with basic information"""
    firm_name = serializers.CharField(source='firm.name', read_only=True)
    firm_domain = serializers.CharField(source='firm.domain', read_only=True)
    
    class Meta:
        model = CookieBannerRecord
        fields = [
            "id",
            "firm_name",
            "firm_domain",
            "instruction_type",
            "status",
            "manual_check_status",
            "created_at",
            "updated_at"
        ]


class CookieBannerRecordSerializer(serializers.ModelSerializer):
    """Detailed serializer for cookie banner record with all fields"""
    firm_name = serializers.CharField(source='firm.name', read_only=True)
    firm_domain = serializers.CharField(source='firm.domain', read_only=True)
    
    class Meta:
        model = CookieBannerRecord
        fields = [
            "id",
            "firm",
            "firm_name",
            "firm_domain",
            "instruction_type",
            "instruction_text",
            "status",
            "error_message",
            "detected_html",
            "cookie_after_banner_click",
            "manual_check_status",
            "created_by",
            "created_at",
            "updated_at"
        ]
        read_only_fields = ["firm_name", "firm_domain"] 