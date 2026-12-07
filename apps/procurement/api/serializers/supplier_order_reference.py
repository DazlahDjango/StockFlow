from rest_framework import serializers

from apps.procurement.constants import SupplierOrderReferenceStatus
from apps.procurement.models import SupplierOrderReference
from apps.procurement.validators import validate_reference


class SupplierOrderReferenceSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    status = serializers.ChoiceField(choices=SupplierOrderReferenceStatus.choices, required=False)
    reference = serializers.CharField(max_length=128, validators=[validate_reference])

    class Meta:
        model = SupplierOrderReference
        fields = (
            "id",
            "purchase_order",
            "supplier",
            "reference",
            "status",
            "notes",
            "metadata",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")