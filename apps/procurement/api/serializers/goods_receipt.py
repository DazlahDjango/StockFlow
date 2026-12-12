from rest_framework import serializers

from apps.procurement.api.serializers.goods_receipt_line import GoodsReceiptLineSerializer
from apps.procurement.models import GoodsReceipt
from apps.procurement.validators import validate_receipt_note, validate_supplier_reference, validate_tracking_number


class GoodsReceiptListSerializer(serializers.ModelSerializer):
    line_count = serializers.IntegerField(read_only=True)
    total_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, read_only=True)

    class Meta:
        model = GoodsReceipt
        fields = (
            "id",
            "reference",
            "status",
            "purchase_order",
            "supplier",
            "warehouse",
            "tracking_number",
            "line_count",
            "total_quantity",
            "received_at",
            "posted_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class GoodsReceiptSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    reference = serializers.CharField(required=False, allow_blank=True)
    lines = GoodsReceiptLineSerializer(many=True, required=False)
    supplier_reference = serializers.CharField(max_length=128, required=False, allow_blank=True, validators=[validate_supplier_reference])
    tracking_number = serializers.CharField(max_length=128, required=False, allow_blank=True, validators=[validate_tracking_number])
    notes = serializers.CharField(required=False, allow_blank=True, validators=[validate_receipt_note])

    class Meta:
        model = GoodsReceipt
        fields = (
            "id",
            "reference",
            "status",
            "purchase_order",
            "supplier",
            "warehouse",
            "received_by",
            "posted_by",
            "supplier_reference",
            "tracking_number",
            "notes",
            "external_reference",
            "received_at",
            "posted_at",
            "cancelled_at",
            "reversed_at",
            "lines",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "status",
            "received_by",
            "posted_by",
            "received_at",
            "posted_at",
            "cancelled_at",
            "reversed_at",
            "created_at",
            "updated_at",
        )