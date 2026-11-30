from rest_framework import serializers

from crm.models import Company


class CompanyListSerializer(serializers.ModelSerializer):
    contact_count = serializers.IntegerField(source="contacts.count", read_only=True)
    deal_count = serializers.IntegerField(source="deals.count", read_only=True)

    class Meta:
        model = Company
        fields = ["id", "name", "industry", "size", "website", "contact_count", "deal_count"]


class CompanySerializer(serializers.ModelSerializer):
    firm_domain = serializers.CharField(source="firm.domain", read_only=True, default=None)

    class Meta:
        model = Company
        fields = [
            "id",
            "name",
            "firm",
            "firm_domain",
            "website",
            "industry",
            "size",
            "notes",
            "tags",
            "owner",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["firm_domain", "created_at", "updated_at"]
