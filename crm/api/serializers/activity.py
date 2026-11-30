from rest_framework import serializers

from crm.models import Activity


class ActivitySerializer(serializers.ModelSerializer):
    is_completed = serializers.BooleanField(read_only=True)

    class Meta:
        model = Activity
        fields = [
            "id",
            "kind",
            "subject",
            "body",
            "company",
            "contact",
            "deal",
            "due_at",
            "completed_at",
            "is_completed",
            "owner",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["completed_at", "is_completed", "created_at", "updated_at"]

    def validate(self, attrs):
        has_target = any(
            attrs.get(key) or getattr(self.instance, key, None)
            for key in ("company", "contact", "deal")
        )
        if not has_target:
            raise serializers.ValidationError(
                "An activity must be linked to a company, a contact or a deal."
            )
        return attrs
