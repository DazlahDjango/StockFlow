from rest_framework import serializers

from apps.procurement.api.serializers.purchase_order_line import PurchaseOrderLineSerializer
from apps.procurement.constants import PurchaseOrderPriority
from apps.procurement.models import PurchaseOrder
from apps.procurement.validators import validate_currency_code, validate_order_note, validate_supplier_reference, validate_tracking_number


class PurchaseOrderListSerializer(serializers.ModelSerializer):
    line_count = serializers.IntegerField(read_only=True)
    total_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, read_only=True)
    received_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, read_only=True)
    order_total = serializers.DecimalField(max_digits=20, decimal_places=4, read_only=True)
    receipt_count = serializers.IntegerField(read_only=True)
    pending_approval_count = serializers.IntegerField(read_only=True)
    approved_approval_count = serializers.IntegerField(read_only=True)
    rejected_approval_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = (
            "id",
            "reference",
            "status",
            "priority",
            "supplier",
            "destination_warehouse",
            "currency",
            "expected_delivery_date",
            "line_count",
            "total_quantity",
            "received_quantity",
            "order_total",
            "receipt_count",
            "pending_approval_count",
            "approved_approval_count",
            "rejected_approval_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class PurchaseOrderSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    reference = serializers.CharField(required=False, allow_blank=True)
    priority = serializers.ChoiceField(choices=PurchaseOrderPriority.choices, required=False)
    lines = PurchaseOrderLineSerializer(many=True, required=False)
    currency = serializers.CharField(max_length=8, required=False, allow_blank=True, validators=[validate_currency_code])
    supplier_reference = serializers.CharField(max_length=128, required=False, allow_blank=True, validators=[validate_supplier_reference])
    tracking_number = serializers.CharField(max_length=128, required=False, allow_blank=True, validators=[validate_tracking_number])
    notes = serializers.CharField(required=False, allow_blank=True, validators=[validate_order_note])

    class Meta:
        model = PurchaseOrder
        fields = (
            "id",
            "reference",
            "status",
            "priority",
            "supplier",
            "supplier_reference",
            "destination_warehouse",
            "source_request",
            "requested_by",
            "approved_by",
            "currency",
            "expected_delivery_date",
            "tracking_number",
            "notes",
            "external_reference",
            "submitted_at",
            "approved_at",
            "rejected_at",
            "cancelled_at",
            "closed_at",
            "lines",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "status",
            "approved_by",
            "submitted_at",
            "approved_at",
            "rejected_at",
            "cancelled_at",
            "closed_at",
            "created_at",
            "updated_at",
        )