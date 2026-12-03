# apps/catalog/api/serializers/product_image.py

from rest_framework import serializers

from apps.catalog.constants import ProductImageRole
from apps.catalog.models import ProductImage
from apps.catalog.validators import validate_image_alt, validate_image_url

__all__ = ["ProductImageCreateSerializer", "ProductImageUpdateSerializer", "ProductImageListSerializer", "ProductImageDetailSerializer"]


class ProductImageListSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source="product.sku", read_only=True)

    class Meta:
        model = ProductImage
        fields = (
            "id",
            "product",
            "product_sku",
            "variant",
            "url",
            "alt_text",
            "role",
            "display_order",
            "is_primary",
            "width",
            "height",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ProductImageDetailSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source="product.sku", read_only=True)

    class Meta:
        model = ProductImage
        fields = (
            "id",
            "product",
            "product_sku",
            "variant",
            "url",
            "alt_text",
            "role",
            "display_order",
            "is_primary",
            "width",
            "height",
            "file_size",
            "checksum",
            "metadata",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        )
        read_only_fields = fields


class ProductImageCreateSerializer(serializers.Serializer):
    url = serializers.CharField(max_length=1024, validators=[validate_image_url])
    alt_text = serializers.CharField(max_length=255, required=False, allow_blank=True, default="", validators=[validate_image_alt])
    role = serializers.ChoiceField(choices=ProductImageRole.choices, required=False, default=ProductImageRole.GALLERY)
    variant = serializers.IntegerField(required=False, allow_null=True)
    display_order = serializers.IntegerField(required=False, min_value=0, default=0)
    is_primary = serializers.BooleanField(required=False, default=False)
    width = serializers.IntegerField(required=False, min_value=0, default=0)
    height = serializers.IntegerField(required=False, min_value=0, default=0)
    file_size = serializers.IntegerField(required=False, min_value=0, default=0)
    checksum = serializers.CharField(max_length=128, required=False, allow_blank=True, default="")
    metadata = serializers.JSONField(required=False, allow_null=True)

    def validate_variant(self, value):
        if value is None:
            return None
        from apps.catalog.models import ProductVariant
        tenant = self.context.get("tenant")
        variant = ProductVariant.objects.for_tenant(tenant).filter(pk=value).first()
        if variant is None:
            raise serializers.ValidationError("Variant not found in this tenant.")
        return variant


class ProductImageUpdateSerializer(serializers.Serializer):
    url = serializers.CharField(max_length=1024, required=False, validators=[validate_image_url])
    alt_text = serializers.CharField(max_length=255, required=False, allow_blank=True, validators=[validate_image_alt])
    role = serializers.ChoiceField(choices=ProductImageRole.choices, required=False)
    display_order = serializers.IntegerField(required=False, min_value=0)
    is_primary = serializers.BooleanField(required=False)
    width = serializers.IntegerField(required=False, min_value=0)
    height = serializers.IntegerField(required=False, min_value=0)
    file_size = serializers.IntegerField(required=False, min_value=0)
    checksum = serializers.CharField(max_length=128, required=False, allow_blank=True)
    metadata = serializers.JSONField(required=False, allow_null=True)