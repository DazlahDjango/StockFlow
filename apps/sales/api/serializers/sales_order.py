# apps/sales/api/serializers/sales_order.py

from rest_framework import serializers

from apps.sales.api.serializers.base import ActorContextMixin, TenantScopedSerializerMixin
from apps.sales.api.serializers.sales_order_line import (
    SalesOrderLineCreateSerializer,
    SalesOrderLineListSerializer,
)
from apps.sales.constants import (
    ApprovalStatus,
    DiscountType,
    PaymentTerms,
    ReservationPolicy,
    SalesOrderPriority,
    SalesOrderSource,
    SalesOrderStatus,
    ShippingMethod,
    TaxMode,
)
from apps.sales.models import SalesOrder

__all__ = [
    "SalesOrderListSerializer",
    "SalesOrderDetailSerializer",
    "SalesOrderCreateSerializer",
    "SalesOrderUpdateSerializer",
    "SalesOrderCancelSerializer",
    "SalesOrderHoldSerializer",
    "SalesOrderApprovalDecisionSerializer",
]


class SalesOrderListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    customer_name_display = serializers.CharField(source="customer_name", read_only=True)

    class Meta:
        model = SalesOrder
        fields = (
            "id",
            "order_number",
            "external_reference",
            "customer_id",
            "customer_name",
            "customer_name_display",
            "warehouse_id",
            "status",
            "priority",
            "source",
            "approval_status",
            "currency",
            "subtotal",
            "discount_amount",
            "tax_amount",
            "shipping_amount",
            "total_amount",
            "balance_due",
            "total_ordered_quantity",
            "total_fulfilled_quantity",
            "total_dispatched_quantity",
            "expected_dispatch_at",
            "expires_at",
            "confirmed_at",
            "dispatched_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class SalesOrderDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    lines = SalesOrderLineListSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)

    class Meta:
        model = SalesOrder
        fields = (
            "id",
            "tenant_id",
            "order_number",
            "external_reference",
            "customer_id",
            "customer_name",
            "customer_email",
            "customer_phone",
            "warehouse_id",
            "status",
            "status_display",
            "priority",
            "priority_display",
            "source",
            "approval_status",
            "reservation_policy",
            "payment_terms",
            "shipping_method",
            "tax_mode",
            "discount_type",
            "currency",
            "exchange_rate",
            "subtotal",
            "discount_amount",
            "discount_percent",
            "tax_amount",
            "shipping_amount",
            "total_amount",
            "paid_amount",
            "balance_due",
            "total_ordered_quantity",
            "total_fulfilled_quantity",
            "total_dispatched_quantity",
            "total_returned_quantity",
            "expected_dispatch_at",
            "confirmed_at",
            "fulfilled_at",
            "dispatched_at",
            "completed_at",
            "cancelled_at",
            "expires_at",
            "cancellation_reason",
            "hold_reason",
            "shipping_address",
            "billing_address",
            "contact_info",
            "notes",
            "internal_notes",
            "tags",
            "metadata",
            "version",
            "approved_by_id",
            "approved_at",
            "assigned_to_id",
            "lines",
            "created_at",
            "updated_at",
            "created_by_id",
            "updated_by_id",
        )
        read_only_fields = fields


class SalesOrderCreateSerializer(ActorContextMixin, TenantScopedSerializerMixin, serializers.Serializer):
    customer_id = serializers.IntegerField(required=False, allow_null=True)
    warehouse_id = serializers.IntegerField(required=False, allow_null=True)
    external_reference = serializers.CharField(required=False, allow_blank=True, max_length=128)
    currency = serializers.CharField(required=False, allow_blank=False, max_length=3, default="USD")
    priority = serializers.ChoiceField(choices=SalesOrderPriority.choices, required=False, default=SalesOrderPriority.NORMAL)
    source = serializers.ChoiceField(choices=SalesOrderSource.choices, required=False, default=SalesOrderSource.MANUAL)
    reservation_policy = serializers.ChoiceField(choices=ReservationPolicy.choices, required=False, default=ReservationPolicy.ON_CONFIRM)
    payment_terms = serializers.ChoiceField(choices=PaymentTerms.choices, required=False, default=PaymentTerms.NET_30)
    shipping_method = serializers.ChoiceField(choices=ShippingMethod.choices, required=False, default=ShippingMethod.STANDARD)
    tax_mode = serializers.ChoiceField(choices=TaxMode.choices, required=False, default=TaxMode.EXCLUSIVE)
    discount_type = serializers.ChoiceField(choices=DiscountType.choices, required=False, default=DiscountType.NONE)
    discount_percent = serializers.DecimalField(max_digits=6, decimal_places=2, required=False)
    discount_amount = serializers.DecimalField(max_digits=18, decimal_places=2, required=False)
    shipping_amount = serializers.DecimalField(max_digits=18, decimal_places=2, required=False)
    expected_dispatch_at = serializers.DateTimeField(required=False, allow_null=True)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)
    shipping_address = serializers.DictField(required=False)
    billing_address = serializers.DictField(required=False)
    contact_info = serializers.DictField(required=False)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)
    internal_notes = serializers.CharField(required=False, allow_blank=True)
    tags = serializers.ListField(child=serializers.CharField(max_length=64), required=False)
    metadata = serializers.DictField(required=False)
    lines = SalesOrderLineCreateSerializer(many=True)
    idempotency_key = serializers.CharField(required=False, allow_blank=True, max_length=128)

    def validate_lines(self, value):
        if not value:
            raise serializers.ValidationError("At least one order line is required.")
        return value

    def validate_currency(self, value):
        if value is None:
            return "USD"
        return value.upper()

    def create(self, validated_data):
        from apps.sales.services.order.order_creation import OrderCreationService
        actor = self.get_actor()
        if actor is None:
            raise serializers.ValidationError("Authenticated actor is required.")
        request = self.context.get("request")
        return OrderCreationService.create_order(
            actor=actor,
            data=validated_data,
            request=request,
            customer_id=validated_data.get("customer_id"),
            warehouse_id=validated_data.get("warehouse_id"),
            external_reference=validated_data.get("external_reference"),
            currency=validated_data.get("currency"),
            priority=validated_data.get("priority"),
            source=validated_data.get("source"),
            payment_terms=validated_data.get("payment_terms"),
            shipping_method=validated_data.get("shipping_method"),
            tax_mode=validated_data.get("tax_mode"),
            discount_type=validated_data.get("discount_type"),
            discount_percent=validated_data.get("discount_percent"),
            discount_amount=validated_data.get("discount_amount"),
            shipping_amount=validated_data.get("shipping_amount"),
            expected_dispatch_at=validated_data.get("expected_dispatch_at"),
            expires_at=validated_data.get("expires_at"),
            shipping_address=validated_data.get("shipping_address"),
            billing_address=validated_data.get("billing_address"),
            contact_info=validated_data.get("contact_info"),
            notes=validated_data.get("notes"),
            internal_notes=validated_data.get("internal_notes"),
            tags=validated_data.get("tags"),
            metadata=validated_data.get("metadata"),
            lines=validated_data.get("lines"),
            idempotency_key=validated_data.get("idempotency_key"),
        )


