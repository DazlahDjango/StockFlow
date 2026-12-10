from rest_framework import serializers

from apps.inventory.models import StockBalance

__all__ = ["StockBalanceSerializer", "StockBalanceAvailabilitySerializer"]


class StockBalanceSerializer(serializers.ModelSerializer):
    available = serializers.SerializerMethodField()

    class Meta:
        model = StockBalance
        fields = ("id", "product", "warehouse", "quantity_on_hand", "quantity_reserved", "available", "last_movement", "updated_at")
        read_only_fields = fields

    def get_available(self, obj) -> str:
        value = obj.quantity_on_hand - obj.quantity_reserved
        return str(value if value > 0 else 0)


class StockBalanceAvailabilitySerializer(serializers.Serializer):
    product = serializers.UUIDField()
    warehouse = serializers.UUIDField()
    on_hand = serializers.DecimalField(max_digits=18, decimal_places=4)
    reserved = serializers.DecimalField(max_digits=18, decimal_places=4)
    available = serializers.DecimalField(max_digits=18, decimal_places=4)
    incoming = serializers.DecimalField(max_digits=18, decimal_places=4)