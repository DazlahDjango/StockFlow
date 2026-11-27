from rest_framework import serializers

from apps.inventory.models import StockMovementReason
from apps.inventory.validators import validate_reason_code

__all__ = ["StockMovementReasonSerializer", "StockMovementReasonWriteSerializer"]


class StockMovementReasonSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovementReason
        fields = ("id", "code", "label", "movement_type", "is_system", "is_active", "created_at", "updated_at")
        read_only_fields = ("id", "is_system", "created_at", "updated_at")


class StockMovementReasonWriteSerializer(serializers.ModelSerializer):
    code = serializers.CharField(max_length=32, validators=[validate_reason_code])

    class Meta:
        model = StockMovementReason
        fields = ("code", "label", "movement_type", "is_active")

    def validate_code(self, value):
        tenant = self.context.get("tenant")
        qs = StockMovementReason.objects.for_tenant(tenant).filter(code=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A reason with this code already exists.")
        return value