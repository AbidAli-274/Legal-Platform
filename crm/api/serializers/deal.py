from rest_framework import serializers

from crm.models import Deal, DealStageChange


class DealStageChangeSerializer(serializers.ModelSerializer):
    changed_by_email = serializers.CharField(source="changed_by.email", read_only=True, default=None)

    class Meta:
        model = DealStageChange
        fields = ["id", "from_stage", "to_stage", "changed_by_email", "note", "changed_at"]
        read_only_fields = fields


class DealListSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    probability = serializers.IntegerField(read_only=True)

    class Meta:
        model = Deal
        fields = [
            "id",
            "title",
            "company_name",
            "stage",
            "amount",
            "currency",
            "probability",
            "expected_close_date",
        ]


class DealSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    probability = serializers.IntegerField(read_only=True)
    weighted_amount = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    stage_changes = DealStageChangeSerializer(many=True, read_only=True)

    class Meta:
        model = Deal
        fields = [
            "id",
            "title",
            "company",
            "company_name",
            "contact",
            "amount",
            "currency",
            "stage",
            "probability",
            "weighted_amount",
            "expected_close_date",
            "closed_at",
            "owner",
            "stage_changes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "stage",
            "closed_at",
            "company_name",
            "probability",
            "weighted_amount",
            "stage_changes",
            "created_at",
            "updated_at",
        ]


class DealMoveSerializer(serializers.Serializer):
    stage = serializers.ChoiceField(choices=Deal.Stage.choices)
    note = serializers.CharField(required=False, allow_blank=True, max_length=255, default="")
