from rest_framework import serializers

from apps.catalog.models import Product
from apps.inventory.models import StockCount, StockCountLine, StockMovementReason
from apps.warehouse.models import Warehouse
from apps.inventory.validators import validate_movement_note, validate_non_negative_quantity

__all__ = ["StockCountLineSerializer", "StockCountSerializer", "StockCountCreateSerializer", "StockCountSubmitSerializer", "StockCountEntrySerializer", "VarianceReportSerializer"]


class StockCountLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockCountLine
        fields = ("id", "product", "book_quantity", "counted_quantity", "variance", "applied_movement")
        read_only_fields = fields


class StockCountSerializer(serializers.ModelSerializer):
    lines = StockCountLineSerializer(many=True, read_only=True)

    class Meta:
        model = StockCount
        fields = ("id", "warehouse", "status", "note", "lines", "opened_at", "posted_at", "created_at", "updated_at")
        read_only_fields = fields


class StockCountCreateSerializer(serializers.Serializer):
    warehouse = serializers.PrimaryKeyRelatedField(queryset=Warehouse.objects.none())
    products = serializers.ListField(child=serializers.PrimaryKeyRelatedField(queryset=Product.objects.none()), required=False, allow_empty=True)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="", validators=[validate_movement_note])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        tenant = self.context.get("tenant")
        if tenant is not None:
            self.fields["warehouse"].queryset = Warehouse.objects.for_tenant(tenant)
            self.fields["products"].child.queryset = Product.objects.for_tenant(tenant)


class StockCountEntrySerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.none())
    counted_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, validators=[validate_non_negative_quantity])
    book_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, required=False, default=0, validators=[validate_non_negative_quantity])


class StockCountSubmitSerializer(serializers.Serializer):
    entries = StockCountEntrySerializer(many=True, allow_empty=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        tenant = self.context.get("tenant")
        if tenant is not None:
            self.fields["entries"].child.fields["product"].queryset = Product.objects.for_tenant(tenant)


class StockCountPostSerializer(serializers.Serializer):
    reason = serializers.PrimaryKeyRelatedField(queryset=StockMovementReason.objects.none(), required=False, allow_null=True)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="", validators=[validate_movement_note])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        tenant = self.context.get("tenant")
        if tenant is not None:
            self.fields["reason"].queryset = StockMovementReason.objects.for_tenant(tenant)


class VarianceEntrySerializer(serializers.Serializer):
    product_id = serializers.CharField()
    book_quantity = serializers.CharField()
    counted_quantity = serializers.CharField()
    variance = serializers.CharField()


class VarianceReportSerializer(serializers.Serializer):
    count_id = serializers.CharField()
    entries = VarianceEntrySerializer(many=True)
    total_positive = serializers.CharField()
    total_negative = serializers.CharField()
    has_variance = serializers.BooleanField()