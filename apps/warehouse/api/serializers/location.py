from rest_framework import serializers

from apps.warehouse.constants import LocationStatus, LocationType
from apps.warehouse.models import Location
from apps.warehouse.validators import validate_location_code, validate_location_name, validate_location_slug


class LocationListSerializer(serializers.ModelSerializer):
    children_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Location
        fields = (
            "id", "warehouse_id", "parent_id",
            "code", "slug", "name", "location_type", "status",
            "path", "depth", "sort_order", "barcode",
            "is_pickable", "is_receivable",
            "is_default_receiving", "is_default_dispatch", "is_default_returns", "is_default_quarantine",
            "children_count",
            "created_at", "updated_at",
        )
        read_only_fields = fields


class LocationSerializer(serializers.ModelSerializer):
    tenant_id = serializers.UUIDField(read_only=True)
    children_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Location
        fields = (
            "id", "tenant_id", "warehouse_id", "parent_id",
            "code", "slug", "name", "description",
            "location_type", "status", "path", "depth", "sort_order", "barcode",
            "is_pickable", "is_receivable",
            "is_default_receiving", "is_default_dispatch", "is_default_returns", "is_default_quarantine",
            "metadata", "children_count",
            "created_at", "updated_at", "created_by", "updated_by",
        )
        read_only_fields = fields


class LocationTreeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ("id", "parent_id", "code", "slug", "name", "location_type", "status", "path", "depth", "sort_order")
        read_only_fields = fields


class LocationCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=128)
    code = serializers.CharField(max_length=64, required=False, allow_blank=False)
    slug = serializers.CharField(max_length=64, required=False, allow_blank=False)
    location_type = serializers.ChoiceField(choices=LocationType.choices, required=False, default=LocationType.BIN)
    parent = serializers.IntegerField(required=False, allow_null=True)
    description = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")
    barcode = serializers.CharField(max_length=128, required=False, allow_blank=True, default="")
    is_pickable = serializers.BooleanField(required=False, default=True)
    is_receivable = serializers.BooleanField(required=False, default=True)
    metadata = serializers.JSONField(required=False, default=dict)

    def validate_name(self, value):
        validate_location_name(value)
        return value

    def validate_code(self, value):
        validate_location_code(value)
        return value

    def validate_slug(self, value):
        validate_location_slug(value)
        return value


class LocationUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=128, required=False)
    code = serializers.CharField(max_length=64, required=False)
    slug = serializers.CharField(max_length=64, required=False)
    location_type = serializers.ChoiceField(choices=LocationType.choices, required=False)
    status = serializers.ChoiceField(choices=LocationStatus.choices, required=False)
    description = serializers.CharField(max_length=512, required=False, allow_blank=True)
    barcode = serializers.CharField(max_length=128, required=False, allow_blank=True)
    is_pickable = serializers.BooleanField(required=False)
    is_receivable = serializers.BooleanField(required=False)
    sort_order = serializers.IntegerField(required=False, min_value=0)
    metadata = serializers.JSONField(required=False)

    def validate_name(self, value):
        validate_location_name(value)
        return value

    def validate_code(self, value):
        validate_location_code(value)
        return value

    def validate_slug(self, value):
        validate_location_slug(value)
        return value


class LocationMoveSerializer(serializers.Serializer):
    parent = serializers.IntegerField(required=True, allow_null=True)


class LocationSetDefaultSerializer(serializers.Serializer):
    flag = serializers.ChoiceField(choices=(
        "is_default_receiving", "is_default_dispatch", "is_default_returns", "is_default_quarantine",
    ))
    value = serializers.BooleanField(default=True)