# apps/suppliers/api/serializers/document.py

from rest_framework import serializers

from apps.suppliers.api.serializers.base import SupplierSoftDeleteSerializer, SupplierTimestampedSerializer
from apps.suppliers.constants import (
    SUPPLIER_DOCUMENT_FILE_NAME_MAX_LENGTH,
    SUPPLIER_DOCUMENT_TITLE_MAX_LENGTH,
    SupplierDocumentStatus,
    SupplierDocumentType,
)
from apps.suppliers.models import SupplierDocument

__all__ = [
    "SupplierDocumentCreateSerializer",
    "SupplierDocumentDetailSerializer",
    "SupplierDocumentListSerializer",
    "SupplierDocumentRejectSerializer",
    "SupplierDocumentReplaceSerializer",
    "SupplierDocumentUpdateSerializer",
]


class SupplierDocumentCreateSerializer(serializers.Serializer):
    document_type = serializers.ChoiceField(choices=SupplierDocumentType.choices, required=False)
    title = serializers.CharField(max_length=SUPPLIER_DOCUMENT_TITLE_MAX_LENGTH)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    file = serializers.FileField()
    file_name = serializers.CharField(max_length=SUPPLIER_DOCUMENT_FILE_NAME_MAX_LENGTH, required=False, allow_blank=True)
    expires_at = serializers.DateField(required=False, allow_null=True)
    metadata = serializers.DictField(required=False)


class SupplierDocumentUpdateSerializer(serializers.Serializer):
    document_type = serializers.ChoiceField(choices=SupplierDocumentType.choices, required=False)
    title = serializers.CharField(max_length=SUPPLIER_DOCUMENT_TITLE_MAX_LENGTH, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    expires_at = serializers.DateField(required=False, allow_null=True)
    metadata = serializers.DictField(required=False)


class SupplierDocumentReplaceSerializer(serializers.Serializer):
    file = serializers.FileField()
    title = serializers.CharField(max_length=SUPPLIER_DOCUMENT_TITLE_MAX_LENGTH, required=False)
    document_type = serializers.ChoiceField(choices=SupplierDocumentType.choices, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    expires_at = serializers.DateField(required=False, allow_null=True)


class SupplierDocumentRejectSerializer(serializers.Serializer):
    reason = serializers.CharField()


class SupplierDocumentListSerializer(SupplierTimestampedSerializer):
    class Meta:
        model = SupplierDocument
        fields = ("id", "tenant_id", "supplier_id", "document_type", "status", "title", "file_name", "file_extension", "size_bytes", "is_verified", "expires_at", "version", "created_at", "updated_at")
        read_only_fields = fields


class SupplierDocumentDetailSerializer(SupplierSoftDeleteSerializer):
    class Meta:
        model = SupplierDocument
        fields = (
            "id",
            "tenant_id",
            "supplier_id",
            "document_type",
            "status",
            "title",
            "description",
            "file",
            "file_name",
            "file_extension",
            "mime_type",
            "size_bytes",
            "checksum",
            "version",
            "replaces_id",
            "expires_at",
            "is_verified",
            "verified_at",
            "verified_by_id",
            "rejection_reason",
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