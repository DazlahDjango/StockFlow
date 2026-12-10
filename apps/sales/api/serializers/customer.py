# apps/sales/api/serializers/customer.py

from rest_framework import serializers

from apps.sales.api.serializers.base import ActorContextMixin, TenantScopedSerializerMixin
from apps.sales.constants import (
    CustomerStatus,
    CustomerTier,
    CustomerType,
    PaymentTerms,
)
from apps.sales.models import Customer

__all__ = [
    "CustomerListSerializer",
    "CustomerDetailSerializer",
    "CustomerCreateSerializer",
    "CustomerUpdateSerializer",
    "CustomerBlacklistSerializer",
    "CustomerStatusChangeSerializer",
]


class CustomerListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = (
            "id",
            "customer_number",
            "name",
            "company_name",
            "customer_type",
            "tier",
            "status",
            "email",
            "phone",
            "currency",
            "credit_limit",
            "credit_used",
            "sales_rep_id",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class CustomerDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = (
            "id",
            "tenant_id",
            "customer_number",
            "external_reference",
            "name",
            "company_name",
            "customer_type",
            "tier",
            "status",
            "email",
            "phone",
            "website",
            "tax_identifier",
            "registration_number",
            "payment_terms",
            "currency",
            "credit_limit",
            "credit_used",
            "discount_percent",
            "sales_rep_id",
            "parent_customer_id",
            "notes",
            "tags",
            "metadata",
            "blacklisted_reason",
            "blacklisted_at",
            "blacklisted_by_id",
            "first_order_at",
            "last_order_at",
            "created_at",
            "updated_at",
            "created_by_id",
            "updated_by_id",
        )
        read_only_fields = fields


class CustomerCreateSerializer(ActorContextMixin, serializers.Serializer):
    name = serializers.CharField(max_length=255)
    company_name = serializers.CharField(required=False, allow_blank=True, max_length=255)
    customer_type = serializers.ChoiceField(choices=CustomerType.choices, required=False, default=CustomerType.INDIVIDUAL)
    tier = serializers.ChoiceField(choices=CustomerTier.choices, required=False, default=CustomerTier.STANDARD)
    payment_terms = serializers.ChoiceField(choices=PaymentTerms.choices, required=False, default=PaymentTerms.NET_30)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True, max_length=32)
    website = serializers.CharField(required=False, allow_blank=True, max_length=500)
    currency = serializers.CharField(required=False, allow_blank=False, max_length=3, default="USD")
    credit_limit = serializers.DecimalField(max_digits=18, decimal_places=2, required=False)
    discount_percent = serializers.DecimalField(max_digits=6, decimal_places=2, required=False)
    tax_identifier = serializers.CharField(required=False, allow_blank=True, max_length=64)
    registration_number = serializers.CharField(required=False, allow_blank=True, max_length=64)
    sales_rep_id = serializers.UUIDField(required=False, allow_null=True)
    parent_customer_id = serializers.IntegerField(required=False, allow_null=True)
    external_reference = serializers.CharField(required=False, allow_blank=True, max_length=128)
    notes = serializers.CharField(required=False, allow_blank=True)
    tags = serializers.ListField(child=serializers.CharField(max_length=64), required=False)
    metadata = serializers.DictField(required=False)
    customer_number = serializers.CharField(required=False, allow_blank=True, max_length=64)

    def validate_currency(self, value):
        return (value or "USD").upper()

    def create(self, validated_data):
        from apps.sales.services.customer.customer_management import CustomerManagementService
        actor = self.get_actor()
        if actor is None:
            raise serializers.ValidationError("Authenticated actor is required.")
        request = self.context.get("request")
        return CustomerManagementService.create_customer(
            actor=actor,
            name=validated_data.get("name"),
            request=request,
            email=validated_data.get("email"),
            phone=validated_data.get("phone"),
            website=validated_data.get("website"),
            customer_type=validated_data.get("customer_type"),
            tier=validated_data.get("tier"),
            payment_terms=validated_data.get("payment_terms"),
            currency=validated_data.get("currency"),
            credit_limit=validated_data.get("credit_limit"),
            discount_percent=validated_data.get("discount_percent"),
            tax_identifier=validated_data.get("tax_identifier"),
            registration_number=validated_data.get("registration_number"),
            company_name=validated_data.get("company_name"),
            sales_rep_id=validated_data.get("sales_rep_id"),
            parent_customer_id=validated_data.get("parent_customer_id"),
            external_reference=validated_data.get("external_reference"),
            notes=validated_data.get("notes"),
            tags=validated_data.get("tags"),
            metadata=validated_data.get("metadata"),
            customer_number=validated_data.get("customer_number"),
        )


class CustomerUpdateSerializer(ActorContextMixin, serializers.Serializer):
    name = serializers.CharField(required=False, max_length=255)
    company_name = serializers.CharField(required=False, allow_blank=True, max_length=255)
    customer_type = serializers.ChoiceField(choices=CustomerType.choices, required=False)
    tier = serializers.ChoiceField(choices=CustomerTier.choices, required=False)
    payment_terms = serializers.ChoiceField(choices=PaymentTerms.choices, required=False)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True, max_length=32)
    website = serializers.CharField(required=False, allow_blank=True, max_length=500)
    currency = serializers.CharField(required=False, max_length=3)
    credit_limit = serializers.DecimalField(max_digits=18, decimal_places=2, required=False)
    discount_percent = serializers.DecimalField(max_digits=6, decimal_places=2, required=False)
    tax_identifier = serializers.CharField(required=False, allow_blank=True, max_length=64)
    registration_number = serializers.CharField(required=False, allow_blank=True, max_length=64)
    sales_rep_id = serializers.UUIDField(required=False, allow_null=True)
    external_reference = serializers.CharField(required=False, allow_blank=True, max_length=128)
    notes = serializers.CharField(required=False, allow_blank=True)
    tags = serializers.ListField(child=serializers.CharField(max_length=64), required=False)
    metadata = serializers.DictField(required=False)

    def update(self, instance, validated_data):
        from apps.sales.services.customer.customer_management import CustomerManagementService
        actor = self.get_actor()
        if actor is None:
            raise serializers.ValidationError("Authenticated actor is required.")
        request = self.context.get("request")
        return CustomerManagementService.update_customer(actor=actor, customer=instance, request=request, **validated_data)


class CustomerBlacklistSerializer(serializers.Serializer):
    reason = serializers.CharField()


class CustomerStatusChangeSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=CustomerStatus.choices)
    reason = serializers.CharField(required=False, allow_blank=True, max_length=500)