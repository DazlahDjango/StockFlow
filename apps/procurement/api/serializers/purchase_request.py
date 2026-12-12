from rest_framework import serializers

from apps.procurement.api.serializers.purchase_request_line import PurchaseRequestLineSerializer
from apps.procurement.models import PurchaseRequest
from apps.procurement.validators import validate_currency_code, validate_order_note


class PurchaseRequestListSerializer(serializers.ModelSerializer):
    line_count = serializers.IntegerField(read_only=True)
    total_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, read_only=True)
    estimated_total = serializers.DecimalField(max_digits=20, decimal_places=4, read_only=True)
    pending_approval_count = serializers.IntegerField(read_only=True)
    approved_approval_count = serializers.IntegerField(read_only=True)
    rejected_approval_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = PurchaseRequest
        fields = (
            "id",
            "reference",
            "title",
            "status",
            "warehouse",
            "preferred_supplier",
            "currency",
            "line_count",
            "total_quantity",
            "estimated_total",
            "pending_approval_count",
            "approved_approval_count",
            "rejected_approval_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class PurchaseRequestSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    reference = serializers.CharField(required=False, allow_blank=True)
    lines = PurchaseRequestLineSerializer(many=True, required=False)
    currency = serializers.CharField(max_length=8, required=False, allow_blank=True, validators=[validate_currency_code])
    notes = serializers.CharField(required=False, allow_blank=True, validators=[validate_order_note])

    class Meta:
        model = PurchaseRequest
        fields = (
            "id",
            "reference",
            "title",
            "status",
            "requested_by",
            "warehouse",
            "preferred_supplier",
            "currency",
            "notes",
            "external_reference",
            "submitted_at",
            "decided_at",
            "cancelled_at",
            "converted_at",
            "closed_at",
            "converted_order",
            "lines",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "status",
            "submitted_at",
            "decided_at",
            "cancelled_at",
            "converted_at",
            "closed_at",
            "converted_order",
            "created_at",
            "updated_at",
        )