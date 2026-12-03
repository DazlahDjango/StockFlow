# apps/catalog/api/serializers/unit_of_measure.py

from rest_framework import serializers

from apps.catalog.constants import CatalogStatus, UnitOfMeasureType
from apps.catalog.models import UnitOfMeasure
from apps.catalog.validators import validate_catalog_name, validate_uom_code, validate_uom_symbol

__all__ = ["UnitOfMeasureCreateSerializer", "UnitOfMeasureUpdateSerializer", "UnitOfMeasureListSerializer", "UnitOfMeasureDetailSerializer"]


class UnitOfMeasureListSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnitOfMeasure
        fields = (
            "id",
            "name",
            "code",
            "symbol",
            "uom_type",
            "status",
            "is_base_unit",
            "is_default",
            "precision",
            "display_order",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class UnitOfMeasureDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnitOfMeasure
        fields = (
            "id",
            "name",
            "code",
            "symbol",
            "uom_type",
            "status",
            "is_base_unit",
            "is_default",
            "conversion_factor",
            "precision",
            "display_order",
            "metadata",
            "created_at",
            "updated_at",
            "created_by",
            "updated_by",
        )
        read_only_fields = fields


class UnitOfMeasureCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, validators=[validate_catalog_name])
    code = serializers.CharField(max_length=16, validators=[validate_uom_code])
    symbol = serializers.CharField(max_length=8, required=False, allow_blank=True, default="", validators=[validate_uom_symbol])
    uom_type = serializers.ChoiceField(choices=UnitOfMeasureType.choices, required=False, default=UnitOfMeasureType.COUNT)
    status = serializers.ChoiceField(choices=CatalogStatus.choices, required=False, default=CatalogStatus.DRAFT)
    is_base_unit = serializers.BooleanField(required=False, default=False)
    is_default = serializers.BooleanField(required=False, default=False)
    conversion_factor = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, min_value=0, default=1)
    precision = serializers.IntegerField(required=False, min_value=0, max_value=6, default=2)
    display_order = serializers.IntegerField(required=False, min_value=0, default=0)
    metadata = serializers.JSONField(required=False, allow_null=True)

    def validate_conversion_factor(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("Conversion factor must be greater than zero.")
        return value


class UnitOfMeasureUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False, validators=[validate_catalog_name])
    code = serializers.CharField(max_length=16, required=False, validators=[validate_uom_code])
    symbol = serializers.CharField(max_length=8, required=False, allow_blank=True, validators=[validate_uom_symbol])
    uom_type = serializers.ChoiceField(choices=UnitOfMeasureType.choices, required=False)
    status = serializers.ChoiceField(choices=CatalogStatus.choices, required=False)
    is_base_unit = serializers.BooleanField(required=False)
    is_default = serializers.BooleanField(required=False)
    conversion_factor = serializers.DecimalField(max_digits=20, decimal_places=6, required=False, min_value=0)
    precision = serializers.IntegerField(required=False, min_value=0, max_value=6)
    display_order = serializers.IntegerField(required=False, min_value=0)
    metadata = serializers.JSONField(required=False, allow_null=True)

    def validate_conversion_factor(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("Conversion factor must be greater than zero.")
        return value