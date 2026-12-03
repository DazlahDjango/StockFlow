from rest_framework import serializers

from apps.warehouse.constants import WarehouseStatus, WarehouseType, WarehouseVisibility
from apps.warehouse.models import Warehouse
from apps.warehouse.validators import validate_warehouse_code, validate_warehouse_name, validate_warehouse_slug


class WarehouseListSerializer(serializers.ModelSerializer):
    location_count = serializers.IntegerField(read_only=True, required=False)
    assignment_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Warehouse
        fields = (
            "id", "code", "slug", "name", "warehouse_type", "status", "visibility",
            "is_default", "city", "country", "timezone", "currency",
            "location_count", "assignment_count",
            "created_at", "updated_at",
        )
        read_only_fields = fields


class WarehouseSerializer(serializers.ModelSerializer):
    location_count = serializers.IntegerField(read_only=True, required=False)
    assignment_count = serializers.IntegerField(read_only=True, required=False)
    tenant_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = Warehouse
        fields = (
            "id", "tenant_id", "code", "slug", "name", "description",
            "warehouse_type", "status", "visibility", "code_strategy", "is_default",
            "address_line_1", "address_line_2", "city", "state", "postal_code", "country",
            "latitude", "longitude", "phone", "email", "contact_name", "timezone", "currency",
            "metadata",
            "location_count", "assignment_count",
            "activated_at", "suspended_at", "archived_at",
            "created_at", "updated_at", "created_by", "updated_by",
        )
        read_only_fields = fields


class WarehouseCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=128)
    code = serializers.CharField(max_length=32, required=False, allow_blank=False)
    slug = serializers.CharField(max_length=64, required=False, allow_blank=False)
    warehouse_type = serializers.ChoiceField(choices=WarehouseType.choices, required=False)
    description = serializers.CharField(max_length=1024, required=False, allow_blank=True, default="")
    address_line_1 = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")
    address_line_2 = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")
    city = serializers.CharField(max_length=128, required=False, allow_blank=True, default="")
    state = serializers.CharField(max_length=128, required=False, allow_blank=True, default="")
    postal_code = serializers.CharField(max_length=32, required=False, allow_blank=True, default="")
    country = serializers.CharField(max_length=2, required=False, allow_blank=True, default="")
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True, default="")
    email = serializers.EmailField(required=False, allow_blank=True, default="")
    contact_name = serializers.CharField(max_length=128, required=False, allow_blank=True, default="")
    timezone = serializers.CharField(max_length=64, required=False, allow_blank=True, default="")
    currency = serializers.CharField(max_length=3, required=False, allow_blank=True, default="")
    metadata = serializers.JSONField(required=False, default=dict)

    def validate_name(self, value):
        validate_warehouse_name(value)
        return value

    def validate_code(self, value):
        validate_warehouse_code(value)
        return value

    def validate_slug(self, value):
        validate_warehouse_slug(value)
        return value


class WarehouseUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=128, required=False)
    code = serializers.CharField(max_length=32, required=False)
    slug = serializers.CharField(max_length=64, required=False)
    warehouse_type = serializers.ChoiceField(choices=WarehouseType.choices, required=False)
    visibility = serializers.ChoiceField(choices=WarehouseVisibility.choices, required=False)
    description = serializers.CharField(max_length=1024, required=False, allow_blank=True)
    address_line_1 = serializers.CharField(max_length=512, required=False, allow_blank=True)
    address_line_2 = serializers.CharField(max_length=512, required=False, allow_blank=True)
    city = serializers.CharField(max_length=128, required=False, allow_blank=True)
    state = serializers.CharField(max_length=128, required=False, allow_blank=True)
    postal_code = serializers.CharField(max_length=32, required=False, allow_blank=True)
    country = serializers.CharField(max_length=2, required=False, allow_blank=True)
    latitude = serializers.DecimalField(max_digits=10, decimal_places=7, required=False, allow_null=True)
    longitude = serializers.DecimalField(max_digits=10, decimal_places=7, required=False, allow_null=True)
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    contact_name = serializers.CharField(max_length=128, required=False, allow_blank=True)
    timezone = serializers.CharField(max_length=64, required=False, allow_blank=True)
    currency = serializers.CharField(max_length=3, required=False, allow_blank=True)
    metadata = serializers.JSONField(required=False)

    def validate_name(self, value):
        validate_warehouse_name(value)
        return value

    def validate_code(self, value):
        validate_warehouse_code(value)
        return value

    def validate_slug(self, value):
        validate_warehouse_slug(value)
        return value


class WarehouseLifecycleActionSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")


class WarehouseSetDefaultSerializer(serializers.Serializer):
    pass