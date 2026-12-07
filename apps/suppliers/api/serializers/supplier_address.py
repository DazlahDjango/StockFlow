# apps/suppliers/api/serializers/address.py

from rest_framework import serializers

from apps.suppliers.api.serializers.base import SupplierSoftDeleteSerializer, SupplierTimestampedSerializer
from apps.suppliers.constants import (
    SUPPLIER_ADDRESS_CITY_MAX_LENGTH,
    SUPPLIER_ADDRESS_COUNTRY_MAX_LENGTH,
    SUPPLIER_ADDRESS_LABEL_MAX_LENGTH,
    SUPPLIER_ADDRESS_LINE_MAX_LENGTH,
    SUPPLIER_ADDRESS_PHONE_MAX_LENGTH,
    SUPPLIER_ADDRESS_POSTAL_CODE_MAX_LENGTH,
    SUPPLIER_ADDRESS_STATE_MAX_LENGTH,
    SupplierAddressType,
)
from apps.suppliers.models import SupplierAddress

__all__ = [
    "SupplierAddressCreateSerializer",
    "SupplierAddressDetailSerializer",
    "SupplierAddressListSerializer",
    "SupplierAddressUpdateSerializer",
]


class SupplierAddressCreateSerializer(serializers.Serializer):
    address_type = serializers.ChoiceField(choices=SupplierAddressType.choices, required=False)
    label = serializers.CharField(max_length=SUPPLIER_ADDRESS_LABEL_MAX_LENGTH, required=False, allow_blank=True, default="")
    line1 = serializers.CharField(max_length=SUPPLIER_ADDRESS_LINE_MAX_LENGTH)
    line2 = serializers.CharField(max_length=SUPPLIER_ADDRESS_LINE_MAX_LENGTH, required=False, allow_blank=True, default="")
    city = serializers.CharField(max_length=SUPPLIER_ADDRESS_CITY_MAX_LENGTH)
    state = serializers.CharField(max_length=SUPPLIER_ADDRESS_STATE_MAX_LENGTH, required=False, allow_blank=True, default="")
    postal_code = serializers.CharField(max_length=SUPPLIER_ADDRESS_POSTAL_CODE_MAX_LENGTH, required=False, allow_blank=True, default="")
    country = serializers.CharField(max_length=SUPPLIER_ADDRESS_COUNTRY_MAX_LENGTH)
    phone = serializers.CharField(max_length=SUPPLIER_ADDRESS_PHONE_MAX_LENGTH, required=False, allow_blank=True, default="")
    is_default = serializers.BooleanField(required=False)
    metadata = serializers.DictField(required=False)


class SupplierAddressUpdateSerializer(SupplierAddressCreateSerializer):
    line1 = serializers.CharField(max_length=SUPPLIER_ADDRESS_LINE_MAX_LENGTH, required=False)
    city = serializers.CharField(max_length=SUPPLIER_ADDRESS_CITY_MAX_LENGTH, required=False)
    country = serializers.CharField(max_length=SUPPLIER_ADDRESS_COUNTRY_MAX_LENGTH, required=False)


class SupplierAddressListSerializer(SupplierTimestampedSerializer):
    class Meta:
        model = SupplierAddress
        fields = ("id", "tenant_id", "supplier_id", "address_type", "label", "line1", "line2", "city", "state", "postal_code", "country", "is_default", "created_at", "updated_at")
        read_only_fields = fields


class SupplierAddressDetailSerializer(SupplierSoftDeleteSerializer):
    formatted = serializers.CharField(read_only=True)

    class Meta:
        model = SupplierAddress
        fields = (
            "id",
            "tenant_id",
            "supplier_id",
            "address_type",
            "label",
            "line1",
            "line2",
            "city",
            "state",
            "postal_code",
            "country",
            "phone",
            "is_default",
            "formatted",
            "metadata",
            "created_by_id",
            "updated_by_id",
            "created_at",
            "updated_at",
            "is_deleted",
            "deleted_at",
            "deleted_by_id",
        )
        read_only_fields = fields