class SalesOrderUpdateSerializer(ActorContextMixin, serializers.Serializer):
    external_reference = serializers.CharField(required=False, allow_blank=True, max_length=128)
    customer_id = serializers.IntegerField(required=False, allow_null=True)
    warehouse_id = serializers.IntegerField(required=False, allow_null=True)
    priority = serializers.ChoiceField(choices=SalesOrderPriority.choices, required=False)
    payment_terms = serializers.ChoiceField(choices=PaymentTerms.choices, required=False)
    shipping_method = serializers.ChoiceField(choices=ShippingMethod.choices, required=False)
    tax_mode = serializers.ChoiceField(choices=TaxMode.choices, required=False)
    expected_dispatch_at = serializers.DateTimeField(required=False, allow_null=True)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)
    shipping_address = serializers.DictField(required=False)
    billing_address = serializers.DictField(required=False)
    contact_info = serializers.DictField(required=False)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)
    internal_notes = serializers.CharField(required=False, allow_blank=True)
    tags = serializers.ListField(child=serializers.CharField(max_length=64), required=False)
    metadata = serializers.DictField(required=False)
    assigned_to_id = serializers.UUIDField(required=False, allow_null=True)

    def update(self, instance, validated_data):
        from apps.sales.services.sales_audit.sales_audit import SalesAudit
        from apps.sales.access.assertions import SalesAssertions
        from apps.sales.access.policies import SalesPolicyCode
        actor = self.get_actor()
        request = self.context.get("request")
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_EDIT)
        SalesAssertions.assert_order_in_tenant(actor, instance)
        before = {field.name: getattr(instance, field.name) for field in instance._meta.concrete_fields}
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.updated_by_id = getattr(actor, "user_id", None)
        instance.save()
        SalesAudit.record_order(order=instance, actor=getattr(actor, "user_id", None), event_code="sales.order_updated", before=before, request=request)
        return instance


class SalesOrderCancelSerializer(serializers.Serializer):
    reason = serializers.CharField()
    reason_details = serializers.CharField(required=False, allow_blank=True, max_length=500)
    release_reservations = serializers.BooleanField(required=False, default=True)
    restock_dispatched = serializers.BooleanField(required=False, default=False)

    def validate(self, attrs):
        if attrs["reason"] == "other" and not attrs.get("reason_details"):
            raise serializers.ValidationError({"reason_details": "Detailed reason is required for 'other'."})
        return attrs


class SalesOrderHoldSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, max_length=500)


class SalesOrderApprovalDecisionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=("approve", "reject", "escalate", "withdraw"))
    notes = serializers.CharField(required=False, allow_blank=True, max_length=2000)
    reason = serializers.CharField(required=False, allow_blank=True, max_length=500)

    def validate(self, attrs):
        if attrs["action"] == "reject" and not attrs.get("reason"):
            raise serializers.ValidationError({"reason": "A rejection reason is required."})
        return attrs