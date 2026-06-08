from rest_framework import serializers

from jobs.models import JobDetail


class JobDetailListSerializer(serializers.ModelSerializer):
    """Compact job detail used in list responses."""

    firm_name = serializers.CharField(source="firm.name", read_only=True)
    firm_domain = serializers.CharField(source="firm.domain", read_only=True)
    job_url = serializers.CharField(source="job_link.job_url", read_only=True, default=None)

    class Meta:
        model = JobDetail
        fields = [
            "id",
            "firm_name",
            "firm_domain",
            "job_title",
            "seniority_level",
            "practice_area",
            "city",
            "job_url",
            "status",
            "created_at",
        ]


ALLOWED_STATUSES = {"success", "warning", "error"}


class JobDetailSerializer(serializers.ModelSerializer):
    """Full job detail, writable by firm and job link id."""

    firm_name = serializers.CharField(source="firm.name", read_only=True)
    firm_domain = serializers.CharField(source="firm.domain", read_only=True)
    job_url = serializers.CharField(source="job_link.job_url", read_only=True, default=None)

    class Meta:
        model = JobDetail
        fields = [
            "id",
            "firm",
            "firm_name",
            "firm_domain",
            "job_link",
            "job_url",
            "job_title",
            "seniority_level",
            "practice_area",
            "city",
            "detail",
            "job_description",
            "status",
            "message",
            "service_run",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "firm_name", "firm_domain", "created_at", "updated_at"]

    def validate_status(self, value):
        if value and value.lower() not in ALLOWED_STATUSES:
            raise serializers.ValidationError(
                "Status must be one of: Success, Warning, Error."
            )
        return value
