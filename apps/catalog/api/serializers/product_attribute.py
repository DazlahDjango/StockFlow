# apps/catalog/api/serializers/product_attribute.py

from rest_framework import serializers

from apps.catalog.constants import AttributeScope, AttributeValueType, CatalogStatus
from apps.catalog.models import ProductAttribute, ProductAttributeValue
from apps.catalog.validators import validate_attribute_code, validate_catalog_name

__all__ = [
    "ProductAttributeCreateSerializer",
    "ProductAttributeUpdateSerializer",
    "ProductAttributeListSerializer",
    "ProductAttributeDetailSerializer",
    "ProductAttributeValueCreateSerializer",
    "ProductAttributeValueUpdateSerializer",
    "ProductAttributeValueListSerializer",
    "ProductAttributeValueDetailSerializer",
]


class ProductAttributeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductAttribute
        fields = (
            "id",
            "name",
            "code",
            "scope",
            "value_type",
            "status",
            "is_required",
            "is_filterable",
            "is_variant_defining",
            "display_order",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ProductAttributeDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductAttribute
        fields = (
            "id",
            "name",
            "code",
            "description",
            "scope",
            "value_type",
            "status",
            "is_required",
            "is_filterable",
            "is_variant_defining",
            "display_order",
            "default_value",
            "allowed_values",
            "validation_rules",
            "metadata",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        )
        read_only_fields = fields


class ProductAttributeCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, validators=[validate_catalog_name])
    code = serializers.CharField(max_length=64, validators=[validate_attribute_code])
    description = serializers.CharField(required=False, allow_blank=True, default="")
    scope = serializers.ChoiceField(choices=AttributeScope.choices, required=False, default=AttributeScope.PRODUCT)
    value_type = serializers.ChoiceField(choices=AttributeValueType.choices)
    status = serializers.ChoiceField(choices=CatalogStatus.choices, required=False, default=CatalogStatus.DRAFT)
    is_required = serializers.BooleanField(required=False, default=False)
    is_filterable = serializers.BooleanField(required=False, default=False)
    is_variant_defining = serializers.BooleanField(required=False, default=False)
    display_order = serializers.IntegerField(required=False, min_value=0, default=0)
    default_value = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")
    allowed_values = serializers.JSONField(required=False, allow_null=True)
    validation_rules = serializers.JSONField(required=False, allow_null=True)
    metadata = serializers.JSONField(required=False, allow_null=True)


class ProductAttributeUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False, validators=[validate_catalog_name])
    code = serializers.CharField(max_length=64, required=False, validators=[validate_attribute_code])
    description = serializers.CharField(required=False, allow_blank=True)
    scope = serializers.ChoiceField(choices=AttributeScope.choices, required=False)
    value_type = serializers.ChoiceField(choices=AttributeValueType.choices, required=False)
    status = serializers.ChoiceField(choices=CatalogStatus.choices, required=False)
    is_required = serializers.BooleanField(required=False)
    is_filterable = serializers.BooleanField(required=False)
    is_variant_defining = serializers.BooleanField(required=False)
    display_order = serializers.IntegerField(required=False, min_value=0)
    default_value = serializers.CharField(max_length=512, required=False, allow_blank=True)
    allowed_values = serializers.JSONField(required=False, allow_null=True)
    validation_rules = serializers.JSONField(required=False, allow_null=True)
    metadata = serializers.JSONField(required=False, allow_null=True)


class ProductAttributeValueListSerializer(serializers.ModelSerializer):
    attribute_code = serializers.CharField(source="attribute.code", read_only=True)
    attribute_name = serializers.CharField(source="attribute.name", read_only=True)

    class Meta:
        model = ProductAttributeValue
        fields = (
            "id",
            "attribute",
            "attribute_code",
            "attribute_name",
            "product",
            "variant",
            "value_text",
            "value_number",
            "value_boolean",
            "value_date",
            "value_datetime",
            "display_order",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ProductAttributeValueDetailSerializer(serializers.ModelSerializer):
    attribute_code = serializers.CharField(source="attribute.code", read_only=True)
    attribute_name = serializers.CharField(source="attribute.name", read_only=True)

    class Meta:
        model = ProductAttributeValue
        fields = (
            "id",
            "attribute",
            "attribute_code",
            "attribute_name",
            "product",
            "variant",
            "value_text",
            "value_number",
            "value_boolean",
            "value_date",
            "value_datetime",
            "value_json",
            "display_order",
            "metadata",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        )
        read_only_fields = fields


class ProductAttributeValueCreateSerializer(serializers.Serializer):
    attribute = serializers.IntegerField()
    product = serializers.IntegerField(required=False, allow_null=True)
    variant = serializers.IntegerField(required=False, allow_null=True)
    value_text = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")
    value_number = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, allow_null=True)
    value_boolean = serializers.BooleanField(required=False, allow_null=True)
    value_date = serializers.DateField(required=False, allow_null=True)
    value_datetime = serializers.DateTimeField(required=False, allow_null=True)
    value_json = serializers.JSONField(required=False, allow_null=True)
    display_order = serializers.IntegerField(required=False, min_value=0, default=0)
    metadata = serializers.JSONField(required=False, allow_null=True)

    def validate(self, attrs):
        if attrs.get("product") is None and attrs.get("variant") is None:
            raise serializers.ValidationError("Either product or variant must be provided.")
        if attrs.get("product") is not None and attrs.get("variant") is not None:
            raise serializers.ValidationError("Provide product or variant, not both.")
        return attrs


class ProductAttributeValueUpdateSerializer(serializers.Serializer):
    value_text = serializers.CharField(max_length=512, required=False, allow_blank=True)
    value_number = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, allow_null=True)
    value_boolean = serializers.BooleanField(required=False, allow_null=True)
    value_date = serializers.DateField(required=False, allow_null=True)
    value_datetime = serializers.DateTimeField(required=False, allow_null=True)
    value_json = serializers.JSONField(required=False, allow_null=True)
    display_order = serializers.IntegerField(required=False, min_value=0)
    metadata = serializers.JSONField(required=False, allow_null=True)