from rest_framework import serializers

from jobs.models import JobLink


class JobLinkListSerializer(serializers.ModelSerializer):
    """Serializer for listing job links with basic information"""
    firm_name = serializers.CharField(source='firm.name', read_only=True)
    firm_domain = serializers.CharField(source='firm.domain', read_only=True)
    
    class Meta:
        model = JobLink
        fields = [
            "id",
            "firm_name",
            "firm_domain",
            "job_url",
            "status",
            "created_at",
            "updated_at"
        ]
