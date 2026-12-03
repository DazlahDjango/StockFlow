# apps/catalog/api/serializers/product.py

from rest_framework import serializers

from apps.catalog.constants import (
    CATALOG_DEFAULT_LOW_STOCK_THRESHOLD,
    CATALOG_DEFAULT_PRODUCT_TYPE,
    CATALOG_DEFAULT_REORDER_POINT,
    CATALOG_DEFAULT_REORDER_QUANTITY,
    CatalogStatus,
    ProductLifecycleStage,
    ProductType,
)
from apps.catalog.models import Product
from apps.catalog.validators import (
    validate_catalog_barcode,
    validate_catalog_name,
    validate_catalog_sku,
    validate_catalog_slug,
    validate_non_negative_decimal,
)

__all__ = ["ProductCreateSerializer", "ProductUpdateSerializer", "ProductListSerializer", "ProductDetailSerializer"]


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    unit_of_measure_code = serializers.CharField(source="unit_of_measure.code", read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "slug",
            "sku",
            "barcode",
            "category",
            "category_name",
            "unit_of_measure",
            "unit_of_measure_code",
            "product_type",
            "status",
            "lifecycle_stage",
            "is_stock_tracked",
            "is_purchasable",
            "is_sellable",
            "is_featured",
            "cost_price",
            "sell_price",
            "currency",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ProductDetailSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    unit_of_measure_code = serializers.CharField(source="unit_of_measure.code", read_only=True)
    variant_count = serializers.IntegerField(read_only=True)
    image_count = serializers.IntegerField(read_only=True)
    attribute_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "slug",
            "sku",
            "barcode",
            "short_description",
            "description",
            "category",
            "category_name",
            "unit_of_measure",
            "unit_of_measure_code",
            "product_type",
            "status",
            "lifecycle_stage",
            "is_stock_tracked",
            "is_purchasable",
            "is_sellable",
            "is_featured",
            "low_stock_threshold",
            "reorder_point",
            "reorder_quantity",
            "cost_price",
            "sell_price",
            "currency",
            "weight",
            "length",
            "width",
            "height",
            "tags",
            "metadata",
            "variant_count",
            "image_count",
            "attribute_count",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        )
        read_only_fields = fields


class ProductCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, validators=[validate_catalog_name])
    sku = serializers.CharField(max_length=64, validators=[validate_catalog_sku])
    slug = serializers.CharField(max_length=128, required=False, validators=[validate_catalog_slug])
    barcode = serializers.CharField(max_length=64, required=False, allow_blank=True, default="", validators=[validate_catalog_barcode])
    short_description = serializers.CharField(max_length=500, required=False, allow_blank=True, default="")
    description = serializers.CharField(max_length=5000, required=False, allow_blank=True, default="")
    category = serializers.IntegerField(required=False, allow_null=True)
    unit_of_measure = serializers.IntegerField(required=False, allow_null=True)
    product_type = serializers.ChoiceField(choices=ProductType.choices, required=False, default=CATALOG_DEFAULT_PRODUCT_TYPE)
    status = serializers.ChoiceField(choices=CatalogStatus.choices, required=False, default=CatalogStatus.DRAFT)
    lifecycle_stage = serializers.ChoiceField(choices=ProductLifecycleStage.choices, required=False, default=ProductLifecycleStage.NEW)
    is_stock_tracked = serializers.BooleanField(required=False, default=True)
    is_purchasable = serializers.BooleanField(required=False, default=True)
    is_sellable = serializers.BooleanField(required=False, default=True)
    is_featured = serializers.BooleanField(required=False, default=False)
    low_stock_threshold = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=CATALOG_DEFAULT_LOW_STOCK_THRESHOLD, validators=[validate_non_negative_decimal])
    reorder_point = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=CATALOG_DEFAULT_REORDER_POINT, validators=[validate_non_negative_decimal])
    reorder_quantity = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=CATALOG_DEFAULT_REORDER_QUANTITY, validators=[validate_non_negative_decimal])
    cost_price = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    sell_price = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    currency = serializers.CharField(max_length=8, required=False, allow_blank=True, default="")
    weight = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    length = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    width = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    height = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, default=0, validators=[validate_non_negative_decimal])
    tags = serializers.JSONField(required=False, allow_null=True)
    metadata = serializers.JSONField(required=False, allow_null=True)

    def validate_category(self, value):
        if value is None:
            return None
        from apps.catalog.models import Category
        tenant = self.context.get("tenant")
        category = Category.objects.for_tenant(tenant).filter(pk=value).first()
        if category is None:
            raise serializers.ValidationError("Category not found in this tenant.")
        return category

    def validate_unit_of_measure(self, value):
        if value is None:
            return None
        from apps.catalog.models import UnitOfMeasure
        tenant = self.context.get("tenant")
        uom = UnitOfMeasure.objects.for_tenant(tenant).filter(pk=value).first()
        if uom is None:
            raise serializers.ValidationError("Unit of measure not found in this tenant.")
        return uom


class ProductUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False, validators=[validate_catalog_name])
    sku = serializers.CharField(max_length=64, required=False, validators=[validate_catalog_sku])
    slug = serializers.CharField(max_length=128, required=False, validators=[validate_catalog_slug])
    barcode = serializers.CharField(max_length=64, required=False, allow_blank=True, validators=[validate_catalog_barcode])
    short_description = serializers.CharField(max_length=500, required=False, allow_blank=True)
    description = serializers.CharField(max_length=5000, required=False, allow_blank=True)
    category = serializers.IntegerField(required=False, allow_null=True)
    unit_of_measure = serializers.IntegerField(required=False, allow_null=True)
    product_type = serializers.ChoiceField(choices=ProductType.choices, required=False)
    status = serializers.ChoiceField(choices=CatalogStatus.choices, required=False)
    lifecycle_stage = serializers.ChoiceField(choices=ProductLifecycleStage.choices, required=False)
    is_stock_tracked = serializers.BooleanField(required=False)
    is_purchasable = serializers.BooleanField(required=False)
    is_sellable = serializers.BooleanField(required=False)
    is_featured = serializers.BooleanField(required=False)
    low_stock_threshold = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    reorder_point = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    reorder_quantity = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    cost_price = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    sell_price = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    currency = serializers.CharField(max_length=8, required=False, allow_blank=True)
    weight = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    length = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    width = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    height = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, validators=[validate_non_negative_decimal])
    tags = serializers.JSONField(required=False, allow_null=True)
    metadata = serializers.JSONField(required=False, allow_null=True)

    def validate_category(self, value):
        if value is None:
            return None
        from apps.catalog.models import Category
        tenant = self.context.get("tenant")
        category = Category.objects.for_tenant(tenant).filter(pk=value).first()
        if category is None:
            raise serializers.ValidationError("Category not found in this tenant.")
        return category

    def validate_unit_of_measure(self, value):
        if value is None:
            return None
        from apps.catalog.models import UnitOfMeasure
        tenant = self.context.get("tenant")
        uom = UnitOfMeasure.objects.for_tenant(tenant).filter(pk=value).first()
        if uom is None:
            raise serializers.ValidationError("Unit of measure not found in this tenant.")
        return uom