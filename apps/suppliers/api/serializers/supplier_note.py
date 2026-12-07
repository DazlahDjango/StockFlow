# apps/suppliers/api/serializers/note.py

from rest_framework import serializers

from apps.suppliers.api.serializers.base import SupplierSoftDeleteSerializer, SupplierTimestampedSerializer
from apps.suppliers.constants import (
    SUPPLIER_NOTE_BODY_MAX_LENGTH,
    SUPPLIER_NOTE_TITLE_MAX_LENGTH,
    SupplierNoteVisibility,
)
from apps.suppliers.models import SupplierNote

__all__ = [
    "SupplierNoteCreateSerializer",
    "SupplierNoteDetailSerializer",
    "SupplierNoteListSerializer",
    "SupplierNoteUpdateSerializer",
    "SupplierNoteVisibilitySerializer",
]


class SupplierNoteCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=SUPPLIER_NOTE_TITLE_MAX_LENGTH)
    body = serializers.CharField(max_length=SUPPLIER_NOTE_BODY_MAX_LENGTH)
    visibility = serializers.ChoiceField(choices=SupplierNoteVisibility.choices, required=False)
    is_pinned = serializers.BooleanField(required=False)
    metadata = serializers.DictField(required=False)


class SupplierNoteUpdateSerializer(SupplierNoteCreateSerializer):
    title = serializers.CharField(max_length=SUPPLIER_NOTE_TITLE_MAX_LENGTH, required=False)
    body = serializers.CharField(max_length=SUPPLIER_NOTE_BODY_MAX_LENGTH, required=False)


class SupplierNoteVisibilitySerializer(serializers.Serializer):
    visibility = serializers.ChoiceField(choices=SupplierNoteVisibility.choices)


class SupplierNoteListSerializer(SupplierTimestampedSerializer):
    class Meta:
        model = SupplierNote
        fields = ("id", "tenant_id", "supplier_id", "title", "visibility", "is_pinned", "created_at", "updated_at")
        read_only_fields = fields


class SupplierNoteDetailSerializer(SupplierSoftDeleteSerializer):
    class Meta:
        model = SupplierNote
        fields = (
            "id",
            "tenant_id",
            "supplier_id",
            "title",
            "body",
            "visibility",
            "is_pinned",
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