from rest_framework import serializers

from apps.catalog.models import Product
from apps.inventory.models import StockTransfer, StockTransferLine
from apps.warehouse.models import Warehouse
from apps.inventory.validators import validate_movement_note, validate_positive_quantity

__all__ = ["StockTransferLineSerializer", "StockTransferSerializer", "StockTransferCreateSerializer", "StockTransferLineWriteSerializer"]


class StockTransferLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockTransferLine
        fields = ("id", "product", "quantity")
        read_only_fields = fields


class StockTransferSerializer(serializers.ModelSerializer):
    lines = StockTransferLineSerializer(many=True, read_only=True)

    class Meta:
        model = StockTransfer
        fields = ("id", "source_warehouse", "destination_warehouse", "status", "note", "lines", "completed_at", "created_at", "updated_at")
        read_only_fields = fields


class StockTransferLineWriteSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.none())
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4, validators=[validate_positive_quantity])


class StockTransferCreateSerializer(serializers.Serializer):
    source_warehouse = serializers.PrimaryKeyRelatedField(queryset=Warehouse.objects.none())
    destination_warehouse = serializers.PrimaryKeyRelatedField(queryset=Warehouse.objects.none())
    lines = StockTransferLineWriteSerializer(many=True, allow_empty=False)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="", validators=[validate_movement_note])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        tenant = self.context.get("tenant")
        if tenant is not None:
            self.fields["source_warehouse"].queryset = Warehouse.objects.for_tenant(tenant)
            self.fields["destination_warehouse"].queryset = Warehouse.objects.for_tenant(tenant)
            self.fields["lines"].child.fields["product"].queryset = Product.objects.for_tenant(tenant)

    def validate(self, attrs):
        if attrs["source_warehouse"] == attrs["destination_warehouse"]:
            raise serializers.ValidationError({"destination_warehouse": "Source and destination warehouses must differ."})
        seen = set()
        for line in attrs["lines"]:
            if line["product"] in seen:
                raise serializers.ValidationError({"lines": "Duplicate product in transfer lines."})
            seen.add(line["product"])
        return attrs