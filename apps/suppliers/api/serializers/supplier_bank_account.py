# apps/suppliers/api/serializers/bank_account.py

from rest_framework import serializers

from apps.suppliers.api.serializers.base import SupplierSoftDeleteSerializer, SupplierTimestampedSerializer
from apps.suppliers.constants import (
    SUPPLIER_BANK_ACCOUNT_HOLDER_MAX_LENGTH,
    SUPPLIER_BANK_ACCOUNT_NAME_MAX_LENGTH,
    SUPPLIER_BANK_ACCOUNT_NUMBER_MAX_LENGTH,
    SUPPLIER_BANK_BRANCH_MAX_LENGTH,
    SUPPLIER_BANK_CURRENCY_MAX_LENGTH,
    SUPPLIER_BANK_IBAN_MAX_LENGTH,
    SUPPLIER_BANK_NAME_MAX_LENGTH,
    SUPPLIER_BANK_ROUTING_MAX_LENGTH,
    SUPPLIER_BANK_SWIFT_MAX_LENGTH,
    SupplierBankAccountType,
)
from apps.suppliers.models import SupplierBankAccount
from apps.suppliers.validators import mask_sensitive_value

__all__ = [
    "SupplierBankAccountCreateSerializer",
    "SupplierBankAccountDetailSerializer",
    "SupplierBankAccountListSerializer",
    "SupplierBankAccountSensitiveSerializer",
    "SupplierBankAccountUpdateSerializer",
]


class SupplierBankAccountCreateSerializer(serializers.Serializer):
    account_type = serializers.ChoiceField(choices=SupplierBankAccountType.choices, required=False)
    account_name = serializers.CharField(max_length=SUPPLIER_BANK_ACCOUNT_NAME_MAX_LENGTH)
    account_holder = serializers.CharField(max_length=SUPPLIER_BANK_ACCOUNT_HOLDER_MAX_LENGTH)
    account_number = serializers.CharField(max_length=SUPPLIER_BANK_ACCOUNT_NUMBER_MAX_LENGTH)
    bank_name = serializers.CharField(max_length=SUPPLIER_BANK_NAME_MAX_LENGTH, required=False, allow_blank=True, default="")
    branch = serializers.CharField(max_length=SUPPLIER_BANK_BRANCH_MAX_LENGTH, required=False, allow_blank=True, default="")
    swift = serializers.CharField(max_length=SUPPLIER_BANK_SWIFT_MAX_LENGTH, required=False, allow_blank=True, default="")
    iban = serializers.CharField(max_length=SUPPLIER_BANK_IBAN_MAX_LENGTH, required=False, allow_blank=True, default="")
    routing = serializers.CharField(max_length=SUPPLIER_BANK_ROUTING_MAX_LENGTH, required=False, allow_blank=True, default="")
    currency = serializers.CharField(max_length=SUPPLIER_BANK_CURRENCY_MAX_LENGTH)
    is_primary = serializers.BooleanField(required=False)
    metadata = serializers.DictField(required=False)


class SupplierBankAccountUpdateSerializer(SupplierBankAccountCreateSerializer):
    account_name = serializers.CharField(max_length=SUPPLIER_BANK_ACCOUNT_NAME_MAX_LENGTH, required=False)
    account_holder = serializers.CharField(max_length=SUPPLIER_BANK_ACCOUNT_HOLDER_MAX_LENGTH, required=False)
    account_number = serializers.CharField(max_length=SUPPLIER_BANK_ACCOUNT_NUMBER_MAX_LENGTH, required=False)
    currency = serializers.CharField(max_length=SUPPLIER_BANK_CURRENCY_MAX_LENGTH, required=False)


class SupplierBankAccountListSerializer(SupplierTimestampedSerializer):
    masked_number = serializers.CharField(read_only=True)

    class Meta:
        model = SupplierBankAccount
        fields = ("id", "tenant_id", "supplier_id", "account_type", "account_name", "account_holder", "masked_number", "bank_name", "currency", "is_primary", "is_verified", "created_at", "updated_at")
        read_only_fields = fields


class SupplierBankAccountDetailSerializer(SupplierSoftDeleteSerializer):
    masked_number = serializers.CharField(read_only=True)
    masked_iban = serializers.CharField(read_only=True)

    class Meta:
        model = SupplierBankAccount
        fields = (
            "id",
            "tenant_id",
            "supplier_id",
            "account_type",
            "account_name",
            "account_holder",
            "account_number",
            "masked_number",
            "bank_name",
            "branch",
            "swift",
            "iban",
            "masked_iban",
            "routing",
            "currency",
            "is_primary",
            "is_verified",
            "verified_at",
            "verified_by_id",
            "metadata",
            "created_by_id",
            "updated_by_id",
            "created_at",
            "updated_at",
            "is_deleted",
            "deleted_at",
            "deleted_by_id",
        )
        read_only_fields = tuple(
            field
            for field in fields
            if field not in {"account_number", "iban", "swift", "routing"}
        )
        extra_kwargs = {
            "account_number": {"write_only": True},
            "iban": {"write_only": True},
            "swift": {"write_only": True},
            "routing": {"write_only": True},
        }


class SupplierBankAccountSensitiveSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierBankAccount
        fields = ("id", "supplier_id", "account_number", "iban", "swift", "routing", "is_verified", "verified_at")
        read_only_fields = fields