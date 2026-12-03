# apps/catalog/api/serializers/category.py

from rest_framework import serializers

from apps.catalog.constants import CATALOG_DEFAULT_CATEGORY_DEPTH, CatalogStatus
from apps.catalog.models import Category
from apps.catalog.validators import validate_catalog_name, validate_catalog_slug

__all__ = ["CategoryCreateSerializer", "CategoryUpdateSerializer", "CategoryListSerializer", "CategoryDetailSerializer"]


class CategoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
            "parent",
            "path",
            "depth",
            "status",
            "display_order",
            "is_featured",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class CategoryDetailSerializer(serializers.ModelSerializer):
    children_count = serializers.IntegerField(read_only=True)
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
            "description",
            "parent",
            "path",
            "depth",
            "status",
            "display_order",
            "is_featured",
            "metadata",
            "children_count",
            "product_count",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        )
        read_only_fields = fields


class CategoryCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, validators=[validate_catalog_name])
    slug = serializers.CharField(max_length=128, required=False, allow_blank=False, validators=[validate_catalog_slug])
    description = serializers.CharField(required=False, allow_blank=True, default="")
    parent = serializers.IntegerField(required=False, allow_null=True)
    status = serializers.ChoiceField(choices=CatalogStatus.choices, required=False, default=CatalogStatus.DRAFT)
    display_order = serializers.IntegerField(required=False, min_value=0, default=0)
    is_featured = serializers.BooleanField(required=False, default=False)
    metadata = serializers.JSONField(required=False, allow_null=True)

    def validate_parent(self, value):
        if value is None:
            return None
        from apps.catalog.models import Category
        tenant = self.context.get("tenant")
        if tenant is None:
            raise serializers.ValidationError("Tenant context is required.")
        parent = Category.objects.for_tenant(tenant).filter(pk=value).first()
        if parent is None:
            raise serializers.ValidationError("Parent category not found in this tenant.")
        return parent


class CategoryUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False, validators=[validate_catalog_name])
    slug = serializers.CharField(max_length=128, required=False, validators=[validate_catalog_slug])
    description = serializers.CharField(required=False, allow_blank=True)
    parent = serializers.IntegerField(required=False, allow_null=True)
    status = serializers.ChoiceField(choices=CatalogStatus.choices, required=False)
    display_order = serializers.IntegerField(required=False, min_value=0)
    is_featured = serializers.BooleanField(required=False)
    metadata = serializers.JSONField(required=False, allow_null=True)

    def validate_parent(self, value):
        if value is None:
            return None
        from apps.catalog.models import Category
        tenant = self.context.get("tenant")
        if tenant is None:
            raise serializers.ValidationError("Tenant context is required.")
        parent = Category.objects.for_tenant(tenant).filter(pk=value).first()
        if parent is None:
            raise serializers.ValidationError("Parent category not found in this tenant.")
        return parent