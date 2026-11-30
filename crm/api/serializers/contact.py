from rest_framework import serializers

from crm.models import Contact


class ContactListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True, default=None)

    class Meta:
        model = Contact
        fields = ["id", "full_name", "email", "job_title", "company_name", "is_primary"]


class ContactSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True, default=None)

    class Meta:
        model = Contact
        fields = [
            "id",
            "company",
            "company_name",
            "first_name",
            "last_name",
            "full_name",
            "email",
            "phone",
            "job_title",
            "is_primary",
            "tags",
            "owner",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["full_name", "company_name", "created_at", "updated_at"]
