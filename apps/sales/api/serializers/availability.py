from rest_framework import serializers

class AvailabilitySnapshotSerializer(serializers.Serializer):
    product_id = serializers.CharField(allow_null=True)
    warehouse_id = serializers.CharField(allow_null=True, required=False)
    on_hand = serializers.DecimalField(max_digits=18, decimal_places=3)
    inventory_reserved = serializers.DecimalField(max_digits=18, decimal_places=3, required=False)
    sales_reserved = serializers.DecimalField(max_digits=18, decimal_places=3, required=False)
    available_quantity = serializers.DecimalField(max_digits=18, decimal_places=3)


class AvailabilityCheckSerializer(serializers.Serializer):
    product_id = serializers.CharField(allow_null=True, required=False)
    warehouse_id = serializers.CharField(allow_null=True, required=False)
    requested = serializers.DecimalField(max_digits=18, decimal_places=3)
    available_quantity = serializers.DecimalField(max_digits=18, decimal_places=3)
    shortfall = serializers.DecimalField(max_digits=18, decimal_places=3)
    available = serializers.BooleanField()
    backorder_permitted = serializers.BooleanField()