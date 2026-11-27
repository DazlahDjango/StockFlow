from rest_framework import serializers

__all__ = ["AvailabilityQuerySerializer", "AvailabilityResponseSerializer"]


class AvailabilityQuerySerializer(serializers.Serializer):
    product = serializers.UUIDField()
    warehouse = serializers.UUIDField(required=False, allow_null=True)


class AvailabilityResponseSerializer(serializers.Serializer):
    product_id = serializers.CharField()
    warehouse_id = serializers.CharField(allow_blank=True)
    on_hand = serializers.DecimalField(max_digits=18, decimal_places=4)
    reserved = serializers.DecimalField(max_digits=18, decimal_places=4)
    available = serializers.DecimalField(max_digits=18, decimal_places=4)
    incoming = serializers.DecimalField(max_digits=18, decimal_places=4)