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


class JobLinkSerializer(serializers.ModelSerializer):
    """Full job link representation, writable by firm and listing page id."""

    firm_name = serializers.CharField(source="firm.name", read_only=True)
    firm_domain = serializers.CharField(source="firm.domain", read_only=True)

    class Meta:
        model = JobLink
        fields = [
            "id",
            "firm",
            "firm_name",
            "firm_domain",
            "job_listing_page",
            "job_url",
            "job_container",
            "job_container_hash",
            "status",
            "service_run",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["firm_name", "firm_domain", "created_at", "updated_at"]
