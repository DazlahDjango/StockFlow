from rest_framework import serializers

from apps.warehouse.constants import LocationCapacityEnforcement, LocationCodeStrategy
from apps.warehouse.models import WarehouseSettings


class SettingsSerializer(serializers.ModelSerializer):
    tenant_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = WarehouseSettings
        fields = (
            "id", "tenant_id", "warehouse_id",
            "allow_negative_stock", "require_location_on_movement", "require_bin_on_movement",
            "require_assignment_for_operations",
            "location_capacity_enforcement", "location_code_strategy",
            "default_receiving_location", "default_dispatch_location",
            "default_returns_location", "default_quarantine_location",
            "barcode_prefix", "label_template",
            "operating_hours", "custom_labels", "custom_units", "custom_priorities", "custom_settings",
            "created_at", "updated_at", "created_by", "updated_by",
        )
        read_only_fields = fields


class SettingsUpdateSerializer(serializers.Serializer):
    allow_negative_stock = serializers.BooleanField(required=False)
    require_location_on_movement = serializers.BooleanField(required=False)
    require_bin_on_movement = serializers.BooleanField(required=False)
    require_assignment_for_operations = serializers.BooleanField(required=False)
    location_capacity_enforcement = serializers.ChoiceField(choices=LocationCapacityEnforcement.choices, required=False)
    location_code_strategy = serializers.ChoiceField(choices=LocationCodeStrategy.choices, required=False)
    default_receiving_location = serializers.IntegerField(required=False, allow_null=True)
    default_dispatch_location = serializers.IntegerField(required=False, allow_null=True)
    default_returns_location = serializers.IntegerField(required=False, allow_null=True)
    default_quarantine_location = serializers.IntegerField(required=False, allow_null=True)
    barcode_prefix = serializers.CharField(max_length=32, required=False, allow_blank=True)
    label_template = serializers.CharField(max_length=64, required=False, allow_blank=True)
    operating_hours = serializers.JSONField(required=False)
    custom_labels = serializers.JSONField(required=False)
    custom_units = serializers.JSONField(required=False)
    custom_priorities = serializers.JSONField(required=False)
    custom_settings = serializers.JSONField(required=False)


class SettingsSetDefaultLocationSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=("receiving", "dispatch", "returns", "quarantine"))
    location = serializers.IntegerField(required=False, allow_null=True)


class SettingsCustomMapSerializer(serializers.Serializer):
    field = serializers.ChoiceField(choices=("operating_hours", "custom_labels", "custom_units", "custom_priorities", "custom_settings"))
    mapping = serializers.JSONField()