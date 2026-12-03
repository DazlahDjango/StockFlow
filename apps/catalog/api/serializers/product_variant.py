# apps/catalog/api/serializers/product_variant.py

from rest_framework import serializers

from apps.catalog.constants import CATALOG_DEFAULT_VARIANT_STATUS, VariantStatus
from apps.catalog.models import ProductVariant
from apps.catalog.validators import (
    validate_catalog_barcode,
    validate_catalog_name,
    validate_catalog_sku,
    validate_non_negative_decimal,
)

__all__ = ["ProductVariantCreateSerializer", "ProductVariantUpdateSerializer", "ProductVariantListSerializer", "ProductVariantDetailSerializer"]


class ProductVariantListSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source="product.sku", read_only=True)

    class Meta:
        model = ProductVariant
        fields = (
            "id",
            "product",
            "product_sku",
            "name",
            "sku",
            "barcode",
            "status",
            "is_default",
            "is_stock_tracked",
            "cost_price",
            "sell_price",
            "display_order",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ProductVariantDetailSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source="product.sku", read_only=True)

    class Meta:
        model = ProductVariant
        fields = (
            "id",
            "product",
            "product_sku",
            "name",
            "sku",
            "barcode",
            "status",
            "is_default",
            "is_stock_tracked",
            "cost_price",
            "sell_price",
            "weight",
            "length",
            "width",
            "height",
            "display_order",
            "attributes",
            "metadata",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        )
        read_only_fields = fields


class ProductVariantCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, validators=[validate_catalog_name])
    sku = serializers.CharField(max_length=64, validators=[validate_catalog_sku])
    barcode = serializers.CharField(max_length=64, required=False, allow_blank=True, default="", validators=[validate_catalog_barcode])
    status = serializers.ChoiceField(choices=VariantStatus.choices, required=False, default=CATALOG_DEFAULT_VARIANT_STATUS)
    is_default = serializers.BooleanField(required=False, default=False)
    is_stock_tracked = serializers.BooleanField(required=False)
    cost_price = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    sell_price = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    weight = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    length = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    width = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    height = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    display_order = serializers.IntegerField(required=False, min_value=0, default=0)
    attributes = serializers.JSONField(required=False, allow_null=True)
    metadata = serializers.JSONField(required=False, allow_null=True)


class ProductVariantUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False, validators=[validate_catalog_name])
    sku = serializers.CharField(max_length=64, required=False, validators=[validate_catalog_sku])
    barcode = serializers.CharField(max_length=64, required=False, allow_blank=True, validators=[validate_catalog_barcode])
    status = serializers.ChoiceField(choices=VariantStatus.choices, required=False)
    is_default = serializers.BooleanField(required=False)
    is_stock_tracked = serializers.BooleanField(required=False)
    cost_price = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    sell_price = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    weight = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    length = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    width = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    height = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    display_order = serializers.IntegerField(required=False, min_value=0)
    attributes = serializers.JSONField(required=False, allow_null=True)
    metadata = serializers.JSONField(required=False, allow_null=True)