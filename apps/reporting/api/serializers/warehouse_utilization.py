# apps/reporting/api/serializers/warehouse_utilization.py
from rest_framework import serializers

__all__ = ["WarehouseUtilizationSerializer", "WarehouseUtilizationRowSerializer"]


class WarehouseUtilizationRowSerializer(serializers.Serializer):
    scope = serializers.CharField(read_only=True)
    warehouse_id = serializers.CharField(read_only=True)
    location_id = serializers.CharField(read_only=True, allow_null=True)
    unit = serializers.CharField(read_only=True)
    capacity = serializers.FloatField(read_only=True)
    used = serializers.FloatField(read_only=True)
    utilization_pct = serializers.FloatField(read_only=True, allow_null=True)


class WarehouseUtilizationSerializer(serializers.Serializer):
    rows = WarehouseUtilizationRowSerializer(many=True, read_only=True)