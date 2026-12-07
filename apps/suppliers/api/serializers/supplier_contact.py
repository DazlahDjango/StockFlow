# apps/suppliers/api/serializers/contact.py

from rest_framework import serializers

from apps.suppliers.api.serializers.base import SupplierSoftDeleteSerializer, SupplierTimestampedSerializer
from apps.suppliers.constants import (
    SUPPLIER_CONTACT_DEPARTMENT_MAX_LENGTH,
    SUPPLIER_CONTACT_EMAIL_MAX_LENGTH,
    SUPPLIER_CONTACT_MOBILE_MAX_LENGTH,
    SUPPLIER_CONTACT_NAME_MAX_LENGTH,
    SUPPLIER_CONTACT_NOTES_MAX_LENGTH,
    SUPPLIER_CONTACT_PHONE_MAX_LENGTH,
    SUPPLIER_CONTACT_TITLE_MAX_LENGTH,
    SupplierContactRole,
)
from apps.suppliers.models import SupplierContact

__all__ = [
    "SupplierContactCreateSerializer",
    "SupplierContactDetailSerializer",
    "SupplierContactListSerializer",
    "SupplierContactUpdateSerializer",
]


class SupplierContactCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=SUPPLIER_CONTACT_NAME_MAX_LENGTH)
    title = serializers.CharField(max_length=SUPPLIER_CONTACT_TITLE_MAX_LENGTH, required=False, allow_blank=True, default="")
    department = serializers.CharField(max_length=SUPPLIER_CONTACT_DEPARTMENT_MAX_LENGTH, required=False, allow_blank=True, default="")
    role = serializers.ChoiceField(choices=SupplierContactRole.choices, required=False)
    email = serializers.EmailField(max_length=SUPPLIER_CONTACT_EMAIL_MAX_LENGTH, required=False, allow_blank=True, default="")
    phone = serializers.CharField(max_length=SUPPLIER_CONTACT_PHONE_MAX_LENGTH, required=False, allow_blank=True, default="")
    mobile = serializers.CharField(max_length=SUPPLIER_CONTACT_MOBILE_MAX_LENGTH, required=False, allow_blank=True, default="")
    notes = serializers.CharField(max_length=SUPPLIER_CONTACT_NOTES_MAX_LENGTH, required=False, allow_blank=True, default="")
    is_primary = serializers.BooleanField(required=False)
    receives_notifications = serializers.BooleanField(required=False)
    metadata = serializers.DictField(required=False)


class SupplierContactUpdateSerializer(SupplierContactCreateSerializer):
    name = serializers.CharField(max_length=SUPPLIER_CONTACT_NAME_MAX_LENGTH, required=False)


class SupplierContactListSerializer(SupplierTimestampedSerializer):
    class Meta:
        model = SupplierContact
        fields = ("id", "tenant_id", "supplier_id", "name", "title", "role", "email", "phone", "mobile", "is_primary", "created_at", "updated_at")
        read_only_fields = fields


class SupplierContactDetailSerializer(SupplierSoftDeleteSerializer):
    class Meta:
        model = SupplierContact
        fields = (
            "id",
            "tenant_id",
            "supplier_id",
            "name",
            "title",
            "department",
            "role",
            "email",
            "phone",
            "mobile",
            "notes",
            "is_primary",
            "receives_notifications",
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