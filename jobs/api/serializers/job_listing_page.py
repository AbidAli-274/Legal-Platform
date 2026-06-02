from rest_framework import serializers

from jobs.models import JobListingPage


class JobListingPageListSerializer(serializers.ModelSerializer):
    """Serializer for listing job listing pages with basic information"""
    firm_name = serializers.CharField(source='firm.name', read_only=True)
    firm_domain = serializers.CharField(source='firm.domain', read_only=True)
    
    class Meta:
        model = JobListingPage
        fields = [
            "id",
            "firm_name",
            "firm_domain",
            "job_listing_page_link",
            "status",
            "processing_status",
            "created_at",
            "updated_at"
        ]


class JobListingPageSerializer(serializers.ModelSerializer):
    """Full job listing page representation, writable by firm id."""

    firm_name = serializers.CharField(source="firm.name", read_only=True)
    firm_domain = serializers.CharField(source="firm.domain", read_only=True)

    class Meta:
        model = JobListingPage
        fields = [
            "id",
            "firm",
            "firm_name",
            "firm_domain",
            "career_link",
            "job_listing_page_link",
            "status",
            "processing_status",
            "error_message",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["firm_name", "firm_domain", "created_at", "updated_at"]
