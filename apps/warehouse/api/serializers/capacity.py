from rest_framework import serializers

from apps.warehouse.constants import CapacityUnit
from apps.warehouse.models import WarehouseCapacity


class CapacityListSerializer(serializers.ModelSerializer):
    remaining = serializers.SerializerMethodField()
    utilization_ratio = serializers.SerializerMethodField()

    class Meta:
        model = WarehouseCapacity
        fields = (
            "id", "warehouse_id", "location_id",
            "unit", "custom_unit", "capacity", "used",
            "remaining", "utilization_ratio", "is_enabled",
            "created_at", "updated_at",
        )
        read_only_fields = fields

    def get_remaining(self, obj):
        try:
            return str(obj.capacity - obj.used)
        except (TypeError, AttributeError):
            return None

    def get_utilization_ratio(self, obj):
        try:
            if obj.capacity is None or obj.capacity <= 0:
                return 0.0
            return float(obj.used / obj.capacity)
        except (TypeError, ZeroDivisionError, AttributeError):
            return 0.0


class CapacitySerializer(serializers.ModelSerializer):
    tenant_id = serializers.UUIDField(read_only=True)
    remaining = serializers.SerializerMethodField()
    utilization_ratio = serializers.SerializerMethodField()

    class Meta:
        model = WarehouseCapacity
        fields = (
            "id", "tenant_id", "warehouse_id", "location_id",
            "unit", "custom_unit", "capacity", "used",
            "remaining", "utilization_ratio", "is_enabled", "notes", "metadata",
            "created_at", "updated_at", "created_by", "updated_by",
        )
        read_only_fields = fields

    def get_remaining(self, obj):
        try:
            return str(obj.capacity - obj.used)
        except (TypeError, AttributeError):
            return None

    def get_utilization_ratio(self, obj):
        try:
            if obj.capacity is None or obj.capacity <= 0:
                return 0.0
            return float(obj.used / obj.capacity)
        except (TypeError, ZeroDivisionError, AttributeError):
            return 0.0


class CapacityCreateSerializer(serializers.Serializer):
    location = serializers.IntegerField(required=False, allow_null=True)
    unit = serializers.ChoiceField(choices=CapacityUnit.choices, required=False, default=CapacityUnit.UNIT)
    custom_unit = serializers.CharField(max_length=32, required=False, allow_blank=True, default="")
    capacity = serializers.DecimalField(max_digits=18, decimal_places=4, min_value=0)
    notes = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")
    metadata = serializers.JSONField(required=False, default=dict)

    def validate(self, attrs):
        unit = attrs.get("unit")
        custom_unit = attrs.get("custom_unit", "")
        if unit == CapacityUnit.CUSTOM and not custom_unit:
            raise serializers.ValidationError({"custom_unit": "Custom unit label is required when unit is custom."})
        return attrs


class CapacityUpdateLimitSerializer(serializers.Serializer):
    capacity = serializers.DecimalField(max_digits=18, decimal_places=4, min_value=0)


class CapacityAdjustSerializer(serializers.Serializer):
    requested = serializers.DecimalField(max_digits=18, decimal_places=4, min_value=0)


class CapacityUtilizationSerializer(serializers.Serializer):
    capacity_id = serializers.IntegerField(read_only=True)
    location_id = serializers.IntegerField(read_only=True, allow_null=True)
    unit = serializers.CharField(read_only=True)
    custom_unit = serializers.CharField(read_only=True)
    capacity = serializers.DecimalField(max_digits=18, decimal_places=4, read_only=True)
    used = serializers.DecimalField(max_digits=18, decimal_places=4, read_only=True)
    remaining = serializers.DecimalField(max_digits=18, decimal_places=4, read_only=True)
    utilization_ratio = serializers.FloatField(read_only=True)