# apps/suppliers/api/serializers/category.py

from rest_framework import serializers

from apps.suppliers.api.serializers.base import SupplierSoftDeleteSerializer, SupplierTimestampedSerializer
from apps.suppliers.constants import (
    SUPPLIER_CATEGORY_DESCRIPTION_MAX_LENGTH,
    SUPPLIER_CATEGORY_NAME_MAX_LENGTH,
    SUPPLIER_CATEGORY_SLUG_MAX_LENGTH,
)
from apps.suppliers.models import SupplierCategory

__all__ = [
    "SupplierCategoryCreateSerializer",
    "SupplierCategoryDetailSerializer",
    "SupplierCategoryListSerializer",
    "SupplierCategoryMoveSerializer",
    "SupplierCategoryTreeSerializer",
    "SupplierCategoryUpdateSerializer",
]


class SupplierCategoryCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=SUPPLIER_CATEGORY_NAME_MAX_LENGTH)
    slug = serializers.CharField(max_length=SUPPLIER_CATEGORY_SLUG_MAX_LENGTH, required=False, allow_blank=True)
    description = serializers.CharField(max_length=SUPPLIER_CATEGORY_DESCRIPTION_MAX_LENGTH, required=False, allow_blank=True, default="")
    parent_id = serializers.UUIDField(required=False, allow_null=True)
    is_active = serializers.BooleanField(required=False)
    sort_order = serializers.IntegerField(required=False, min_value=0)


class SupplierCategoryUpdateSerializer(SupplierCategoryCreateSerializer):
    name = serializers.CharField(max_length=SUPPLIER_CATEGORY_NAME_MAX_LENGTH, required=False)


class SupplierCategoryMoveSerializer(serializers.Serializer):
    parent_id = serializers.UUIDField(required=False, allow_null=True)


class SupplierCategoryListSerializer(SupplierTimestampedSerializer):
    class Meta:
        model = SupplierCategory
        fields = ("id", "tenant_id", "name", "slug", "parent_id", "is_active", "sort_order", "created_at", "updated_at")
        read_only_fields = fields


class SupplierCategoryDetailSerializer(SupplierSoftDeleteSerializer):
    class Meta:
        model = SupplierCategory
        fields = (
            "id",
            "tenant_id",
            "name",
            "slug",
            "description",
            "parent_id",
            "is_active",
            "sort_order",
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


class SupplierCategoryTreeSerializer(serializers.Serializer):
    category = SupplierCategoryDetailSerializer()
    children = serializers.ListField(child=serializers.DictField())